"""Kiem thu lam sach va thong ke tren bang mau, khong can data/raw."""

from pathlib import Path
import sys

import pandas as pd
import pytest
import yaml
from pandas.testing import assert_frame_equal

THU_MUC_GOC = Path(__file__).resolve().parents[1]
TEP_MAU = Path(__file__).resolve().parent / "du_lieu_mau" / "lam_sach_mau.csv"
sys.path.insert(0, str(THU_MUC_GOC / "src"))

from tai_nan_gb.cau_hinh import CauHinh
from tai_nan_gb.lam_sach import BoLamSachTaiNan, lam_sach, thong_ke_lam_sach
from tai_nan_gb.lop_co_so import BangRongError, CauHinhError, CotRongError, LoiNhom, ThieuCotError


@pytest.fixture
def bang() -> pd.DataFrame:
    return pd.read_csv(TEP_MAU, dtype={"collision_index": "string", "age_of_casualty": "string"})


@pytest.fixture
def cau_hinh() -> dict:
    return yaml.safe_load((THU_MUC_GOC / "cau_hinh.yaml").read_text(encoding="utf-8"))


def test_lam_sach_du_lieu_thuong(bang: pd.DataFrame) -> None:
    sach = lam_sach(bang)

    assert sach["collision_index"].tolist() == ["001", "002", "003"]
    assert sach["gio"].tolist() == [8, 16, 18]
    assert sach["date"].iloc[0] == pd.Timestamp("2024-01-01")
    assert sach["road_type"].tolist() == ["Dual carriageway", "Single carriageway", "Roundabout"]
    assert sach["casualty_severity"].tolist() == ["Serious", "Fatal", "Slight"]
    assert str(sach["age_of_casualty"].dtype) == "Int64"
    assert sach["age_of_casualty"].iloc[0] == 35
    assert sach["age_of_casualty"].iloc[1:].isna().all()
    assert sach["longitude"].iloc[0] == -1.0
    assert "ghi_chu" not in sach.columns


def test_lam_sach_khong_sua_dau_vao_va_lap_lai(bang: pd.DataFrame) -> None:
    bang.index = pd.Index([4, 4, 8, 9], name="dong")
    ban_goc = bang.copy(deep=True)

    lan_dau = lam_sach(bang)
    lan_sau = lam_sach(bang)

    assert_frame_equal(bang, ban_goc)
    assert_frame_equal(lan_dau, lan_sau)
    assert lan_dau.attrs == lan_sau.attrs
    assert lan_dau.index.equals(pd.Index([4, 4, 8], name="dong"))


def test_thong_ke_lam_sach_doi_chieu_tinh_tay(bang: pd.DataFrame) -> None:
    sach = lam_sach(bang)

    # 1 tuoi ma -1 va 2 o ghi_chu bi loai. O ghi_chu chi co dau cach chi dem mot lan.
    # 1 dong trung. 2 o tuoi va 6 o ngay/gio duoc chuyen. 6 danh muc tren 3 dong doi nhan.
    assert thong_ke_lam_sach(bang, sach) == {
        "gia_tri_thieu": 3,
        "ban_ghi_trung": 1,
        "kieu_sai": 8,
        "danh_muc_chuan_hoa": 18,
    }


def test_lam_sach_bang_rong(bang: pd.DataFrame) -> None:
    with pytest.raises(BangRongError):
        lam_sach(bang.iloc[:0])


def test_lam_sach_thieu_cot_bat_buoc(bang: pd.DataFrame) -> None:
    with pytest.raises(ThieuCotError, match="time"):
        lam_sach(bang.drop(columns="time"))


def test_lam_sach_cot_bat_buoc_toan_thieu(bang: pd.DataFrame) -> None:
    bang["time"] = "sai"

    with pytest.raises(CotRongError, match="time"):
        lam_sach(bang)


@pytest.mark.parametrize("cot", ["collision_index", "casualty_reference"])
def test_lam_sach_loai_dong_thieu_khoa(bang: pd.DataFrame, cot: str) -> None:
    bang.loc[1, cot] = pd.NA

    sach = lam_sach(bang)

    assert sach["collision_index"].tolist() == ["001", "003"]
    assert sach.index.tolist() == [0, 2]


@pytest.mark.parametrize("tuoi_sai", ["111", "4.5"])
def test_lam_sach_tuoi_ngoai_mien_hoac_khong_nguyen(bang: pd.DataFrame, tuoi_sai: str) -> None:
    bang.loc[2, "age_of_casualty"] = tuoi_sai

    sach = lam_sach(bang)

    assert len(sach) == 3
    assert pd.isna(sach.loc[2, "age_of_casualty"])


def test_lam_sach_loc_nam_theo_cau_hinh(bang: pd.DataFrame, cau_hinh: dict) -> None:
    cau_hinh["nguong_lam_sach"]["nam_ket_thuc"] = 2024

    sach = BoLamSachTaiNan(CauHinh(cau_hinh)).lam_sach(bang)

    assert sach["collision_index"].tolist() == ["001"]


def test_lam_sach_nguong_thieu_khong_hop_le(bang: pd.DataFrame, cau_hinh: dict) -> None:
    cau_hinh["nguong_lam_sach"]["ty_le_thieu_toi_da"] = 1.1

    with pytest.raises(CauHinhError, match="ty_le_thieu_toi_da"):
        BoLamSachTaiNan(CauHinh(cau_hinh)).lam_sach(bang)


def test_thong_ke_lam_sach_thieu_metadata(bang: pd.DataFrame) -> None:
    with pytest.raises(LoiNhom, match="Thieu metadata"):
        thong_ke_lam_sach(bang, bang.copy())


@pytest.mark.parametrize("gia_tri", [-1, True])
def test_thong_ke_lam_sach_bo_dem_sai(bang: pd.DataFrame, gia_tri: int) -> None:
    sach = lam_sach(bang)
    sach.attrs["thong_ke_lam_sach"]["so_luong"]["ban_ghi_trung"] = gia_tri

    with pytest.raises(LoiNhom, match="So dem"):
        thong_ke_lam_sach(bang, sach)


def test_thong_ke_lam_sach_tra_ban_sao(bang: pd.DataFrame) -> None:
    sach = lam_sach(bang)
    thong_ke = thong_ke_lam_sach(bang, sach)
    thong_ke["ban_ghi_trung"] = 0

    assert thong_ke_lam_sach(bang, sach)["ban_ghi_trung"] == 1
