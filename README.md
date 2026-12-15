# Phân tích phân bố theo khung giờ, loại đường và mức độ thương vong tai nạn giao thông tại Great Britain (2021–2025)

## Cau hoi phan tich

> Tai nạn giao thông tập trung vào khung giờ nào trong tuần, và mức tập trung đó khác nhau ra sao giữa các loại đường?

Cụ thể, quy trình phân tích (cấu hình tại `cau_hinh.yaml`) trả lời trực tiếp 3 chỉ số sau:

1. **`khung_gio_nhieu_nhat`**: Khung giờ và thứ trong tuần (`day_of_week`, `gio`) có số vụ tai nạn (`so_vu` — số `collision_index` duy nhất) cao nhất.
2. **`loai_duong_nhieu_vu_nhat`**: Loại đường (`road_type`) ghi nhận nhiều vụ tai nạn (`so_vu`) nhất.
3. **`ty_le_nghiem_trong_cao_nhat_theo_loai_duong`**: Loại đường (`road_type`) có tỷ lệ thương vong nghiêm trọng (`ty_le_fatal_serious` — tỷ lệ nạn nhân mức `Fatal` hoặc `Serious` trên tổng số nạn nhân hợp lệ) cao nhất.

## Nguon du lieu

Dự án sử dụng 2 tập dữ liệu mở **Road Safety Data (STATS19)** giai đoạn 5 năm gần nhất (2021–2025) do **UK Department for Transport (DfT)** công bố, đặt trong thư mục `data/raw/`:

| Nguồn | Tên cấu hình / Tệp trong `data/raw/` | Mô tả ngắn | Định dạng | Quy mô gốc | Khóa ghép (`merge`) | Đường dẫn & Giấy phép |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| Nguồn 1 | `tai_nan_gb` / `collision.csv` | Chi tiết từng vụ tai nạn giao thông tại Great Britain (thời gian, thứ trong tuần, loại đường, mức độ vụ tai nạn, hạ tầng, thời tiết). | CSV | 513.801 dòng, 44 cột | `collision_index` | [UK DfT Road Safety Data](https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-last-5-years.csv) · [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) |
| Nguồn 2 | `nan_nhan_gb` / `casualty.csv` | Chi tiết từng nạn nhân liên quan đến từng vụ tai nạn (vai trò, giới tính, tuổi, mức độ thương vong). | CSV | 652.821 dòng, 24 cột | `collision_index` | [UK DfT Road Safety Data](https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-casualty-last-5-years.csv) · [OGL v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/) |

- **Quy tắc hợp nhất (`cau_hinh.yaml`):** Ghép `left merge` (`many-to-one`) lấy `nan_nhan_gb` (`casualty.csv`) làm nguồn chính và `tai_nan_gb` (`collision.csv`) làm nguồn phụ theo khóa `collision_index` (mỗi dòng sau ghép là một nạn nhân; bỏ cột trùng tên ở nguồn phụ `tai_nan_gb` để giữ bản của nguồn chính).
- **Lưu ý đặt tên tệp:** Sau khi tải 2 tệp CSV 5 năm gần nhất từ trang DfT (`dft-road-casualty-statistics-collision-last-5-years.csv` và `dft-road-casualty-statistics-casualty-last-5-years.csv`), đổi tên thành `collision.csv` và `casualty.csv` rồi đặt vào `data/raw/` (tuyệt đối không mở và lưu lại bằng Excel). Chi tiết ý nghĩa, kiểu dữ liệu và miền giá trị từng cột được mô tả tại `tai_lieu/tu_dien_du_lieu.md`.

## Cach chay

1. Clone kho mã nguồn và di chuyển vào thư mục gốc của dự án:

```bash
git clone https://github.com/aHuyGiaLai/nhom31_tai_nan_giao_thong_Great_Britain_2020_2025.git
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

- Trên Linux:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
```

3. Tải 2 tệp dữ liệu thô (`collision.csv` và `casualty.csv`) từ liên kết ở mục **Nguon du lieu** và đặt vào `data/raw/`.

4. Chạy toàn bộ quy trình phân tích (hoặc chạy riêng từng giai đoạn):

```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Chạy riêng từng giai đoạn khi cần kiểm tra:

```bash
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

