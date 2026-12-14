from __future__ import annotations

import logging
import pandas as pd
from pathlib import Path
from typing import TYPE_CHECKING
from abc import ABC, abstractmethod

# Chi dung de kiem tra kieu du lieu, tranh loi circular import
if TYPE_CHECKING:
    from .cau_hinh import CauHinh

logger = logging.getLogger(__name__)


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
    """Doc va ghep hai nguon, voi cach doc tep do lop con cai dat.

    Tham so:
        cau_hinh: khai bao nguon va quy tac ghep.
    Tra ve:
        Bo nap tuong ung voi dinh dang cua lop con.
    Ngoai le:
        Khong co khi khoi tao.
    """

    _loai: str

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Luu cau hinh dung chung cho qua trinh nap.

        Tham so:
            cau_hinh: khai bao nguon, cot bat buoc va quy tac ghep.
        Tra ve:
            Khong co.
        Ngoai le:
            Khong co.
        """
        self._cau_hinh = cau_hinh

    def nap(self, duong_dan: Path) -> pd.DataFrame:
        """Doc va ghep hai tep cung dinh dang theo khoa.

        Tham so:
            duong_dan: thu muc chua hai nguon khai bao.
        Tra ve:
            Bang ghep giu toan bo dong nguon chinh.
        Ngoai le:
            NapDuLieuError: dau vao khong phai thu muc, loi doc tep hoac ghep khoa.
            BangRongError: nguon khong co dong du lieu.
            ThieuCotError: bang thieu cot bat buoc.
            CauHinhError: khai bao nguon ghep khong hop le.
        """
        thu_muc = Path(duong_dan)
        if not thu_muc.is_dir():
            raise NapDuLieuError(f"Dau vao phai la thu muc chua hai tep {self._loai}: {thu_muc}")

        logger.info("Bat dau nap %s: %s", self._loai.upper(), thu_muc)
        _, chinh, phu = self._cau_hinh.nguon_ghep(self._loai)
        cac_bang = []
        for nguon in (chinh, phu):
            tep = thu_muc / nguon["tep"]
            df = self._doc_tep(tep)
            self._kiem_tra_bang(df, tep, nguon["ten"])
            logger.info("Doc %s: vao=%s, ra=%s, loai=0", tep, len(df), len(df))
            cac_bang.append(df)
        return self._ghep(*cac_bang)

    @abstractmethod
    def _doc_tep(self, tep: Path) -> pd.DataFrame:
        """Doc mot tep theo dinh dang cua bo nap.

        Tham so:
            tep: duong dan den tep nguon.
        Tra ve:
            Bang vua doc de kiem tra va ghep.
        Ngoai le:
            NapDuLieuError: tep khong doc duoc.
            BangRongError: tep khong co du lieu de doc.
        """
        ...

    def _kieu_dinh_danh(self) -> dict[str, str]:
        """Doc ma dinh danh va khoa ghep dang chuoi de giu so 0 dau."""
        cot = {
            ten for ten, kieu in self._cau_hinh["kieu_cot"].items()
            if kieu in ("str", "string")
        }
        cot.update(self._cau_hinh["ghep.khoa"])
        return dict.fromkeys(cot, "string")

    def _kiem_tra_bang(self, df: pd.DataFrame, tep: Path, ten_nguon: str) -> None:
        """Bao loi neu bang rong hoac thieu cot cua nguon."""
        if df.empty:
            raise BangRongError(f"Tep {tep}: bang khong co dong du lieu.")
        cot_can = self._cau_hinh.cot_can_doc(tep, ten_nguon)
        cot_thieu = sorted(cot_can.difference(df.columns))
        if cot_thieu:
            raise ThieuCotError(f"Tep {tep}: thieu cot {', '.join(cot_thieu)}.")

    def _ghep(self, chinh: pd.DataFrame, phu: pd.DataFrame) -> pd.DataFrame:
        """Ghep trai theo khoa cau hinh va ghi nhan khoa khong khop.

        Tham so:
            chinh: bang nguon chinh da du cot.
            phu: bang nguon phu da du cot.
        Tra ve:
            Bang ghep giu moi dong nguon chinh. Dong phu thieu khoa bo qua khi ghep.
        Ngoai le:
            NapDuLieuError: khoa nguon phu bi trung hoac phep ghep khong hop le.
        """
        ghep = self._cau_hinh["ghep"]
        khoa = ghep["khoa"]
        so_dong_phu = len(phu)
        # Pandas co the ghep hai khoa NA voi nhau.
        co_khoa = phu[khoa].replace(r"^\s*$", pd.NA, regex=True).notna().all(axis=1)
        phu = phu.loc[co_khoa]
        cot_trung = chinh.columns.intersection(phu.columns).difference(khoa)

        if ghep["bo_cot_trung_o"] == ghep["nguon_chinh"]:
            chinh = chinh.drop(columns=cot_trung)
        else:
            phu = phu.drop(columns=cot_trung)

        try:
            ket_qua = chinh.merge(phu, on=khoa, how="left", validate="many_to_one")
        except (ValueError, TypeError) as loi:
            raise NapDuLieuError(f"Khong ghep duoc theo khoa {khoa}: {loi}") from loi

        khoa_chinh = pd.MultiIndex.from_frame(chinh[khoa])
        khoa_phu = pd.MultiIndex.from_frame(phu[khoa])
        logger.info(
            "Ghep: chinh_vao=%s, phu_vao=%s, ra=%s, loai_chinh=0, phu_thieu_khoa=%s",
            len(chinh), so_dong_phu, len(ket_qua), so_dong_phu - len(phu),
        )
        logger.info(
            "Khoa khong khop: %s dong nguon chinh, %s khoa nguon phu",
            (~khoa_chinh.isin(khoa_phu)).sum(),
            (~khoa_phu.isin(khoa_chinh)).sum(),
        )
        return ket_qua


    @staticmethod
    def chon(duong_dan: Path, cau_hinh: CauHinh) -> NguonNap:
        """Chon lop nap theo loai nguon khai bao.

        Tham so:
            duong_dan: thu muc chua hai nguon.
            cau_hinh: doi tuong cau hinh truyen cho lop nap.
        Tra ve:
            Doi tuong NguonNap phu hop voi loai nguon.
        Ngoai le:
            CauHinhError: khi loai nguon thieu hoac khong duoc ho tro.
        """
        from .nap import NapCSV, NapExcel

        bo_nap = {"csv": NapCSV, "xlsx": NapExcel}
        try:
            loai = cau_hinh["nguon_du_lieu"][0]["loai"].lower()
            return bo_nap[loai](cau_hinh)
        except (KeyError, IndexError, TypeError, AttributeError) as loi:
            raise CauHinhError(f"Loai nguon khong hop le cho thu muc {duong_dan}.") from loi

