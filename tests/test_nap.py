"""Kiem thu nạp offline; file mau nho duoi 100 KB trong du_lieu_mau."""

import logging
from pathlib import Path
import shutil
import sys

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tai_nan_gb.cau_hinh import CauHinh
from tai_nan_gb.lam_sach import lam_sach, thong_ke_lam_sach
from tai_nan_gb.lop_co_so import (
    BangRongError, CauHinhError, NapDuLieuError, NguonNap, ThieuCotError,
)
from tai_nan_gb.nap import NapCSV, NapExcel, nap_du_lieu


@pytest.fixture
def cau_hinh():
    ...


@pytest.fixture
def thu_muc(tmp_path):
    ...


@pytest.fixture
def hai_bang(thu_muc, cau_hinh):
    ...


def test_nap_du_lieu_csv_thuong(thu_muc):
    ...


def test_nap_du_lieu_thu_muc_ghep_va_khoa_khong_khop(thu_muc, caplog):
    ...


def test_nap_du_lieu_khong_sua_nguon_khong_ghi_tep(thu_muc):
    ...


def test_nap_du_lieu_excel_thuong():
    ...


@pytest.mark.parametrize("noi_dung", ["", "collision_index,date\n"])
def test_nap_du_lieu_csv_rong(tmp_path, noi_dung):
    ...


def test_nap_du_lieu_thieu_cot(thu_muc):
    ...


def test_nap_du_lieu_giu_cot_toan_thieu_cho_buoc_lam_sach(thu_muc):
    ...


def test_nap_du_lieu_thieu_tep(thu_muc):
    ...


def test_nap_du_lieu_dinh_dang_khong_ho_tro(tmp_path):
    ...


def test_nap_du_lieu_csv_hong(tmp_path):
    ...


def test_nap_du_lieu_csv_sai_ma_hoa(tmp_path):
    ...


def test_nap_du_lieu_excel_hong(tmp_path):
    ...


def test_nap_du_lieu_excel_rong(tmp_path):
    ...


def test_nap_du_lieu_excel_thieu_cot(tmp_path):
    ...


def test_nap_du_lieu_khoa_phu_trung_hoan_toan(thu_muc):
    ...


def test_nap_du_lieu_khoa_phu_xung_dot(thu_muc):
    ...


def test_nap_du_lieu_khoa_rong_khong_tu_khop(hai_bang, cau_hinh):
    ...


def test_nap_du_lieu_ghep_khong_sua_hai_bang(hai_bang, cau_hinh):
    ...


def test_nap_du_lieu_ghep_khoa_co_khoang_trang(hai_bang, cau_hinh):
    ...


def test_nap_du_lieu_ghep_theo_khoa_kep(hai_bang, cau_hinh):
    ...


def test_nap_du_lieu_bo_cot_trung_o_nguon_chinh(hai_bang, cau_hinh):
    ...


def test_nap_du_lieu_ghep_cau_hinh_sai(thu_muc, cau_hinh):
    ...


def test_nap_du_lieu_factory_dung_lop(cau_hinh):
    ...


def test_nap_du_lieu_noi_voi_lam_sach(thu_muc):
    ...