1. Chạy bộ kiểm thử tự động offline (dùng dữ liệu mẫu trong `tests/du_lieu_mau/`):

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
|   |-- raw/                           # chi doc: collision.csv, casualty.csv
|   |-- external/                      # bang tra cuu ngoai (neu co)
|   |-- interim/                       # du lieu trung gian sinh ra tu ma
|   `-- processed/                     # du lieu sach sinh ra tu ma
|-- src/
|   `-- tai_nan_gb/
|       |-- __init__.py                # xuat 6 ham cong khai cua goi
|       |-- cau_hinh.py                # lop CauHinh doc va kiem tra cau_hinh.yaml
|       |-- lop_co_so.py               # phan cap ngoai le rieng va lop truu tuong NguonNap
|       |-- nap.py                     # lop NapCSV, NapExcel va ham nap_du_lieu
|       |-- lam_sach.py                # lop BoLamSachTaiNan, BoThongKeLamSach va ham lam_sach, thong_ke_lam_sach
|       |-- phan_tich.py               # lop TongHop, TraLoiCauHoi va ham tong_hop, tra_loi_cau_hoi
|       `-- bieu_do.py                 # lop VeBieuDo va ham ve_bieu_do
|-- tests/
|   |-- du_lieu_mau/
|   |   `-- phan_tich_mau.csv
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/
|   |   |-- h1_vu_theo_gio_trong_tuan.png
|   |   |-- h2_vu_theo_loai_duong.png
|   |   `-- h3_ty_le_nghiem_trong.png
|   |-- bang/
|   |-- tom_tat.json
|   `-- nhat_ky.log
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

## Danh sach lop

| Tên lớp | Tệp chứa | Trách nhiệm |
| :--- | :--- | :--- |
| `CauHinh` | `src/tai_nan_gb/cau_hinh.py` | Đọc `cau_hinh.yaml`, kiểm tra lược đồ cấu hình và cung cấp tham số an toàn |
| `LoiNhom`, `CauHinhError`, `NapDuLieuError`, `ThieuCotError`, `BangRongError`, `CotRongError`, `GiaTriCotKhongHopLeError`, `GhiTepError` | `src/tai_nan_gb/lop_co_so.py` | Phân cấp ngoại lệ riêng kế thừa `Exception` để thông báo lỗi tường minh theo cấu hình, tệp, bảng, cột và thao tác ghi tệp. |
| `NguonNap` | `src/tai_nan_gb/lop_co_so.py` | Lớp trừu tượng (`abc.ABC`) định nghĩa giao diện `nap()` và phương thức tĩnh `chon()` để chọn bộ nạp phù hợp theo đuôi tệp. |
| `NapCSV` | `src/tai_nan_gb/nap.py` | Kế thừa `NguonNap` để đọc tệp CSV đơn hoặc đọc và hợp nhất `left merge (many-to-one)` hai nguồn CSV theo `cau_hinh.yaml`. |
| `NapExcel` | `src/tai_nan_gb/nap.py` | Kế thừa `NguonNap` để đọc sheet đầu tiên của tệp Excel `.xlsx` và kiểm tra lược đồ cột bắt buộc. |
| `BoLamSachTaiNan` | `src/tai_nan_gb/lam_sach.py` | Làm sạch bất biến bảng dữ liệu đã ghép (loại trùng, chuẩn hóa mã thiếu, ép kiểu, lọc miền giá trị) theo `cau_hinh.yaml`. |
| `BoThongKeLamSach` | `src/tai_nan_gb/lam_sach.py` | Đối chiếu của cặp bảng trước/sau và trích xuất số liệu.|
| `TongHop` | `src/tai_nan_gb/phan_tich.py` | Gom nhóm dữ liệu đã làm sạch để tính số vụ tai nạn duy nhất (`so_vu`), tổng nạn nhân và tỷ lệ thương vong nghiêm trọng (`ty_le_fatal_serious`). |
| `TraLoiCauHoi` | `src/tai_nan_gb/phan_tich.py` | Sử dụng `TongHop` (quan hệ chứa) để tính và trả về kết quả cho từng câu hỏi phân tích khai báo trong `cau_hinh.yaml`. |
| `VeBieuDo` | `src/tai_nan_gb/bieu_do.py` | Vẽ và lưu bản đồ nhiệt cùng biểu đồ cột ngang định dạng `.png` vào thư mục đầu ra theo `cau_hinh.yaml`. |

## Quyet dinh lam sach du lieu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |

lam sau khi chay

## Ket qua chinh
lam sau khi chay

## Moi truong

- **Phiên bản Python:** `Python 3.14.7`
- **Hệ điều hành đã chạy thử:** Windows 11 / Linux
