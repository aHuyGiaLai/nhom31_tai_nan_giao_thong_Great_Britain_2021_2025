# Phân tích điều kiện giao thông và mức độ thương vong do tai nạn giao thông tại Great Britain giai đoạn 2020 - 2025

## Cau hoi phan tich

> Điều kiện môi trường, cơ sở hạ tầng giao thông có mối liên hệ như thế nào với mức độ thương vong trong các vụ tai nạn tại Great Britain giai đoạn 2020 - 2025?

## Nguon du lieu

Dữ liệu mở về tai nạn và lưu lượng giao thông tại Great Britain được đặt trong thư mục `data/raw/` (chỉ đọc, không chỉnh sửa thủ công):

| Nguồn | Tên bộ dữ liệu / tệp | Mô tả ngắn | Định dạng | Khóa ghép (`merge`) | Đường dẫn / Giấy phép |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Nguồn 1 | `collision` (2020–2025) | Chi tiết từng vụ tai nạn giao thông (thời gian, điều kiện môi trường, hạ tầng đường, mức độ thương vong) | CSV | `collision_index` / `collision_ref_no` | `[Điền URL & giấy phép sử dụng]` |
| Nguồn 2 | `vehicle` (2020–2025) | Thông tin các phương tiện liên quan đến từng vụ tai nạn | CSV | `collision_index` / `collision_ref_no` | `[Điền URL & giấy phép sử dụng]` |
| Nguồn 3 (bổ sung) | `traffic count` (2000–2025) | Lưu lượng các loại phương tiện lưu thông theo ngày / trạm đếm | CSV | `[Điền khóa ghép nếu sử dụng]` | `[Điền URL & giấy phép sử dụng]` |

## Cach chay

1. Clone kho mã nguồn và di chuyển vào thư mục gốc của dự án:

```bash
git clone <URL_KHO_GITHUB>
cd nhom31_tai_nan_giao_thong_Great_Britain_2020_2025
```

2. Tạo môi trường ảo `.venv` và cài đặt các thư viện phụ thuộc:

```bash
python -m venv .venv
```

- Trên Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

- Trên Linux / macOS:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

3. Tải các tệp dữ liệu thô (`collision`, `vehicle`, `traffic count` nếu dùng) từ liên kết ở mục trên và đặt vào thư mục `data/raw/` (tuyệt đối không mở lưu lại bằng Excel); nếu có bảng tra cứu ngoài thì đặt vào `data/external/`.

4. Chạy toàn bộ quy trình phân tích từ nạp, làm sạch, tổng hợp đến xuất biểu đồ:

```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

5. Chạy bộ kiểm thử tự động offline (dùng dữ liệu mẫu trong `tests/du_lieu_mau/`, không cần `data/`):

```bash
pytest -q
```

## Cau truc thu muc

```text
nhom31_tai_nan_giao_thong_Great_Britain_2020_2025/
|-- README.md
|-- PHAN_CONG.md
|-- requirements.txt
|-- cau_hinh.yaml
|-- chay.py
|-- .gitignore
|-- data/
|   |-- raw/
|   |-- external/
|   |-- interim/
|   `-- processed/
|-- src/
|   `-- tai_nan_gb/
|       |-- __init__.py
|       |-- cau_hinh.py
|       |-- lop_co_so.py
|       |-- nap.py
|       |-- lam_sach.py
|       |-- phan_tich.py
|       `-- bieu_do.py
|-- tests/
|   |-- du_lieu_mau/
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/
|   |-- bang/
|   |-- tom_tat.json
|   `-- nhat_ky.log
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

## Danh sach lop

*(Ghi chú: Cần đối chiếu và cập nhật bảng này khớp hoàn toàn với tên lớp thật trong mã nguồn trước khi nộp bài.)*

