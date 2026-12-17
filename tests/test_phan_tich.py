from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parents[1]
DUONG_DAN_SRC = THU_MUC_GOC / "src"
if str(DUONG_DAN_SRC) not in sys.path:
    sys.path.insert(0, str(DUONG_DAN_SRC))

from tai_nan_gb.cau_hinh import CauHinh
from tai_nan_gb.lop_co_so import (
    BangRongError,
    CotRongError,
    GiaTriCotKhongHopLeError,
    ThieuCotError,
)
from tai_nan_gb.phan_tich import TongHop, TraLoiCauHoi, tong_hop, tra_loi_cau_hoi

TEP_DU_LIEU_MAU = THU_MUC_GOC / "tests" / "du_lieu_mau" / "phan_tich_mau.csv"


def _doc_bang_mau() -> pd.DataFrame:
    """Doc bang du lieu mau dung cho kiem thu phan tich."""
    return pd.read_csv(TEP_DU_LIEU_MAU)


def test_tong_hop_truong_hop_thuong() -> None:
    """Kiem tra tong_hop tinh dung so vu, tong nan nhan va ty le tren tep mau."""
    df_mau = _doc_bang_mau()
    kq = tong_hop(df_mau, ["road_type"]).sort_values("road_type").reset_index(drop=True)

    assert list(kq.columns) == [
        "road_type",
        "so_vu",
        "tong_nan_nhan",
        "ty_le_fatal_serious",
    ]
    assert len(kq) == 2

    dong_roundabout = kq.loc[kq["road_type"] == "Roundabout"].iloc[0]
    assert dong_roundabout["so_vu"] == 2
    assert dong_roundabout["tong_nan_nhan"] == 3
    assert dong_roundabout["ty_le_fatal_serious"] == pytest.approx(2 / 3 * 100)

    dong_single = kq.loc[kq["road_type"] == "Single carriageway"].iloc[0]
    assert dong_single["so_vu"] == 2
    assert dong_single["tong_nan_nhan"] == 3
    assert dong_single["ty_le_fatal_serious"] == pytest.approx(1 / 3 * 100)


def test_tong_hop_nhieu_cot() -> None:
    """Kiem tra nhom theo nhieu cot, nhan muc do va __len__ cua TongHop."""
    df = pd.DataFrame(
        {
            "collision_index": ["C1", "C1", "C2", "C3"],
            "day_of_week": ["Monday", "Monday", "Tuesday", "Tuesday"],
            "gio": [8, 8, 17, 17],
            "casualty_severity": ["Fatal", "Slight", "Serious", "Slight"],
        }
    )
    ban_goc = df.copy()

    bo_tong_hop = TongHop(CauHinh.mac_dinh())
    assert len(bo_tong_hop) == 0

    kq = bo_tong_hop.chay(df, ["day_of_week", "gio"])
    kq = kq.sort_values(["day_of_week", "gio"]).reset_index(drop=True)

    assert len(bo_tong_hop) == 2
    assert df.equals(ban_goc)

    dong_monday = kq.loc[kq["day_of_week"] == "Monday"].iloc[0]
    assert dong_monday["gio"] == 8
    assert dong_monday["so_vu"] == 1
    assert dong_monday["tong_nan_nhan"] == 2
    assert dong_monday["ty_le_fatal_serious"] == 50.0


def test_tong_hop_bang_rong() -> None:
    """Kiem tra ca bien bang dau vao rong phai phat BangRongError."""
    df_rong = pd.DataFrame(
        columns=["collision_index", "road_type", "casualty_severity"]
    )

    with pytest.raises(BangRongError):
        tong_hop(df_rong, ["road_type"])


def test_tong_hop_thieu_cot() -> None:
    """Kiem tra ca bien thieu cot bat buoc hoac danh sach theo rong."""
    df_mau = _doc_bang_mau()

    with pytest.raises(ThieuCotError):
        tong_hop(df_mau, ["cot_khong_ton_tai"])

    with pytest.raises(ThieuCotError):
        tong_hop(df_mau.drop(columns=["collision_index"]), ["road_type"])

    with pytest.raises(ThieuCotError):
        tong_hop(df_mau, [])


