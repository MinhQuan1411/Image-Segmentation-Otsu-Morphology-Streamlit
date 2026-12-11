import streamlit as st
import cv2
import numpy as np
import os
from pathlib import Path

# =============================
# CONFIG
# =============================
st.set_page_config(page_title="Image Processing Pipeline", layout="wide")

DATA_DIR = "data"
CANNY_DIR = "output/canny"
BINARY_DIR = "output/binary"
MASK_DIR = "output/mask"

os.makedirs(CANNY_DIR, exist_ok=True)
os.makedirs(BINARY_DIR, exist_ok=True)
os.makedirs(MASK_DIR, exist_ok=True)

# =============================
# SIDEBAR
# =============================
st.sidebar.title("Cấu hình xử lý ảnh")

blur_kernel = st.sidebar.slider("Gaussian Blur", 3, 11, 5, step=2)

use_otsu = st.sidebar.checkbox("Dùng OTSU Threshold (khuyến nghị)", True)
manual_thresh = st.sidebar.slider("Threshold tay", 0, 255, 120)

kernel_size = st.sidebar.slider("Kernel Morphology", 3, 11, 5, step=2)
close_iter = st.sidebar.slider("Close (vá hở)", 1, 5, 2)
open_iter = st.sidebar.slider("Open (lọc nhiễu)", 1, 5, 1)

use_auto_canny = st.sidebar.checkbox("Auto Canny (tham khảo)", True)
canny_low = st.sidebar.slider("Canny Low", 0, 255, 60)
canny_high = st.sidebar.slider("Canny High", 0, 255, 150)

run_btn = st.sidebar.button("🚀 XỬ LÝ ẢNH")

# =============================
# FUNCTIONS
# =============================
def auto_canny(img, sigma=0.33):
    v = np.median(img)
    lower = int(max(0, (1.0 - sigma) * v))
    upper = int(min(255, (1.0 + sigma) * v))
    edges = cv2.Canny(img, lower, upper)
    return edges, lower, upper


def process_image(image, filename):
    result = {}

    # 1. Grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    result['gray'] = gray

    # 2. Gaussian Blur
    blur = cv2.GaussianBlur(gray, (blur_kernel, blur_kernel), 0)
    result['blur'] = blur

    # 3. Canny Edge (CHỈ THAM KHẢO)
    if use_auto_canny:
        edges, lower, upper = auto_canny(blur)
        result['canny_info'] = (lower, upper)
    else:
        edges = cv2.Canny(blur, canny_low, canny_high)
        result['canny_info'] = (canny_low, canny_high)

    result['canny'] = edges
    cv2.imwrite(os.path.join(CANNY_DIR, filename), edges)

    # 4. Binary Threshold (SINH VÙNG KÍN)
    if use_otsu:
        _, binary = cv2.threshold(
            blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )
    else:
        _, binary = cv2.threshold(
            blur, manual_thresh, 255, cv2.THRESH_BINARY
        )

    # Đảm bảo: vật trắng – nền đen
    if np.mean(binary) > 127:
        binary = cv2.bitwise_not(binary)

    result['binary'] = binary
    cv2.imwrite(os.path.join(BINARY_DIR, filename), binary)

    # 5. Morphology (KHÓA BIÊN – CHỐNG LOANG)
    kernel = np.ones((kernel_size, kernel_size), np.uint8)

    closed = cv2.morphologyEx(
        binary, cv2.MORPH_CLOSE, kernel, iterations=close_iter
    )

    opened = cv2.morphologyEx(
        closed, cv2.MORPH_OPEN, kernel, iterations=open_iter
    )

    mask = opened
    result['mask'] = mask
    cv2.imwrite(os.path.join(MASK_DIR, filename), mask)

    return result


# =============================
# MAIN
# =============================
st.title("Pipeline xử lý ảnh số (Mask ổn định)")
st.markdown("""
**Ảnh gốc ⇒ Grayscale ⇒ Gaussian ⇒ Canny (tham khảo) ⇒ Binary Threshold ⇒ MASK**

- MASK: **vật thể trắng – nền đen**
- Canny **chỉ dùng để quan sát biên**
""")

image_files = list(Path(DATA_DIR).glob("*.*"))

if not image_files:
    st.warning("Không có ảnh trong thư mục data/")
    st.stop()

if run_btn:
    for img_path in image_files:
        image = cv2.imread(str(img_path))
        if image is None:
            continue

        result = process_image(image, img_path.name)

        st.markdown(f"## 📷 {img_path.name}")

        cols = st.columns([2,0.2,2,0.2,2,0.2,2,0.2,2,0.2,2])

        cols[0].image(image, channels="BGR", caption="Ảnh gốc")
        cols[2].image(result['gray'], caption="Grayscale")
        cols[4].image(result['blur'], caption="Gaussian Blur")
        cols[6].image(result['canny'], caption="Canny Edge (tham khảo)", clamp=True)
        cols[8].image(result['binary'], caption="Binary Threshold")
        cols[10].image(result['mask'], caption="MASK CUỐI")

        st.divider()

    st.success(
        f"Hoàn tất xử lý {len(image_files)} ảnh\n\n"
        f"- Canny: `{CANNY_DIR}`\n"
        f"- Binary: `{BINARY_DIR}`\n"
        f"- Mask: `{MASK_DIR}`"
    )
else:
    st.info("Điều chỉnh tham số bên trái và nhấn **XỬ LÝ ẢNH**")