| Tên lớp | Tệp chứa | Trách nhiệm |
| :--- | :--- | :--- |
| `CauHinhDuAn` | `src/tai_nan_gb/cau_hinh.py` | Đọc `cau_hinh.yaml`, kiểm tra tính hợp lệ và cung cấp tham số cấu hình cho toàn bộ dự án. |
| `LoiDuLieuError`, `ThieuCotError`, `DuLieuRongError`, `LoiCauHinhError` | `src/tai_nan_gb/lop_co_so.py` | Phân cấp ngoại lệ riêng kế thừa `Exception` để thông báo rõ lỗi theo tệp và cột. |
| `BoNapDuLieu` | `src/tai_nan_gb/lop_co_so.py` | Lớp trừu tượng (`abc.ABC`) định nghĩa giao diện chung cho các bộ nạp dữ liệu. |
| `NapTaiNanCsv` | `src/tai_nan_gb/nap.py` | Kế thừa `BoNapDuLieu` để đọc và kiểm tra lược đồ tệp dữ liệu chi tiết vụ tai nạn. |
| `NapPhuongTienCsv` | `src/tai_nan_gb/nap.py` | Kế thừa `BoNapDuLieu` để đọc và kiểm tra lược đồ tệp dữ liệu phương tiện liên quan. |
| `BoHopNhatNguon` | `src/tai_nan_gb/nap.py` | Hợp nhất các nguồn dữ liệu theo khóa ghép và xử lý tường minh các khóa không khớp. |
| `BoLamSachTaiNan` | `src/tai_nan_gb/lam_sach.py` | Làm sạch bất biến bảng dữ liệu (thiếu, trùng, sai kiểu, chuẩn hóa danh mục) theo `cau_hinh.yaml`. |
| `BoThongKeLamSach` | `src/tai_nan_gb/lam_sach.py` | Đối chiếu và thống kê số lượng ô/dòng đã xử lý trước và sau khi làm sạch. |
| `BoPhanTichTaiNan` | `src/tai_nan_gb/phan_tich.py` | Tổng hợp thống kê mô tả theo nhóm và theo thời gian bằng NumPy và pandas. |
| `BoTraLoiCauHoi` | `src/tai_nan_gb/phan_tich.py` | Sử dụng `BoPhanTichTaiNan` (quan hệ chứa) để tính các chỉ số trả lời trực tiếp câu hỏi phân tích. |
| `BoVeBieuDoTaiNan` | `src/tai_nan_gb/bieu_do.py` | Vẽ và lưu các biểu đồ kết quả định dạng `.png` (>= 150 dpi) vào thư mục đầu ra. |

## Quyet dinh lam sach du lieu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| Giá trị thiếu (`NaN` / rỗng / mã khuyết) | `[Cập nhật sau khi khảo sát dữ liệu thực tế]` | `[Nêu lý do và hệ quả nếu chọn cách xử lý khác]` |
| Bản ghi trùng lặp / trùng khóa ở bảng phải | `[Cập nhật sau khi khảo sát dữ liệu thực tế]` | `[Nêu lý do và hệ quả nếu không xử lý trước khi ghép]` |
| Kiểu dữ liệu sai (cột ngày/giờ, cột số) | `[Cập nhật sau khi khảo sát dữ liệu thực tế]` | `[Nêu lý do và hệ quả của cách xử lý khác]` |
| Danh mục chưa chuẩn hóa (ví dụ nhiên liệu, nhãn phân loại) | `[Cập nhật sau khi khảo sát dữ liệu thực tế]` | `[Nêu lý do và hệ quả của cách xử lý khác]` |

## Ket qua chinh

`[Cập nhật các con số trả lời câu hỏi phân tích sau khi chạy hoàn chỉnh toàn bộ quy trình; bắt buộc trùng khớp từng con số với ket_qua/tom_tat.json, tai_lieu/BAO_CAO.pdf và tai_lieu/SLIDE.pdf.]`

## Moi truong

- **Phiên bản Python:** `[Cập nhật phiên bản Python trong .venv khi chốt kho, ví dụ: 3.11.x / 3.14.7]`
- **Hệ điều hành đã chạy thử:** Windows 11 / Arch Linux