def test_tong_hop_cot_toan_thieu() -> None:
    """Kiem tra ca bien cot chi toan gia tri thieu phai phat CotRongError."""
    df_thieu_nhom = _doc_bang_mau()
    df_thieu_nhom["road_type"] = None

    with pytest.raises(CotRongError):
        tong_hop(df_thieu_nhom, ["road_type"])

    df_thieu_muc_do = _doc_bang_mau()
    df_thieu_muc_do["casualty_severity"] = float("nan")

    with pytest.raises(CotRongError):
        tong_hop(df_thieu_muc_do, ["road_type"])


def test_tong_hop_ma_muc_do_chua_chuan_hoa() -> None:
    """Kiem tra ma muc do tho phai bao loi kem ten cot."""
    df = _doc_bang_mau().head(2).assign(casualty_severity=[1, 3])

    with pytest.raises(GiaTriCotKhongHopLeError, match="casualty_severity"):
        tong_hop(df, ["road_type"])


def test_tra_loi_cau_hoi_truong_hop_thuong() -> None:
    """Doi chieu ba cau tra loi voi dap so tinh tay tren du lieu mau."""
    df_mau = _doc_bang_mau()
    # Bo V004 de nhom dan dau ve so vu la duy nhat: 2 vu so voi 1 vu.
    df_mau = df_mau.loc[df_mau["collision_index"] != "V004"]
    ban_goc = df_mau.copy()

    # Roundabout co 2 trong 3 nan nhan o muc Fatal hoac Serious.
    assert tra_loi_cau_hoi(df_mau) == {
        "khung_gio_nhieu_nhat": "Monday - 8",
        "loai_duong_nhieu_vu_nhat": "Roundabout",
        "ty_le_nghiem_trong_cao_nhat_theo_loai_duong": "Roundabout (66.67%)",
    }
    pd.testing.assert_frame_equal(df_mau, ban_goc)


def test_chay_kem_bang_truong_hop_thuong() -> None:
    """Kiem tra cau tra loi va hai bang tong hop tren du lieu mau."""
    df_mau = _doc_bang_mau()
    df_mau = df_mau.loc[df_mau["collision_index"] != "V004"]
    cau_hinh = CauHinh.mac_dinh()
    bo_tra_loi = TraLoiCauHoi(cau_hinh, TongHop(cau_hinh))

    ket_qua, cac_bang = bo_tra_loi.chay_kem_bang(df_mau)

    assert ket_qua == {
        "khung_gio_nhieu_nhat": "Monday - 8",
        "loai_duong_nhieu_vu_nhat": "Roundabout",
        "ty_le_nghiem_trong_cao_nhat_theo_loai_duong": "Roundabout (66.67%)",
    }
    assert set(cac_bang) == {("day_of_week", "gio"), ("road_type",)}
    assert cac_bang[("day_of_week", "gio")].to_dict(orient="list") == {
        "day_of_week": ["Monday", "Tuesday"],
        "gio": [8, 17],
        "so_vu": [2, 1],
        "tong_nan_nhan": [3, 2],
        "ty_le_fatal_serious": pytest.approx([2 / 3 * 100, 0]),
    }
    assert cac_bang[("road_type",)].to_dict(orient="list") == {
        "road_type": ["Roundabout", "Single carriageway"],
        "so_vu": [2, 1],
        "tong_nan_nhan": [3, 2],
        "ty_le_fatal_serious": pytest.approx([2 / 3 * 100, 0]),
    }


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Kiem tra bang co du cot nhung khong co dong."""
    df_rong = _doc_bang_mau().iloc[:0]

    with pytest.raises(BangRongError):
        tra_loi_cau_hoi(df_rong)


def test_tra_loi_cau_hoi_thieu_cot() -> None:
    """Kiem tra bang thieu cot bat buoc trong cau hoi ve khung gio."""
    df_thieu_cot = _doc_bang_mau().drop(columns=["gio"])

    with pytest.raises(ThieuCotError, match="gio"):
        tra_loi_cau_hoi(df_thieu_cot)


def test_tra_loi_cau_hoi_cot_toan_thieu() -> None:
    """Kiem tra cot muc do thuong vong chi co gia tri thieu."""
    df_thieu_muc_do = _doc_bang_mau().assign(casualty_severity=None)

    with pytest.raises(CotRongError, match="casualty_severity"):
        tra_loi_cau_hoi(df_thieu_muc_do)
