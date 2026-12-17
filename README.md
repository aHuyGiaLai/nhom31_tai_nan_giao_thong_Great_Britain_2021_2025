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
- **Lưu ý đặt tên tệp:** Sau khi tải 2 tệp CSV 5 năm gần nhất từ trang DfT (`dft-road-casualty-statistics-collision-last-5-years.csv` và `dft-road-casualty-statistics-casualty-last-5-years.csv`), đổi tên thành `collision.csv` và `casualty.csv` rồi đặt vào `data/raw/`.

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

5. Chạy bộ kiểm thử tự động offline (dùng dữ liệu mẫu trong `tests/du_lieu_mau/`):

```bash
pytest -q
```

## Cau truc thu muc

```text
nhom31_tai_nan_giao_thong_Great_Britain_2020_2025/
|-- README.md
|-- PHAN_CONG.md
|-- requirements.txt
|-- pytest.ini
|-- cau_hinh.yaml
|-- chay.py
|-- .gitignore
|-- data/
|   |-- raw/                           # chi doc: collision.csv, casualty.csv
|   |-- external/                      # bang tra cuu ngoai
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
|   |   |-- nap/
|   |   |   |-- casualty.csv
|   |   |   `-- collision.csv
|   |   |-- lam_sach_mau.csv
|   |   `-- phan_tich_mau.csv
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   |-- 1.0-khao-sat-ban-dau.ipynb
|   `-- 1.1-phan-tich-bo-sung.ipynb
|-- ket_qua/
|   |-- hinh/
|   |   |-- h1_vu_theo_gio_trong_tuan.png
|   |   |-- h2_vu_theo_loai_duong.png
|   |   `-- h3_ty_le_nghiem_trong.png
|   |-- bang/
|   |   |-- b1_tong_hop_day_of_week_gio.csv
|   |   `-- b2_tong_hop_road_type.csv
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

Quy trình làm sạch trong `BoLamSachTaiNan` (`src/tai_nan_gb/lam_sach.py`) vận hành bất biến trên bảng đã ghép (`652.821` dòng, `65` cột → `652.821` dòng, `66` cột sau khi tạo cột dẫn xuất `gio`) theo các quy tắc khai báo trong `cau_hinh.yaml`:

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| **Mã thiếu quy ước `-1` và chuỗi rỗng** (`20.418` ô trên các cột thuộc tính như `age_of_casualty`, `sex_of_casualty`, `road_type`, `urban_or_rural_area`, v.v.) | Chuyển chuỗi rỗng và giá trị `-1` trên đúng danh sách `chuan_hoa_danh_muc.cot_ma_thieu` thành `NA`; giữ nguyên giá trị âm hợp lệ ở các cột tọa độ (như kinh độ). | Tránh hiểu nhầm mã `-1` của chuẩn STATS19 là giá trị số/danh mục hợp lệ, đồng thời không làm hỏng dữ liệu địa lý mang dấu âm. |
| **Bản ghi trùng lặp hoàn toàn** (`0` dòng phát hiện trên tập 2021–2025) | Kiểm tra và loại bỏ bằng `drop_duplicates()` trước các bước chuẩn hóa. | Bảo đảm mỗi dòng ứng với đúng một nạn nhân duy nhất, phòng ngừa đếm lặp khi thay đổi nguồn dữ liệu đầu vào. |
| **Sai lệch kiểu dữ liệu & chuỗi ngày/giờ thô** (`1.305.642` ô xử lý, gồm toàn bộ `652.821` giá trị `date` và `652.821` giá trị `time`) | Ép kiểu các cột định danh (`collision_index`, `collision_ref_no`, LSOA) về `string`, các cột đếm/tuổi về `Int64`, và phân tích `date` (`%d/%m/%Y`), `time` (`%H:%M`) sang `datetime`; trích thêm cột dẫn xuất `gio` (`Int64`). | Ngăn mất số `0` đầu ở mã định danh, hỗ trợ `NA` an toàn với kiểu nguyên `Int64`, và tạo cột `gio` chuẩn xác để gom nhóm theo khung giờ. |
| **Giá trị tuổi ngoài miền hợp lệ** (`age_of_casualty < 0` hoặc `> 110`) | Chuyển các giá trị ngoài `[0, 110]` thành `NA` thay vì xóa cả dòng. | Giữ lại hồ sơ vụ tai nạn và thương vong để không làm sai lệch tổng số vụ (`so_vu`) và tỷ lệ nghiêm trọng theo loại đường/khung giờ. |
| **Thiếu khóa chính & cột phụ thiếu nhiều** (`0` dòng thiếu khóa, `0` cột bị loại do vượt ngưỡng `50%`) | Chỉ loại dòng nếu thiếu khóa ghép `collision_index` hoặc `casualty_reference`; loại cột không bắt buộc nếu tỷ lệ thiếu `> 0.5`; giữ lại `NA` ở các cột còn lại. | Bảo toàn tối đa số quan sát hợp lệ (`652.821 / 652.821` dòng được giữ) và không làm rỗng các cột phục vụ phân tích chính. |
| **Mã số danh mục khó đọc** (`4.563.435` ô trên 7 cột: `collision_severity`, `casualty_severity`, `casualty_class`, `sex_of_casualty`, `day_of_week`, `road_type`, `urban_or_rural_area`) | Ánh xạ mã số STATS19 sang nhãn tiếng Anh tường minh theo `chuan_hoa_danh_muc.bang_ma`; giữ nguyên mã lạ nếu không có trong bảng tra cứu. | Giúp bảng tổng hợp, JSON đầu ra và nhãn trục biểu đồ trực quan, dễ đối chiếu với tài liệu DfT mà không làm mất dữ liệu ngoại lệ. |

