# Image Segmentation Pipeline – Gaussian, Canny, Otsu Threshold & Morphology (Streamlit)

Báo cáo môn **Xử lý ảnh số**. Dự án xây dựng pipeline **tách vật thể khỏi nền** (tạo mask nhị phân: *vật trắng, nền đen*) cho 36 ảnh chụp đồ vật trên nền bìa carton. Pipeline gồm các bước xử lý ảnh cổ điển: **Grayscale, Gaussian Blur, Canny, Otsu Threshold, Morphology (Close/Open)**. Toàn bộ tham số chỉnh được bằng thanh trượt trên giao diện **Streamlit**, và kết quả từng bước được lưu ra thư mục.

![36 ảnh đầu vào](docs/tap_anh_36.jpg)

---

## 👥 Sinh viên thực hiện

| STT | Họ và tên | GitHub |
|:-:|---|---|
| 1 | Lại Đỗ Minh Quân | [@MinhQuan1411](https://github.com/MinhQuan1411) |
| 2 | Nguyễn Vũ Thanh | [@JustStarbon112](https://github.com/JustStarbon112) |
| 3 | Hồ Ấn Triệu | [@HoAnTrieu](https://github.com/HoAnTrieu) |
| 4 | Nguyễn Thị Thủy Tiên | [@ohgum998-max](https://github.com/ohgum998-max) |

## 📊 Dữ liệu & tiền xử lý

### Bộ dữ liệu

| Mục | Giá trị |
|---|---|
| Thư mục | `data/` (có trong repo) |
| Số ảnh | **36 ảnh JPG** (`img_11` … `img_70`, không liên tục) |
| Kích thước | Tất cả **720 × 845** điểm ảnh, 3 kênh màu (đã kiểm tra bằng Pillow) |
| Nội dung | Chụp từ trên xuống: **1 đồ vật** (bút dạ quang, điện thoại, tua vít, kéo, sạc, đồ chơi…) + **1 thẻ marker** đen trắng ở góc trái, trên nền carton vàng |
| Nhãn / ground truth | **Không có**: đây là bài toán phân đoạn **không giám sát**, không có mask chuẩn để so sánh |
| Kết quả lưu | `output/canny/`, `output/binary/`, `output/mask/`: mỗi thư mục 36 ảnh |

### Các bước tiền xử lý và phân đoạn (`process_image`)

```mermaid
flowchart LR
    I["📥 Ảnh màu BGR<br/>720 × 845 × 3<br/>uint8 0–255"] --> G["⚫ Xám<br/>720 × 845 × 1"] --> B["🌫️ Ảnh mờ<br/>720 × 845 × 1"]
    B --> E["〰️ Bản đồ biên Canny<br/>0 / 255 · chỉ để xem"]
    B --> T["⬛⬜ Ảnh nhị phân<br/>0 / 255"] --> M["🎯 Mask cuối<br/>720 × 845 · vật = 255, nền = 0"]
    classDef input fill:#E3F2FD,stroke:#1E88E5,stroke-width:2px,color:#0D47A1
    classDef ctrl fill:#E8F5E9,stroke:#43A047,stroke-width:2px,color:#1B5E20
    classDef comm fill:#FFF8E1,stroke:#F9A825,stroke-width:2px,color:#E65100
    classDef proc fill:#EDE7F6,stroke:#5E35B1,stroke-width:2px,color:#311B92
    classDef store fill:#E0F7FA,stroke:#00ACC1,stroke-width:2px,color:#006064
    classDef out fill:#FFEBEE,stroke:#E53935,stroke-width:2px,color:#B71C1C
    class I input
    class G,B comm
    class T proc
    class E store
    class M out
```

<sub>🟦 Dữ liệu vào · 🟨 Tiền xử lý · 🟪 Trích đặc trưng / mô hình · 🩵 Lưu trữ · 🟥 Đầu ra</sub>

| # | Việc làm | Code | Lý do | Kết quả |
|:-:|---|---|---|---|
| 1 | Đọc ảnh màu | `cv2.imread()` (thứ tự kênh BGR) | Ảnh chụp bằng camera | 720×845×3 |
| 2 | **Chuyển xám** | `cv2.cvtColor(…, COLOR_BGR2GRAY)` | Otsu và Canny làm việc trên 1 kênh độ sáng | 720×845, 0–255 |
| 3 | **Gaussian Blur** k×k | `cv2.GaussianBlur(gray, (k,k), 0)`, k = 3–11 (mặc định 5) | Làm mịn nhiễu và vân giấy carton để ngưỡng và biên ít bị lốm đốm | Ảnh mờ |
| 4 | **Canny** (tự động hoặc tay) | `auto_canny()`: ngưỡng = (1 ± 0,33) × trung vị | Quan sát biên vật thể. **Không dùng để tạo mask** | Bản đồ biên → `output/canny/` |
| 5 | **Phân ngưỡng** Otsu hoặc ngưỡng tay | `cv2.threshold(…, THRESH_BINARY + THRESH_OTSU)` | Otsu tự chọn ngưỡng tách histogram thành 2 nhóm sáng/tối | Ảnh 0/255 |
| 6 | **Đảo cực tính** nếu trung bình > 127 | `cv2.bitwise_not` | Quy ước **vật trắng – nền đen**, giả định vật chiếm ít diện tích hơn nền | → `output/binary/` |
| 7 | **Morphology CLOSE × n** | `morphologyEx(MORPH_CLOSE, ones(k×k))`, n = 1–5 (mặc định 2) | Vá lỗ hổng và khe nứt bên trong vật | Vùng vật liền khối |
| 8 | **Morphology OPEN × m** | `morphologyEx(MORPH_OPEN, …)`, m = 1–5 (mặc định 1) | Xoá đốm nhiễu nhỏ ngoài vật | **Mask cuối** → `output/mask/` |

### 🎯 Đầu vào → đầu ra

| | Mô tả |
|---|---|
| **Đầu vào** | 1 ảnh màu **720 × 845 × 3** (≈ 1,8 triệu giá trị) + 7 tham số trên thanh bên (kernel blur, Otsu/ngưỡng tay, kernel morphology, số lần Close/Open, Canny) |
| **Đầu ra chính** | **Mask nhị phân 720 × 845**: 255 = vật, 0 = nền |
| **Đầu ra phụ** | Bản đồ biên Canny và ảnh nhị phân trước morphology, để so sánh từng bước |

**Vì sao giảm từ 3 kênh màu xuống 1 mask:**
- Phân ngưỡng Otsu chỉ làm việc trên **một kênh**, nên ảnh màu được đổi sang độ sáng (xám). Thông tin màu bị bỏ đi ở bước này.
- Mục tiêu là trả lời "điểm ảnh này thuộc **vật** hay **nền**", nên đầu ra chỉ cần **1 bit cho mỗi điểm ảnh**.
- Đây **không phải mô hình học máy**: không có huấn luyện, mọi quyết định đến từ ngưỡng và phép hình thái học với tham số chọn tay.

## 1. Pipeline (`CodeNew.py`)

```mermaid
flowchart LR
    IN["🖼️ data/*.jpg<br/>720×845"] --> G["Grayscale"] --> GB["Gaussian Blur k×k"]
    GB --> CN["Canny<br/>auto hoặc tay"] --> O1["📁 output/canny/<br/>chỉ để quan sát biên"]
    GB --> TH["Threshold<br/>Otsu hoặc ngưỡng tay"] --> INV{"Trung bình > 127?"}
    INV -->|"Có: đảo ảnh"| BIN["📁 output/binary/<br/>vật trắng – nền đen"]
    INV -->|"Không"| BIN
    BIN --> MC["Morphology CLOSE × n<br/>vá lỗ hở"] --> MO["OPEN × m<br/>lọc nhiễu"] --> MK["📁 output/mask/<br/>MASK CUỐI"]

    classDef input fill:#E3F2FD,stroke:#1E88E5,stroke-width:2px,color:#0D47A1
    classDef ctrl fill:#E8F5E9,stroke:#43A047,stroke-width:2px,color:#1B5E20
    classDef comm fill:#FFF8E1,stroke:#F9A825,stroke-width:2px,color:#E65100
    classDef proc fill:#EDE7F6,stroke:#5E35B1,stroke-width:2px,color:#311B92
    classDef store fill:#E0F7FA,stroke:#00ACC1,stroke-width:2px,color:#006064
    classDef out fill:#FFEBEE,stroke:#E53935,stroke-width:2px,color:#B71C1C
    class IN input
    class G,GB,CN,TH,INV,MC,MO proc
    class O1,BIN store
    class MK out
```

<sub>🟦 Đầu vào / cảm biến · 🟩 Vi điều khiển / bộ điều khiển · 🟨 Truyền thông · 🟪 Xử lý / AI · 🩵 Lưu trữ / Cloud · 🟥 Đầu ra / cơ cấu chấp hành</sub>

| Tham số (thanh bên) | Khoảng | Mặc định |
|---|---|---|
| Gaussian Blur kernel | 3–11 (số lẻ) | 5 |
| Otsu / ngưỡng tay | bật Otsu, hoặc ngưỡng 0–255 | Otsu, 120 |
| Kernel morphology | 3–11 (số lẻ) | 5 |
| Số lần Close / Open | 1–5 / 1–5 | 2 / 1 |
| Canny | **Auto Canny** (σ = 0.33 quanh trung vị: low = (1−σ)·median, high = (1+σ)·median) hoặc Low/High tay | Auto; 60 / 150 |

Bấm **🚀 XỬ LÝ ẢNH** thì mỗi ảnh hiển thị thành một hàng 6 cột: *Gốc, Gray, Blur, Canny, Binary, MASK*. Ảnh kết quả được ghi vào `output/`.

## 2. Dữ liệu và kết quả trong repo
- `data/`: 36 ảnh (720×845) chụp từ trên xuống. Mỗi ảnh có **một đồ vật** (bút dạ quang, điện thoại, tua vít, kéo, sạc, đồ chơi…) và **một thẻ marker** đen trắng trên nền vàng ở góc trái.
- `output/canny`, `output/binary`, `output/mask`: kết quả lần chạy được lưu kèm báo cáo.

Mình phân tích định lượng các mask đã lưu:

| Đánh giá mask trong `output/mask/` | Số ảnh |
|---|---|
| **Trắng toàn bộ (100 % "vật")**, mask hỏng | **16 / 36** |
| Vùng trắng chiếm 40–99 % khung hình (dính nền) | 13 / 36 |
| Vùng trắng ≤ 40 % | 7 / 36 |

Chạy lại pipeline với **tham số mặc định** (Blur 5, Otsu, kernel 5, Close 2, Open 1): vùng trắng chiếm trung vị **37.6 %** khung hình (6.5–52.8 %), trung vị **7.5 vùng liên thông** mỗi ảnh (tối đa 90). Trong khi đó vật thật chỉ chiếm vài phần trăm diện tích ảnh.

![Ví dụ: ảnh gốc – binary – mask đã lưu](docs/vi_du_anh_binary_mask.jpg)

*Từ trái sang: ảnh gốc, binary (Otsu), mask cuối. Hàng 1: vật và marker được tách, nhưng dính cả mép nền. Hàng 2–3: nền sáng không đều bị Otsu tách thành "vật", phép Close lấp đầy, nên mask gần như trắng toàn bộ.*

**Nguyên nhân chính:**
1. Ánh sáng **không đều** (vignetting, bóng đổ) trên nền carton. Ngưỡng **toàn cục** Otsu phân tách *vùng sáng với vùng tối của nền*, không phải *vật với nền*.
2. Quy tắc "trung bình > 127 thì đảo" chỉ đúng khi vật chiếm ít hơn nền **sau** khi ngưỡng đã đúng.
3. **Thẻ marker** tương phản cao luôn bị tính là vật. Close nhiều lần với kernel lớn nối các mảng nền lại thành một khối.

## 3. Cài đặt và chạy
```bash
pip install -r requirements.txt
streamlit run CodeNew.py        # đặt ảnh trong data/, kết quả ghi vào output/
```

## 4. Ưu điểm
- Pipeline rõ ràng, đúng trình tự kinh điển. Hiển thị **từng bước cạnh nhau**, rất trực quan cho việc học và báo cáo.
- **Tham số tương tác** (blur, ngưỡng, kernel, số lần close/open, Canny tay hoặc tự động) giúp quan sát ngay ảnh hưởng của từng tham số.
- Có **Auto Canny** theo trung vị, Otsu tự chọn ngưỡng, và bước tự đảo cực tính để mask luôn là vật trắng trên nền đen.
- Tự lưu kết quả từng giai đoạn ra thư mục riêng, có thể dùng làm nhãn hoặc so sánh về sau.

## 5. Nhược điểm / hạn chế
1. **Chất lượng mask thấp** trên bộ ảnh này: 16/36 mask trắng toàn bộ, đa số còn lại dính nền (xem mục 2).
2. **Không loại thẻ marker**, dù marker xuất hiện trong mọi ảnh.
3. **Một bộ tham số dùng cho tất cả ảnh**, trong khi độ sáng thay đổi theo từng ảnh. Không có cơ chế tự chọn tham số.
4. Canny được tính nhưng **không dùng** để tạo mask.
5. **Không có ground truth và chỉ số đánh giá** (IoU, Dice), nên không đo được chất lượng một cách khách quan.
6. Mỗi lần bấm nút, Streamlit xử lý và hiển thị lại **toàn bộ 36 ảnh × 6 cột**, khá chậm. Kết quả bị ghi đè, không lưu kèm tham số đã dùng.
7. Bản trong repo không có file báo cáo, chỉ có code và kết quả.
8. **Mask được lưu dạng JPG (nén mất dữ liệu)**: **20/36** file trong `output/mask/` có tới 16–18 mức xám thay vì chỉ 0 và 255 (kiểm tra bằng Pillow). Nếu dùng các mask này làm nhãn hoặc tính IoU thì cần phân ngưỡng lại, hoặc nên lưu dạng **PNG**.
9. **Bỏ thông tin màu ngay từ bước đầu**: nền carton vàng và đồ vật khác nhau rõ về màu, nhưng sau khi chuyển xám độ sáng của chúng có thể gần nhau. Đây là một nguyên nhân Otsu tách sai (mục 2).
10. **Quy tắc đảo cực tính dựa trên trung bình ảnh nhị phân** giả định vật luôn chiếm ít hơn 50 % diện tích. Khi Otsu đã tách sai (nền bị chia đôi), quy tắc này có thể đảo nhầm, khiến nền trở thành "vật".

## 6. Hướng khắc phục & tối ưu
- **Chuẩn hoá ánh sáng trước khi phân ngưỡng**: trừ nền bằng phép *top-hat/black-hat*, hoặc chia cho ảnh nền làm mờ mạnh (Gaussian σ lớn). Hoặc dùng **ngưỡng thích nghi** (`adaptiveThreshold`), CLAHE.
- **Dùng màu thay vì xám**: nền carton có độ bão hoà thấp và Hue ổn định, nên ngưỡng trên **kênh S (HSV)** hoặc khoảng cách màu tới nền (Lab) tách vật tốt hơn nhiều.
- **Loại marker**: phát hiện bằng `cv2.aruco` hoặc theo màu vàng, rồi xoá vùng đó khỏi mask. Hoặc giữ **thành phần liên thông lớn nhất** không chạm biên ảnh.
- **Kết hợp biên**: dùng Canny + dilate + `findContours` + fill để tạo mask, hoặc dùng mask thô làm khởi tạo cho **GrabCut** / watershed.
- Thêm nhãn tay cho vài ảnh và tính **IoU/Dice** để tìm tham số tốt nhất (grid search). Lưu tham số kèm kết quả. Cache kết quả và chỉ hiển thị ảnh đang chọn.
- Nâng cao: mô hình tách nền học sâu (U²-Net, SAM) để so sánh với phương pháp cổ điển.

## 🔐 Lỗ hổng còn tồn tại & hướng khắc phục (dành cho người tải về sử dụng)

> Đánh giá tĩnh mã nguồn ngày 13/12/2026. Dự án phục vụ **học tập**, chưa được kiểm thử bảo mật để dùng trong môi trường thật. Nếu tải về sử dụng, hãy đọc bảng dưới và khắc phục các mục 🔴 trước khi triển khai.

| # | Lỗ hổng | Vị trí | Mức | Rủi ro | Cách khắc phục |
|:-:|---|---|:-:|---|---|
| 1 | Streamlit lắng nghe trên mọi địa chỉ mạng | `streamlit run …` (mặc định) | 🟠 Trung bình | Ai cùng mạng LAN mở được địa chỉ *Network URL* là dùng được giao diện, không cần đăng nhập | Chạy `streamlit run app.py --server.address 127.0.0.1`; nếu cần chia sẻ, đặt sau reverse proxy có đăng nhập |
| 2 | Ghi đè kết quả vào thư mục `output/` | `CodeNew.py` (`cv2.imwrite` vào `CANNY_DIR`, `BINARY_DIR`, `MASK_DIR`) | 🟡 Thấp | Chạy lại sẽ ghi đè kết quả cũ, ảnh trùng tên bị thay thế mà không cảnh báo | Ghi vào thư mục có dấu thời gian, hoặc hỏi trước khi ghi đè |
| 3 | Xử lý mọi file trong `DATA_DIR`, không giới hạn kích thước | `CodeNew.py` (`Path(DATA_DIR).glob("*.*")`) | 🟡 Thấp | Ảnh rất lớn làm chương trình chậm/treo do hết RAM | Lọc theo đuôi ảnh hợp lệ và thu nhỏ ảnh trước khi xử lý |
| 4 | Thư viện không ghim phiên bản | `requirements.txt` | 🟡 Thấp | Cài vào thời điểm khác có thể kéo bản mới không tương thích hoặc bản đã bị lỗi bảo mật | Tạo môi trường ảo (`python -m venv .venv`), cài rồi `pip freeze > requirements.lock`; kiểm tra bằng `pip-audit` |

### ✅ Checklist trước khi chạy

- [ ] Chạy Streamlit ở `127.0.0.1`.
- [ ] Sao lưu thư mục `output/` nếu muốn giữ kết quả cũ.

---
*Báo cáo môn Xử lý ảnh số · Python, OpenCV, NumPy, Streamlit.*
