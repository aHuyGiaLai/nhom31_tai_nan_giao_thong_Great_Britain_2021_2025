"""Doc va ghep hai nguon CSV hoac Excel theo cau hinh."""

import pandas as pd
from pathlib import Path
from zipfile import BadZipFile
from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, NapDuLieuError, NguonNap


class NapCSV(NguonNap):
    """Doc va ghep hai tep CSV trong thu muc.

    Tham so:
        cau_hinh: khai bao nguon, khoa ghep va kieu cot.
    Tra ve:
        Doi tuong nap CSV.
    Ngoai le:
        Khong co khi khoi tao.
    """

    _loai = "csv"

    def _doc_tep(self, tep: Path) -> pd.DataFrame:
        """Doc mot CSV UTF-8 va giu cac ma dinh danh dang chuoi."""
        try:
            return pd.read_csv(
                tep,
                encoding="utf-8-sig",
                dtype=self._kieu_dinh_danh(),
                low_memory=False,
            )
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(f"Tep {tep}: bang khong co dong du lieu.") from loi
        except (OSError, ValueError) as loi:
            raise NapDuLieuError(f"Khong doc duoc CSV {tep}: {loi}") from loi


class NapExcel(NguonNap):
    """Doc va ghep sheet dau tien cua hai tep .xlsx trong thu muc.

    Tham so:
        cau_hinh: khai bao nguon, khoa ghep va kieu cot.
    Tra ve:
        Doi tuong nap Excel.
    Ngoai le:
        Khong co khi khoi tao.
    """

    _loai = "xlsx"

    def _doc_tep(self, tep: Path) -> pd.DataFrame:
        """Doc sheet dau tien cua tep .xlsx va giu cac ma dinh danh dang chuoi."""
        try:
            return pd.read_excel(
                tep,
                engine="openpyxl",
                dtype=self._kieu_dinh_danh(),
            )
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(f"Tep {tep}: bang khong co dong du lieu.") from loi
        except (OSError, ValueError, ImportError, BadZipFile) as loi:
            raise NapDuLieuError(f"Khong doc duoc Excel {tep}: {loi}") from loi


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Doc va ghep hai nguon trong thu muc voi cau hinh mac dinh.

    Tham so:
        duong_dan: thu muc chua hai tep CSV hoac hai tep .xlsx theo cau hinh.
    Tra ve:
        Bang du lieu ghep tu hai nguon.
    Ngoai le:
        NapDuLieuError: dau vao khong phai thu muc, loi doc tep hoac ghep khoa.
        BangRongError: bang khong co dong du lieu.
        ThieuCotError: bang thieu cot bat buoc.
        CauHinhError: khai bao nguon hoac luoc do khong hop le.
    """
    thu_muc = Path(duong_dan)
    return NguonNap.chon(thu_muc, CauHinh.mac_dinh()).nap(thu_muc)
