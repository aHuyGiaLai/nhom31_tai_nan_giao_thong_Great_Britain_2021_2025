from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    CauHinhError,
    CotRongError,
    GhiTepError,
    ThieuCotError,
)

logger = logging.getLogger(__name__)


class VeBieuDo:
    """Ve va luu cac bieu do thong ke tai nan giao thong theo cau hinh."""

    DPI_TOI_THIEU: int = 150
    LOAI_HO_TRO: tuple[str, ...] = ("nhiet", "cot")
    CHI_SO_HO_TRO: tuple[str, ...] = ("so_vu", "ty_le_fatal_serious")
    MAU_COT: str = "#2b6cb0"
    MAU_COT_NGHIEM_TRONG: str = "#c53030"
    MAU_TRUNG_BINH: str = "#2d3748"

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khoi tao bo ve bieu do tu doi tuong cau hinh du an.

        Tham so:
            cau_hinh: doi tuong CauHinh chua tham so va danh sach bieu do.

        Ngoai le:
            CauHinhError: khi cau hinh bieu do thieu khoa hoac gia tri khong hop le.
        """
        self._cau_hinh = cau_hinh
        self._da_ve: list[Path] = []
        self._kiem_tra_cau_hinh()

    @property
    def dpi(self) -> int:
        """Do phan giai DPI dung khi xuat tep anh PNG."""
        return self._cau_hinh["bieu_do.dpi"]

    @property
    def danh_sach_bieu_do(self) -> list[dict[str, Any]]:
        """Danh sach khai bao cac bieu do lay tu cau hinh."""
        return self._cau_hinh["bieu_do.danh_sach"]

    @property
    def da_ve(self) -> list[Path]:
        """Ban sao danh sach duong dan cac bieu do da ve thanh cong."""
        return list(self._da_ve)

    def __len__(self) -> int:
        """Tra ve so luong bieu do da ve trong lan chay gan nhat."""
        return len(self._da_ve)

    def __getitem__(self, chi_so: int) -> Path:
        """Truy cap duong dan bieu do da ve theo chi so.

        Tham so:
            chi_so: vi tri cua bieu do trong danh sach ket qua.

        Tra ve:
            Doi tuong Path tro toi tep hinh tuong ung.
        """
        return self._da_ve[chi_so]

    def __repr__(self) -> str:
        """Chuoi mo ta tom tat trang thai doi tuong VeBieuDo."""
        return f"VeBieuDo(dpi={self.dpi}, so_bieu_do={len(self._da_ve)})"


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve va luu cac bieu do ket qua vao thu muc dau ra theo cau hinh mac dinh.

    Tham so:
        df: bang du lieu tai nan da duoc lam sach.
        thu_muc_ra: duong dan thu muc luu cac tep bieu do .png.

    Tra ve:
        Danh sach cac doi tuong Path tro toi cac tep anh da tao.

    Ngoai le:
        CauHinhError: khi cau hinh trong cau_hinh.yaml khong hop le.
        BangRongError: khi df khong co dong du lieu nao.
        ThieuCotError: khi df thieu cot bat buoc de ve bieu do.
        CotRongError: khi cot can ve chi chua toan gia tri null.
        GhiTepError: khi khong tao duoc thu muc hoac khong ghi duoc tep hinh.
    """
    cau_hinh = CauHinh.mac_dinh()
    bo_ve = VeBieuDo(cau_hinh)
    return bo_ve.ve_tat_ca(df, thu_muc_ra)