## Ket qua chinh

Chạy toàn bộ pipeline (`python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml`) trên dữ liệu 2021–2025 hoàn tất trong **`45,52` giây** (`652.821` dòng nạn nhân sạch ứng với `513.801` vụ tai nạn duy nhất, `seed = 20262`). Kết quả chính trong `ket_qua/tom_tat.json`:

1. **Khung giờ có nhiều vụ tai nạn nhất (`khung_gio_nhieu_nhat`):** **`Friday - 15`** (Thứ Sáu, khung 15:00–15:59) với **`7.671` vụ** (`9.718` nạn nhân, tỷ lệ nghiêm trọng `19,20%`). Các khung giờ cao điểm kế tiếp cũng tập trung vào chiều muộn các ngày trong tuần: Thứ Sáu 16h (`7.413` vụ), Thứ Sáu 17h (`7.328` vụ), Thứ Tư 17h (`7.297` vụ) và Thứ Ba 17h (`7.281` vụ). Ngược lại, số vụ thấp nhất rơi vào rạng sáng ngày thường (Thứ Ba 3h: `294` vụ; Thứ Năm 4h: `295` vụ), nhưng tỷ lệ thương vong nghiêm trọng ở khung giờ này lại cao hơn rõ rệt (`28,61%`–`29,49%`).
2. **Loại đường ghi nhận nhiều vụ tai nạn nhất (`loai_duong_nhieu_vu_nhat`):** **`Single carriageway`** với **`373.065` vụ** (chiếm **`72,61%`** tổng số vụ) và **`471.450` nạn nhân**.
3. **Loại đường có tỷ lệ thương vong nghiêm trọng cao nhất (`ty_le_nghiem_trong_cao_nhat_theo_loai_duong`):** **`Single carriageway (22,64%)`** — dẫn đầu cả về quy mô số vụ lẫn mức độ nghiêm trọng.

Chi tiết phân bố theo loại đường (`ket_qua/bang/b2_tong_hop_road_type.csv`):

| Loại đường (`road_type`) | Số vụ (`so_vu`) | Tổng nạn nhân (`tong_nan_nhan`) | Tỷ lệ nghiêm trọng (`ty_le_fatal_serious`) |
| :--- | :---: | :---: | :---: |
| `Single carriageway` | 373.065 | 471.450 | 22,64% |
| `Dual carriageway` | 76.119 | 105.094 | 18,58% |
| `Roundabout` | 31.178 | 37.451 | 15,16% |
| `Unknown` | 13.060 | 14.178 | 8,55% |
| `One way street` | 11.550 | 13.000 | 16,55% |
| `Slip road` | 8.829 | 11.648 | 14,78% |

Các đầu ra trực quan hóa và tổng hợp được sinh tự động tại:
- `ket_qua/hinh/h1_vu_theo_gio_trong_tuan.png` — Bản đồ nhiệt số vụ theo thứ trong tuần và giờ trong ngày.
- `ket_qua/hinh/h2_vu_theo_loai_duong.png` — Biểu đồ cột ngang số vụ theo loại đường.
- `ket_qua/hinh/h3_ty_le_nghiem_trong.png` — Biểu đồ cột ngang tỷ lệ thương vong nghiêm trọng (`Fatal` & `Serious`) theo loại đường.
- `ket_qua/bang/b1_tong_hop_day_of_week_gio.csv`, `ket_qua/bang/b2_tong_hop_road_type.csv` và `ket_qua/tom_tat.json`.

## Moi truong

- **Phiên bản Python:** `Python 3.14.7`
- **Hệ điều hành đã chạy thử:** Windows 11
