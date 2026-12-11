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
    kieu = {cot: "string" for cot, ten in cau_hinh["kieu_cot"].items()
            if ten in ["str", "string"]}
    for cot in cau_hinh["ghep.khoa"]:
        kieu[cot] = "string"
    return kieu


def _kiem_tra_bang(df: pd.DataFrame, tep: Path, cau_hinh: CauHinh) -> None:
    """Kiem tra bang doc tu tep; khong loai gia tri thieu o giai doan nap."""
    if df.empty:
        raise BangRongError(f"Tep {tep}: bang khong co dong du lieu.")
    if not df.columns.is_unique:
        raise NapDuLieuError(f"Tep {tep}: ten cot bi trung.")
    cot = []
    nguon_khop = [nguon for nguon in cau_hinh["nguon_du_lieu"]
                 if Path(nguon["tep"]).name.lower() == tep.name.lower()]
    if len(nguon_khop) > 1:
        raise CauHinhError(f"Nhieu nguon cung ten tep {tep.name}.")
    if nguon_khop:
        cot.extend(cau_hinh["cot_bat_buoc"][nguon_khop[0]["ten"]])
    else:
        for danh_sach in cau_hinh["cot_bat_buoc"].values():
            cot.extend(danh_sach)
    cot.extend(cau_hinh["ghep.khoa"])
    thieu = sorted(set(cot) - set(df.columns))
    if thieu:
        raise ThieuCotError(f"Tep {tep}: thieu cot {', '.join(thieu)}.")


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
        duong_dan = Path(duong_dan)
        logger = logging.getLogger(__name__)
        logger.info("Bat dau nap CSV: %s", duong_dan)
        if not duong_dan.is_dir():
            df = self._doc_tep(duong_dan)
        else:
            nguon_phu, nguon_chinh = self._nguon_ghep()
            vu = self._doc_tep(duong_dan / nguon_phu["tep"])
            nan_nhan = self._doc_tep(duong_dan / nguon_chinh["tep"])
            df = self._ghep(vu, nan_nhan)
        logger.info("Xong nap CSV: %s, so dong ra=%s", duong_dan, len(df))
        return df

    def _doc_tep(self, duong_dan: Path) -> pd.DataFrame:
        """Doc CSV UTF-8, bao loi kem duong dan va kiem tra luoc do."""
        if duong_dan.suffix.lower() != ".csv":
            raise NapDuLieuError(f"Tep {duong_dan}: NapCSV chi doc .csv.")
        try:
            df = pd.read_csv(duong_dan, encoding="utf-8-sig",
                             dtype=_kieu_dinh_danh(self._cau_hinh), low_memory=False)
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(f"Tep {duong_dan}: tep rong.") from loi
        except (OSError, UnicodeError, pd.errors.ParserError, ValueError) as loi:
            raise NapDuLieuError(f"Khong doc duoc CSV {duong_dan}: {loi}") from loi
        _kiem_tra_bang(df, duong_dan, self._cau_hinh)
        logging.getLogger(__name__).info("Doc %s: %s dong, %s cot, loai=0",
                                        duong_dan, len(df), len(df.columns))
        return df

    def _nguon_ghep(self) -> tuple[dict, dict]:
        """Tra nguon phu (vu tai nan), nguon chinh (nan nhan) tu YAML."""
        nguon = self._cau_hinh["nguon_du_lieu"]
        ghep = self._cau_hinh["ghep"]
        try:
            # Phai co dung 2 nguon .csv
            if len(nguon) != 2 or any(n["loai"].lower() != "csv" for n in nguon):
                raise CauHinhError("Nap thu muc can dung hai nguon CSV trong cau hinh.")
            # nguon_chinh phai o trong nguon_du_lieu
            ten = [n["ten"] for n in nguon]
            if len(set(ten)) != 2 or ghep["nguon_chinh"] not in ten:
                raise CauHinhError("Ten nguon phai khac nhau va co nguon_chinh.")
            # bo_cot_trung_o phai o trong nguon_du_lieu
            if ghep["bo_cot_trung_o"] not in ten:
                raise CauHinhError("bo_cot_trung_o phai la ten mot nguon.")
            # khoa la danh sach khong rong, gom cac chuoi khong rong
            if (not isinstance(ghep["khoa"], list) or not ghep["khoa"]
                    or any(not isinstance(c, str) or not c for c in ghep["khoa"])):
                raise CauHinhError("ghep.khoa phai la danh sach ten cot khong rong.")
            # khoa khong duoc trung
            if len(set(ghep["khoa"])) != len(ghep["khoa"]):
                raise CauHinhError("ghep.khoa khong duoc lap ten cot.")
            # Duong dan file tuong doi, khong chua "..", co duoi .csv
            for n in nguon:
                tep = Path(n["tep"])
                if tep.is_absolute() or ".." in tep.parts or tep.suffix.lower() != ".csv":
                    raise CauHinhError("Tep nguon phai la CSV nam trong thu muc dau vao.")
            # Hai nguon khong cung 1 duong dan
            if nguon[0]["tep"] == nguon[1]["tep"]:
                raise CauHinhError("Hai nguon khong duoc dung cung mot tep.")
            # next() lay phan tu dau tien thoa dieu kien
            chinh = next(n for n in nguon if n["ten"] == ghep["nguon_chinh"])
            phu = next(n for n in nguon if n["ten"] != ghep["nguon_chinh"])
        except (KeyError, TypeError, AttributeError) as loi:
            raise CauHinhError(f"Cau hinh nguon/ghep khong hop le: {loi}") from loi
        return phu, chinh

    def _ghep(self, vu: pd.DataFrame, nan_nhan: pd.DataFrame) -> pd.DataFrame:
        """Left merge many-to-one; khong de khoa rong khop voi khoa rong."""
        nguon_phu, nguon_chinh = self._nguon_ghep()
        khoa = self._cau_hinh["ghep.khoa"]
        for ten, bang in [(nguon_phu["ten"], vu), (nguon_chinh["ten"], nan_nhan)]:
            if bang.empty:
                raise BangRongError(f"Nguon {ten}: bang rong khi ghep.")
            if not bang.columns.is_unique:
                raise NapDuLieuError(f"Nguon {ten}: ten cot trung.")
            thieu = sorted(set(khoa) - set(bang.columns))
            if thieu:
                raise ThieuCotError(f"Nguon {ten}: thieu khoa {', '.join(thieu)}.")
        # Ban sao rieng: khong thay doi hai bang duoc truyen vao.
        trai, phai = nan_nhan.copy(deep=True), vu.copy(deep=True)
        for cot in khoa:
            trai[cot] = trai[cot].astype("string").str.strip().replace("", pd.NA)
            phai[cot] = phai[cot].astype("string").str.strip().replace("", pd.NA)
        logger = logging.getLogger(__name__)
        rong = phai[khoa].isna().any(axis=1)
        logger.info("Nguon %s: loai %s dong thieu khoa ghep", nguon_phu["ten"], rong.sum())
        phai = phai.loc[~rong].copy()
        trung = phai.duplicated()
        logger.info("Nguon %s: loai %s dong trung hoan toan", nguon_phu["ten"], trung.sum())
        phai = phai.loc[~trung].copy()
        if phai.duplicated(subset=khoa).any():
            raise NapDuLieuError(
                f"Nguon {nguon_phu['ten']}: trung khoa {khoa} nhung noi dung khac nhau.")
        cot_trung = [c for c in trai.columns if c in phai.columns and c not in khoa]
        if self._cau_hinh["ghep.bo_cot_trung_o"] == nguon_phu["ten"]:
            phai = phai.drop(columns=cot_trung)
        else:
            trai = trai.drop(columns=cot_trung)
        # Ten tam khong duoc de len cot du lieu cua nguoi dung.
        danh_dau = "_trang_thai_ghep"
        while danh_dau in trai.columns or danh_dau in phai.columns:
            danh_dau += "_"
        try:
            ket_qua = trai.merge(phai, how="left", on=khoa, validate="many_to_one",
                                 sort=False, indicator=danh_dau)
            khong_khop = int(ket_qua[danh_dau].eq("left_only").sum())
            khoa_trai = trai[khoa].dropna().drop_duplicates()
            doi_chieu = phai[khoa].merge(khoa_trai, how="left", on=khoa,
                                         indicator=danh_dau, validate="one_to_one")
            vu_khong_khop = int(doi_chieu[danh_dau].eq("left_only").sum())
        except (pd.errors.MergeError, ValueError, TypeError) as loi:
            raise NapDuLieuError(f"Khong ghep duoc theo khoa {khoa}: {loi}") from loi
        ket_qua = ket_qua.drop(columns=danh_dau)
        logger.info("Ghep: chinh=%s, phu=%s, ra=%s, loai_dong_chinh=0",
                    len(nan_nhan), len(vu), len(ket_qua))
        logger.warning("Khoa khong khop: %s dong nguon chinh, %s khoa nguon phu",
                       khong_khop, vu_khong_khop)
        ket_qua.attrs["thong_ke_ghep"] = {
            "dong_chinh_khong_khop": khong_khop,
            "khoa_phu_khong_khop": vu_khong_khop,
            "dong_phu_thieu_khoa": int(rong.sum()),
            "dong_phu_trung": int(trung.sum()),
        }
        return ket_qua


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
        duong_dan = Path(duong_dan)
        if duong_dan.suffix.lower() != ".xlsx":
            raise NapDuLieuError(f"Tep {duong_dan}: NapExcel chi doc .xlsx.")
        logger = logging.getLogger(__name__)
        logger.info("Bat dau nap Excel: %s", duong_dan)
        try:
            df = pd.read_excel(duong_dan, sheet_name=0, engine="openpyxl",
                               dtype=_kieu_dinh_danh(self._cau_hinh))
        except (OSError, ValueError, ImportError, BadZipFile) as loi:
            raise NapDuLieuError(f"Khong doc duoc Excel {duong_dan}: {loi}") from loi
        _kiem_tra_bang(df, duong_dan, self._cau_hinh)
        logger.info("Xong nap Excel: %s, ra=%s dong, loai=0", duong_dan, len(df))
        return df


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
    from .cau_hinh import CauHinh

    cau_hinh = CauHinh.mac_dinh()
    duong_dan = Path(duong_dan)
    bo_nap = NapCSV(cau_hinh) if duong_dan.is_dir() else NguonNap.chon(duong_dan, cau_hinh)
    return bo_nap.nap(duong_dan) # Da hinh
