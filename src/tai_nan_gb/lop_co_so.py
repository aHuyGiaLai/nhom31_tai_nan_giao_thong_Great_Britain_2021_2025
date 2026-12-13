from __future__ import annotations
import pandas as pd
from pathlib import Path
from typing import TYPE_CHECKING
from abc import ABC, abstractmethod

# Chi dung de kiem tra kieu du lieu, tranh loi circular import
if TYPE_CHECKING:
    from .cau_hinh import CauHinh

class LoiNhom(Exception):
    """Loi ke thua tu lop Exception, la co so cua moi loi"""
    def __init__(self, thong_bao: str) -> None:
        super().__init__(thong_bao)
        self.thong_bao = thong_bao


class CauHinhError(LoiNhom):
    """Dung cho loi file yaml thieu / sai khoa"""


class NapDuLieuError(LoiNhom):
    """Dung cho loi tep khong doc duoc hoac dinh dang loi"""


class ThieuCotError(LoiNhom):
    """Dung cho loi cot khong co trong dataframe"""


class BangRongError(LoiNhom):
    """Dung cho loi bang khong co dong nao"""


class CotRongError(LoiNhom):
    """Dung cho loi cot chi toan gia tri null"""


class GiaTriCotKhongHopLeError(LoiNhom):
    """Dung cho loi cot chua gia tri khong hop le"""


class GhiTepError(LoiNhom):
    """Dung cho loi khong ghi tep vao thu_muc_ra duoc"""



class NguonNap(ABC):
    """Lop ao de hai lop NguonCSV va NguonExcel ke thua"""
    def __init__(self, cau_hinh: CauHinh):
        self._cau_hinh = cau_hinh


    @abstractmethod
    def nap(self, duong_dan: Path) -> pd.DataFrame:
        ...


    @staticmethod
    def chon(duong_dan: Path, cau_hinh: CauHinh) -> NguonNap:
        """Chon lop nap theo duoi tep.

        Tham so:
            duong_dan: duong dan tep can doc.
            cau_hinh: doi tuong cau hinh truyen cho lop nap.
        Tra ve:
            Doi tuong NguonNap phu hop voi duoi tep.
        Ngoai le:
            NapDuLieuError: khi duoi tep khong duoc ho tro.
        """
        from .nap import NapCSV, NapExcel

        bang = {
            ".csv": NapCSV,
            ".xlsx": NapExcel,
        }

        duoi = Path(duong_dan).suffix.lower()
        if duoi not in bang:
            raise NapDuLieuError(f"Dinh dang khong ho tro: {duong_dan}")

        return bang[duoi](cau_hinh)

