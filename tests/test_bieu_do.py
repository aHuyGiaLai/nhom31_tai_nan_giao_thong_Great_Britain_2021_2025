from __future__ import annotations

import copy
from pathlib import Path
import sys

from PIL import Image
import numpy as np
import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parents[1]
DUONG_DAN_SRC = THU_MUC_GOC / "src"
if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))

from tai_nan_gb.bieu_do import VeBieuDo, ve_bieu_do
from tai_nan_gb.cau_hinh import CauHinh
from tai_nan_gb.lop_co_so import (
    BangRongError,
    CauHinhError,
    CotRongError,
    GhiTepError,
    GiaTriCotKhongHopLeError,
    ThieuCotError,
)


def _tao_bang_mau() -> pd.DataFrame:
    """Tao DataFrame mau nho theo dung luoc do cot cua du an."""
    return pd.DataFrame(
        {
            "collision_index": ["A01", "A01", "A02", "A03", "A04", "A05", "A06"],
            "day_of_week": [
                "Monday",
                "Monday",
                "Friday",
                "Friday",
                "Sunday",
                "Wednesday",
                "Saturday",
            ],
            "gio": [8, 8, 17, 18, 22, 9, 14],
            "road_type": [
                "Single carriageway",
                "Single carriageway",
                "Dual carriageway",
                "Roundabout",
                "Single carriageway",
                "Slip road",
                "Roundabout",
            ],
            "casualty_severity": [
                "Fatal",
                "Slight",
                "Serious",
                "Slight",
                "Slight",
                "Fatal",
                "Serious",
            ],
        }
    )


def test_ve_bieu_do_hop_le(tmp_path: Path) -> None:
    """Kiem tra ve_bieu_do tao du 3 tep PNG >= 150 DPI va khong sua df goc."""
    df_mau = _tao_bang_mau()
    ban_sao = df_mau.copy(deep=True)

    duong_dan_ra = ve_bieu_do(df_mau, tmp_path)

    pd.testing.assert_frame_equal(df_mau, ban_sao)
    assert len(duong_dan_ra) == 3
    ten_mong_doi = [
        "h1_vu_theo_gio_trong_tuan.png",
        "h2_vu_theo_loai_duong.png",
        "h3_ty_le_nghiem_trong.png",
    ]
    assert [p.name for p in duong_dan_ra] == ten_mong_doi

    for tep in duong_dan_ra:
        assert tep.is_file()
        assert tep.parent == tmp_path
        du_lieu_byte = tep.read_bytes()
        assert len(du_lieu_byte) > 0
        assert du_lieu_byte.startswith(b"\x89PNG\r\n\x1a\n")
        with Image.open(tep) as anh:
            dpi_x, dpi_y = anh.info.get("dpi", (0, 0))
            assert round(dpi_x) >= 150
            assert round(dpi_y) >= 150


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Ca bien: bang du lieu rong phai phat BangRongError."""
    df_rong = _tao_bang_mau().iloc[0:0].copy()
    with pytest.raises(BangRongError):
        ve_bieu_do(df_rong, tmp_path)


def test_ve_bieu_do_thieu_cot(tmp_path: Path) -> None:
    """Ca bien: bang thieu cot bat buoc (road_type hoac gio) phai phat ThieuCotError."""
    df_thieu_duong = _tao_bang_mau().drop(columns=["road_type"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu_duong, tmp_path)

    df_thieu_gio = _tao_bang_mau().drop(columns=["gio"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu_gio, tmp_path)


def test_ve_bieu_do_cot_toan_null(tmp_path: Path) -> None:
    """Ca bien: cot can ve toan gia tri null phai phat CotRongError."""
    df_null = _tao_bang_mau()
    df_null["road_type"] = np.nan
    with pytest.raises(CotRongError):
        ve_bieu_do(df_null, tmp_path)


def test_ve_bieu_do_loi_ghi_tep(tmp_path: Path) -> None:
    """Ca bien: truyen duong dan la tep thuong lam thu_muc_ra phai phat GhiTepError."""
    tep_chan = tmp_path / "khong_phai_thu_muc.txt"
    tep_chan.write_text("noi dung", encoding="utf-8")

    with pytest.raises(GhiTepError):
        ve_bieu_do(_tao_bang_mau(), tep_chan)


def test_ve_bieu_do_du_lieu_khac_cung_luoc_do(tmp_path: Path) -> None:
    """Kiem tra chay duoc voi gia tri nhom moi va ty le nghiem trong bang 0%."""
    df_khac = pd.DataFrame(
        {
            "collision_index": ["K1", "K2", "K3", "K4"],
            "day_of_week": ["Thu Hai", "Thu Ba", "Thu Hai", "Thu Tu"],
            "gio": [0, 23, 0, 12],
            "road_type": ["Duong noi bo", "Quoc lo moi", "Duong noi bo", "Duong cao toc"],
            "casualty_severity": ["Slight", "Slight", "Slight", "Slight"],
        }
    )

    ket_qua = ve_bieu_do(df_khac, tmp_path)
    assert len(ket_qua) == 3
    assert all(tep.is_file() and tep.stat().st_size > 0 for tep in ket_qua)


def test_ve_bieu_do_doi_tuong_va_cau_hinh_loi(tmp_path: Path) -> None:
    """Kiem tra thuoc tinh/phuong thuc dac biet cua VeBieuDo va loi cau hinh."""
    cau_hinh_chuan = CauHinh.mac_dinh()
    bo_ve = VeBieuDo(cau_hinh_chuan)

    assert bo_ve.dpi == cau_hinh_chuan["bieu_do.dpi"]
    assert len(bo_ve) == 0

    ket_qua = bo_ve.ve_tat_ca(_tao_bang_mau(), tmp_path)
    assert len(bo_ve) == len(ket_qua) == 3
    assert "VeBieuDo(" in repr(bo_ve)

    du_lieu_dpi_thap = copy.deepcopy(cau_hinh_chuan._du_lieu)
    du_lieu_dpi_thap["bieu_do"]["dpi"] = 100
    with pytest.raises(CauHinhError):
        VeBieuDo(CauHinh(du_lieu_dpi_thap))

    du_lieu_loai_la = copy.deepcopy(cau_hinh_chuan._du_lieu)
    du_lieu_loai_la["bieu_do"]["danh_sach"][0]["loai"] = "tron"
    with pytest.raises(CauHinhError):
        VeBieuDo(CauHinh(du_lieu_loai_la))

    du_lieu_thieu_do = copy.deepcopy(cau_hinh_chuan._du_lieu)
    del du_lieu_thieu_do["bieu_do"]["danh_sach"][1]["do"]
    with pytest.raises(CauHinhError):
        VeBieuDo(CauHinh(du_lieu_thieu_do))


def test_ve_bieu_do_ma_muc_do_chua_chuan_hoa(tmp_path: Path) -> None:
    """Ca bien: cot muc do chua chuan hoa nhan phai phat GiaTriCotKhongHopLeError."""
    df_tho = _tao_bang_mau().head(2).assign(casualty_severity=[1, 3])
    with pytest.raises(GiaTriCotKhongHopLeError):
        ve_bieu_do(df_tho, tmp_path)
