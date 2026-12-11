"""Nap CSV/Excel va ghep hai nguon CSV theo cau_hinh.yaml, khong ghi tep.

Truyen mot tep: doc mot bang. Ten tep trung nguon trong YAML thi kiem tra
luoc do cua nguon do; ten khac thi coi la bang da ghep va kiem tra hop cac cot.
Truyen thu muc: doc va ghep hai nguon CSV da khai bao. Giu tat ca dong cua
nguon_chinh, ke ca khoa khong khop; khong cho phep ghep nhieu-nhieu.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING
from zipfile import BadZipFile

import pandas as pd

from .lop_co_so import BangRongError, CauHinhError, NapDuLieuError, NguonNap, ThieuCotError

if TYPE_CHECKING:
    from .cau_hinh import CauHinh


def _kieu_dinh_danh(cau_hinh: CauHinh) -> dict[str, str]:
    """Giu so 0 dau ma; de buoc lam sach xu ly cac cot so sai kieu."""
    ...


def _kiem_tra_bang(df: pd.DataFrame, tep: Path, cau_hinh: CauHinh) -> None:
    """Kiem tra bang doc tu tep; khong loai gia tri thieu o giai doan nap."""
    ...


class NapCSV(NguonNap):
    """Doc mot CSV hoac ghep hai nguon CSV trong mot thu muc.

    Tham so:
        cau_hinh: doi tuong CauHinh, duoc luu boi lop cha NguonNap.
    Tra ve:
        Doi tuong nap CSV.
    Ngoai le:
        Cac loi duoc kiem tra khi goi nap.
    """

    def nap(self, duong_dan: Path) -> pd.DataFrame:
        """Doc tep CSV, hoac doc va ghep hai tep neu truyen thu muc.

        Tham so:
            duong_dan: tep CSV hoac thu muc chua tep trong nguon_du_lieu.
        Tra ve:
            DataFrame moi; khong ghi tep va khong sua nguon.
        Ngoai le:
            NapDuLieuError: tep khong doc duoc hoac khoa ghep xung dot.
            BangRongError: tep rong.
            ThieuCotError: tep thieu cot bat buoc.
            CauHinhError: cau hinh ghep khong hop le.
        """
        ...

    def _doc_tep(self, duong_dan: Path) -> pd.DataFrame:
        """Doc CSV UTF-8, bao loi kem duong dan va kiem tra luoc do."""
        ...

    def _nguon_ghep(self) -> tuple[dict, dict]:
        """Tra nguon phu (vu tai nan), nguon chinh (nan nhan) tu YAML."""
        ...

    def _ghep(self, vu: pd.DataFrame, nan_nhan: pd.DataFrame) -> pd.DataFrame:
        """Left merge many-to-one; khong de khoa rong khop voi khoa rong."""
        ...


class NapExcel(NguonNap):
    """Doc sheet dau tien cua mot tep Excel .xlsx.

    Tham so:
        cau_hinh: CauHinh duoc luu boi NguonNap.
    Tra ve:
        Doi tuong nap Excel.
    Ngoai le:
        Cac loi duoc kiem tra khi goi nap.
    """

    def nap(self, duong_dan: Path) -> pd.DataFrame:
        """Doc bang Excel va kiem tra cot, khong ghi lai tep.

        Tham so:
            duong_dan: tep .xlsx; sheet dau tien chua bang du lieu.
        Tra ve:
            DataFrame moi, giu ma dinh danh dang chuoi.
        Ngoai le:
            NapDuLieuError: tep hong, khong doc duoc hoac thieu openpyxl.
            BangRongError: sheet khong co dong du lieu.
            ThieuCotError: bang thieu cot bat buoc.
        """
        ...


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Chon bo nap theo duong dan, su dung CauHinh mac dinh.

    Tham so:
        duong_dan: tep CSV/Excel hoac thu muc chua hai nguon CSV trong YAML.
    Tra ve:
        Bang doc tu tep hoac bang ghep, khong ghi tep nao.
    Ngoai le:
        NapDuLieuError: dinh dang/tep/khoa ghep khong hop le.
        BangRongError: bang nguon rong.
        ThieuCotError: bang thieu cot bat buoc.
        CauHinhError: cau hinh nguon hoac ghep sai.
    """
    ...
