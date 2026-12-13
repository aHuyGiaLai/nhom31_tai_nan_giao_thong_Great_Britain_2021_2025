"""Kiem thu offline bang du lieu nho, khong doc data/raw."""

from copy import deepcopy
from pathlib import Path
import sys

import pandas as pd
import pytest
import yaml
from pandas.testing import assert_frame_equal

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tai_nan_gb.cau_hinh import CauHinh
from tai_nan_gb.lam_sach import BoLamSachTaiNan, lam_sach, thong_ke_lam_sach
from tai_nan_gb.lop_co_so import BangRongError, CauHinhError, CotRongError, LoiNhom, ThieuCotError


@pytest.fixture
def cau_hinh():
    ...


@pytest.fixture
def bang():
    ...


def test_lam_sach_du_lieu_thuong(bang):
    ...


def test_lam_sach_khong_sua_dau_vao_va_lap_lai(bang, cau_hinh):
    ...


def test_thong_ke_lam_sach_doi_chieu_tinh_tay(bang):
    # 1 ma thieu + 2 o NA o cot bi bo; 1 dong trung.
    # 3 nam + 3 ma nan nhan + 2 tuoi + 3 ngay + 3 gio = 14 o sai kieu.
    # 6 danh muc x 3 dong - 1 ma road_type chua biet = 17 o doi nhan.
    ...


def test_lam_sach_bang_rong(bang):
    ...


def test_lam_sach_thieu_cot(bang):
    ...


def test_lam_sach_cot_toan_thieu(bang):
    ...


def test_lam_sach_loai_dong_thieu_khoa(bang):
    ...


def test_lam_sach_tuoi_ngoai_mien(bang):
    ...


def test_lam_sach_so_nguyen_khong_cat_phan_le(bang):
    ...


def test_lam_sach_loc_nam_theo_cau_hinh(bang, cau_hinh):
    ...


def test_lam_sach_loc_het_dong(bang, cau_hinh):
    ...


def test_lam_sach_nguong_thieu_bang_nguong_thi_giu(bang, cau_hinh):
    ...


def test_lam_sach_nhan_da_chuan_hoa(bang):
    ...


def test_lam_sach_khong_trung_sau_khi_bo_cot(bang):
    ...


@pytest.mark.parametrize("truong, gia_tri", [
    ("ty_le_thieu_toi_da", 2), ("tuoi_toi_da", -1), ("nam_bat_dau", "2023"),
])
def test_lam_sach_cau_hinh_sai(bang, cau_hinh, truong, gia_tri):
    ...


def test_thong_ke_lam_sach_thieu_metadata(bang):
    ...


@pytest.mark.parametrize("sua_bang_goc", [True, False])
def test_thong_ke_lam_sach_phat_hien_bang_bi_sua(bang, sua_bang_goc):
    ...


def test_thong_ke_lam_sach_tra_ban_sao(bang):
    ...


def test_lam_sach_ma_dang_so_thuc_va_chuoi(bang):
    ...


def test_lam_sach_dau_vao_khong_hop_le(bang):
    ...


def test_thong_ke_lam_sach_bo_dem_sai(bang):
    ...


@pytest.mark.parametrize('gia_tri', [float('inf'), float('nan'), True, '0.5'])
def test_cau_hinh_nguong_khong_hop_le(bang, cau_hinh, gia_tri):
    ...


def test_cot_dan_xuat_khong_ghi_de_khoa(bang, cau_hinh):
    ...


def test_o_thieu_khong_dem_lap_khi_bo_cot(bang):
    ...


def test_cot_phu_co_gia_tri_list_bao_loi_rieng(bang):
    ...


def test_lam_sach_ten_cot_lay_tu_cau_hinh(bang, cau_hinh):
    ...


def test_lam_sach_chinh_tuoi_toi_thieu_trong_cau_hinh(bang, cau_hinh):
    ...


def test_lam_sach_cot_loai_dong_doc_tu_cau_hinh(bang, cau_hinh):
    ...


def test_lam_sach_danh_sach_ma_thieu_doc_tu_cau_hinh(bang, cau_hinh):
    ...


@pytest.mark.parametrize('khoa', ['cot_thoi_gian', 'xu_ly_thieu'])
def test_lam_sach_cau_hinh_thieu_muc_moi(cau_hinh, khoa):
    ...
