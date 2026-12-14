"""Lam sach bang da ghep, khong sua dau vao va khong ghi tep.

Ten cot, kieu du lieu, nguong va bang ma deu lay tu cau_hinh.yaml.
Loai dong trung, dong thieu khoa va dong ngoai khoang nam neu co cau hinh.
Thong ke cua lan lam sach duoc luu trong DataFrame.attrs.
"""

import math
import logging
import pandas as pd
from pathlib import Path
from typing import TYPE_CHECKING
from .lop_co_so import (
    LoiNhom,
    CauHinhError,
    CotRongError,
    BangRongError,
    NguonNap,
    ThieuCotError,
)

if TYPE_CHECKING:
    from .cau_hinh import CauHinh


logger = logging.getLogger(__name__)


class BoLamSachTaiNan:
    """Lam sach bang tai nan da ghep va dem cac thao tac xu ly.

    Tham so:
        cau_hinh: quy tac ve cot bat buoc, gia tri thieu, kieu cot va danh muc.
    Tra ve:
        Doi tuong lam sach co the dung cho nhieu bang.
    Ngoai le:
        Khong co khi khoi tao.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Luu cau hinh cua bo lam sach.

        Tham so:
            cau_hinh: quy tac lam sach.
        Tra ve:
            Khong co.
        Ngoai le:
            Khong co.
        """
        self._cau_hinh = cau_hinh

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai dong trung, chuan hoa gia tri va tao cot gio theo cau hinh.

        Tham so:
            df: bang da ghep, moi dong ung voi mot nan nhan.
        Tra ve:
            Bang moi giu index goc cua cac dong con lai va bon bo dem trong attrs.
        Ngoai le:
            BangRongError: bang dau vao hoac ket qua rong.
            ThieuCotError: thieu cot bat buoc.
            CotRongError: cot bat buoc toan gia tri thieu.
            CauHinhError: quy tac lam sach khong hop le.
            LoiNhom: dau vao hoac gia tri trong o khong hop le.
        """
        cot_loai_dong, cot_bao_ve = self._kiem_tra_cau_hinh()
        self._kiem_tra_bang(df, cot_bao_ve)
        logger.info("Bat dau lam sach: vao=%s", len(df))

        # Index tam theo vi tri giup dem dung tung o khi index goc bi trung.
        try:
            sach = df.reset_index(drop=True).drop_duplicates().copy()
        except TypeError as loi:
            raise LoiNhom("Bang phai chua gia tri don, khong chua list/dict trong o.") from loi
        so_trung = len(df) - len(sach)
        logger.info("Loai ban ghi trung: %s dong", so_trung)

        o_thieu = self._chuan_hoa_ma_thieu(sach)
        kieu_sai = self._chuyen_kieu(sach) + self._chuyen_ngay_gio(sach)
        sach = self._xu_ly_tuoi_va_nam(sach)
        sach = self._loc_gia_tri_thieu(sach, cot_loai_dong, cot_bao_ve, o_thieu)
        doi_nhan = self._chuan_hoa_danh_muc(sach)
        self._tao_cot_dan_xuat(sach)

        self._kiem_tra_cot_rong(sach, cot_bao_ve)
        sach.index = df.index.take(sach.index.to_numpy())
        sach.attrs["thong_ke_lam_sach"] = {
            "so_luong": {
                "gia_tri_thieu": len(o_thieu),
                "ban_ghi_trung": so_trung,
                "kieu_sai": kieu_sai,
                "danh_muc_chuan_hoa": doi_nhan,
            },
        }
        logger.info(
            "Xong lam sach: vao=%s, ra=%s, loai=%s", len(df), len(sach), len(df) - len(sach),
        )
        return sach

    def _kiem_tra_cau_hinh(self) -> tuple[list[str], list[str]]:
        """Kiem tra quy tac va tra lan luot cot quyet dinh giu dong, cot can bao ve."""
        cfg = self._cau_hinh
        try:
            self._kiem_tra_nguong(cfg["nguong_lam_sach"])
            cot_loai = list(dict.fromkeys(cfg["ghep.khoa"] + cfg["xu_ly_thieu.cot_loai_dong"]))
            dan_xuat = cfg["cot_dan_xuat"]
            cot_giu = self._cot_bao_ve(cot_loai, dan_xuat)
            ten_moi = set()
            for muc in dan_xuat:
                ten = muc["ten"]
                if muc["cach"] != "gio_cua_ngay":
                    raise CauHinhError(f"Khong ho tro cot dan xuat: {muc}.")
                if ten in ten_moi or ten in cot_giu:
                    raise CauHinhError(f"Cot dan xuat bi trung hoac ghi de cot can giu: {ten}.")
                ten_moi.add(ten)

            ma = cfg["chuan_hoa_danh_muc"]
            if not isinstance(ma["ma_thieu"], list):
                raise CauHinhError("ma_thieu phai la danh sach.")
            for cot, bang_ma in ma["bang_ma"].items():
                if not isinstance(bang_ma, dict):
                    raise CauHinhError(f"Bang ma cot {cot} phai la tu dien.")
        except (KeyError, TypeError, AttributeError) as loi:
            raise CauHinhError(f"Cau hinh lam sach thieu hoac sai: {loi}") from loi

        return cot_loai, cot_giu

    @staticmethod
    def _kiem_tra_nguong(nguong: dict) -> None:
        """Bao loi neu nguong thieu, khoang tuoi hoac khoang nam khong hop le."""
        for ten in ("ty_le_thieu_toi_da", "tuoi_toi_thieu", "tuoi_toi_da"):
            gia_tri = nguong[ten]
            if type(gia_tri) not in (int, float) or not math.isfinite(gia_tri):
                raise CauHinhError(f"{ten} phai la so huu han.")
        if not 0 <= nguong["ty_le_thieu_toi_da"] <= 1:
            raise CauHinhError("ty_le_thieu_toi_da phai nam trong [0, 1].")
        if not 0 <= nguong["tuoi_toi_thieu"] <= nguong["tuoi_toi_da"]:
            raise CauHinhError("Khoang tuoi lam sach khong hop le.")

        dau, cuoi = nguong["nam_bat_dau"], nguong["nam_ket_thuc"]
        if any(nam is not None and type(nam) is not int for nam in (dau, cuoi)):
            raise CauHinhError("Moc nam phai la so nguyen hoac null.")
        if dau is not None and cuoi is not None and dau > cuoi:
            raise CauHinhError("nam_bat_dau phai <= nam_ket_thuc.")

    def _cot_bao_ve(self, cot_loai: list[str], dan_xuat: list[dict]) -> list[str]:
        """Lay cac cot dau vao bat buoc va cac cot dung cho phan tich."""
        cfg = self._cau_hinh
        cot = [ten for danh_sach in cfg["cot_bat_buoc"].values() for ten in danh_sach]
        cot.extend(cot_loai)
        cot.extend(cfg["cot_thoi_gian"].values())
        cot.extend((cfg["nguong_lam_sach.cot_tuoi"], cfg["nguong_lam_sach.cot_nam"]))
        cot.extend(muc["tu"] for muc in dan_xuat)
        ten_moi = {muc["ten"] for muc in dan_xuat}
        cot.extend(ten for hoi in cfg["cau_hoi"] for ten in hoi["theo"] if ten not in ten_moi)
        return list(dict.fromkeys(cot))

    @staticmethod
    def _kiem_tra_bang(df: pd.DataFrame, cot_bao_ve: list[str]) -> None:
        """Bao loi neu bang dau vao rong, trung ten cot hoac thieu cot."""
        if not isinstance(df, pd.DataFrame):
            raise LoiNhom("Du lieu lam sach phai la DataFrame.")
        if df.empty:
            raise BangRongError("Bang dau vao khong co du lieu.")
        if not df.columns.is_unique:
            raise LoiNhom("Bang dau vao co ten cot trung nhau.")
        thieu = [cot for cot in cot_bao_ve if cot not in df.columns]
        if thieu:
            raise ThieuCotError(f"Bang lam sach thieu cot: {', '.join(thieu)}")

    @staticmethod
    def _kiem_tra_cot_rong(df: pd.DataFrame, cot_bao_ve: list[str]) -> None:
        """Bao loi neu cot bat buoc toan gia tri thieu."""
        for cot in cot_bao_ve:
            if df[cot].isna().all():
                raise CotRongError(f"Cot {cot} toan gia tri thieu sau chuan hoa.")

    def _chuan_hoa_ma_thieu(self, df: pd.DataFrame) -> set[tuple[int, object]]:
        """Chuyen chuoi rong va cac ma thieu theo tung cot thanh NA.

        Tham so:
            df: ban sao dang xu ly voi index tam theo vi tri dong.
        Tra ve:
            Tap cap (vi tri dong, ten cot) cua cac o vua chuyen thanh NA.
        Ngoai le:
            Khong co ngoai le rieng cua buoc nay.
        """
        quy_tac = self._cau_hinh["chuan_hoa_danh_muc"]
        ma_thieu = quy_tac["ma_thieu"]
        ma_chuoi = [str(ma) for ma in ma_thieu]
        o_thieu = set()
        for cot, gia_tri in df.items():
            chuoi = gia_tri.astype("string").str.strip()
            thieu = chuoi.eq("").fillna(False)
            if cot in quy_tac["cot_ma_thieu"]:
                thieu |= gia_tri.isin(ma_thieu) | chuoi.isin(ma_chuoi)
                thieu |= pd.to_numeric(chuoi, errors="coerce").isin(ma_thieu)
            if thieu.any():
                o_thieu.update((i, cot) for i in df.index[thieu])
                df[cot] = gia_tri.mask(thieu)
        return o_thieu

    def _chuyen_kieu(self, df: pd.DataFrame) -> int:
        """Doi cot chuoi va cot so, dem o co du lieu da doi gia tri hoac thanh NA."""
        so_doi = 0
        for cot, kieu in self._cau_hinh["kieu_cot"].items():
            if kieu not in ("str", "string", "int", "Int64", "float", "Float64"):
                raise CauHinhError(f"Cot {cot}: khong ho tro kieu {kieu}.")
            if cot not in df:
                continue

            cu = df[cot]
            if kieu in ("str", "string"):
                moi = cu.astype("string").str.strip()
            else:
                moi = pd.to_numeric(cu, errors="coerce").replace([math.inf, -math.inf], math.nan)
                if kieu in ("int", "Int64"):
                    hop_le = moi.mod(1).eq(0) & moi.ge(-(2 ** 63)) & moi.lt(2 ** 63)
                    moi = moi.where(hop_le).astype("Int64")
                else:
                    moi = moi.astype("Float64")

            so_doi += int((cu.notna() & (moi.isna() | cu.ne(moi).fillna(False))).sum())
            df[cot] = moi
        return so_doi

    def _chuyen_ngay_gio(self, df: pd.DataFrame) -> int:
        """Doi sang datetime, dem ca o doc duoc va o sai dinh dang chuyen thanh NaT."""
        so_doi = 0
        for loai, cot in self._cau_hinh["cot_thoi_gian"].items():
            cu = df[cot]
            if pd.api.types.is_datetime64_any_dtype(cu):
                continue
            try:
                df[cot] = pd.to_datetime(
                    cu, format=self._cau_hinh[f"dinh_dang_{loai}"], errors="coerce",
                )
            except (TypeError, ValueError) as loi:
                raise CauHinhError(f"Dinh dang cot {cot} khong hop le: {loi}") from loi
            so_doi += int(cu.notna().sum())
        return so_doi

    def _xu_ly_tuoi_va_nam(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuyen tuoi ngoai mien thanh NA va loc nam neu co nguong."""
        nguong = self._cau_hinh["nguong_lam_sach"]
        cot_tuoi = nguong["cot_tuoi"]
        tuoi = pd.to_numeric(df[cot_tuoi], errors="coerce")
        ngoai_mien = tuoi.notna() & ~tuoi.between(nguong["tuoi_toi_thieu"], nguong["tuoi_toi_da"])
        df[cot_tuoi] = df[cot_tuoi].mask(ngoai_mien)
        logger.info("Tuoi ngoai mien chuyen NA: %s o", ngoai_mien.sum())

        dau, cuoi = nguong["nam_bat_dau"], nguong["nam_ket_thuc"]
        if dau is None and cuoi is None:
            return df

        nam = pd.to_numeric(df[nguong["cot_nam"]], errors="coerce")
        giu = nam.notna()
        if dau is not None:
            giu &= nam.ge(dau).fillna(False)
        if cuoi is not None:
            giu &= nam.le(cuoi).fillna(False)
        if not giu.any():
            raise BangRongError("Khong con dong sau khi loc nam.")
        logger.info("Loc nam: loai=%s dong", (~giu).sum())
        return df.loc[giu].copy()

    def _loc_gia_tri_thieu(
        self,
        df: pd.DataFrame,
        cot_loai: list[str],
        cot_giu: list[str],
        o_thieu: set[tuple[int, object]],
    ) -> pd.DataFrame:
        """Bo dong thieu khoa va cot phu co ty le thieu vuot nguong.

        Tham so:
            df: bang da chuan hoa ma thieu va kieu du lieu.
            cot_loai: cac cot phai co gia tri de giu dong.
            cot_giu: cac cot bat buoc phai giu lai.
            o_thieu: tap vi tri o thieu, duoc bo sung khi loai dong hoac cot.
        Tra ve:
            Bang con lai sau khi loc.
        Ngoai le:
            CotRongError: cot bat buoc toan gia tri thieu truoc khi loc.
            BangRongError: moi dong deu bi loai.
        """
        self._kiem_tra_cot_rong(df, cot_giu)
        loai = df[cot_loai].isna().any(axis=1)
        logger.info("Thieu khoa hoac ma nan nhan: loai=%s dong", loai.sum())
        if loai.any():
            for cot, gia_tri in df.loc[loai].items():
                o_thieu.update((i, cot) for i in gia_tri.index[gia_tri.isna()])
            df = df.loc[~loai].copy()
            if df.empty:
                raise BangRongError("Khong con dong sau khi loai dong thieu khoa.")

        nguong = self._cau_hinh["nguong_lam_sach.ty_le_thieu_toi_da"]
        bo_cot = [cot for cot in df if cot not in cot_giu and df[cot].isna().mean() > nguong]
        for cot in bo_cot:
            o_thieu.update((i, cot) for i in df.index[df[cot].isna()])
        logger.info("Cot phu thieu qua nguong: %s", bo_cot)
        return df.drop(columns=bo_cot) if bo_cot else df

    def _chuan_hoa_danh_muc(self, df: pd.DataFrame) -> int:
        """Gan nhan theo bang ma, dem o doi gia tri va ghi log ma chua biet."""
        so_doi = 0
        for cot, bang_ma in self._cau_hinh["chuan_hoa_danh_muc.bang_ma"].items():
            if cot not in df:
                continue
            cu = df[cot]
            chuoi = cu.astype("string").str.strip()
            ma_so = pd.to_numeric(chuoi, errors="coerce")
            nhan = ma_so.map(bang_ma).fillna(chuoi.map({str(k): v for k, v in bang_ma.items()}))
            da_biet = nhan.notna() | chuoi.isin(list(bang_ma.values()))
            moi = cu.astype("object").where(~da_biet, chuoi)
            moi = moi.where(nhan.isna(), nhan)
            so_doi += int((cu.notna() & cu.ne(moi).fillna(False)).sum())
            la = cu.notna() & ~da_biet
            if la.any():
                logger.warning("Cot %s: giu %s ma chua biet", cot, la.sum())
            df[cot] = moi
        return so_doi

    def _tao_cot_dan_xuat(self, df: pd.DataFrame) -> None:
        """Lay gio trong ngay tu cot thoi gian da chuyen kieu."""
        for muc in self._cau_hinh["cot_dan_xuat"]:
            cot = muc["tu"]
            if not pd.api.types.is_datetime64_any_dtype(df[cot]):
                raise CauHinhError(f"Cot {cot} phai la cot ngay/gio da chuyen kieu.")
            df[muc["ten"]] = df[cot].dt.hour.astype("Int64")


class BoThongKeLamSach:
    """Doc va kiem tra bon bo dem tu bang da lam sach.

    Tham so:
        Khong co.
    Tra ve:
        Doi tuong thong ke khong giu trang thai.
    Ngoai le:
        Khong co khi khoi tao.
    """

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Doc cac so dem da luu trong bang sau lam sach.

        Tham so:
            truoc: bang dau vao ban dau, chi kiem tra kieu DataFrame.
            sau: bang do lam_sach tra ve, con nguyen metadata trong attrs.
        Tra ve:
            Ban sao tu dien co dung bon khoa voi gia tri int khong am:
            gia_tri_thieu: so o da chuan hoa ma thieu hoac bi loai vi thieu.
            ban_ghi_trung: so dong trung hoan toan bi loai.
            kieu_sai: so o da xu ly trong cac buoc chuyen kieu va ngay gio.
            danh_muc_chuan_hoa: so o thay doi khi gan nhan danh muc.
            Moi o chi duoc dem mot lan trong nhom gia tri thieu.
            Cac cot dan xuat khong duoc tinh vao bo dem.
        Ngoai le:
            LoiNhom: khi dau vao sai kieu, thieu metadata hoac bo dem sai.
        """
        if not isinstance(truoc, pd.DataFrame) or not isinstance(sau, pd.DataFrame):
            raise LoiNhom("Thong ke can hai DataFrame truoc va sau.")
        ban_ghi = sau.attrs.get("thong_ke_lam_sach")
        if not isinstance(ban_ghi, dict):
            raise LoiNhom("Thieu metadata thong ke; hay dung ket qua truc tiep tu lam_sach.")
        dem = ban_ghi.get("so_luong")
        khoa = {"gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"}
        if not isinstance(dem, dict) or set(dem) != khoa:
            raise LoiNhom("Thong ke phai co dung bon khoa.")
        if any(type(so) is not int or so < 0 for so in dem.values()):
            raise LoiNhom("So dem phai la int khong am.")
        return dem.copy()


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Goi bo lam sach voi cau hinh mac dinh, khong ghi tep.

    Tham so:
        df: bang da hop nhat.
    Tra ve:
        Bang sach moi, khong sua df.
    Ngoai le:
        CauHinhError: cau hinh sai.
        BangRongError: bang dau vao/ket qua rong.
        ThieuCotError: thieu cot bat buoc.
        CotRongError: cot bat buoc toan thieu.
        LoiNhom: dau vao khong hop le.
    """
    from .cau_hinh import CauHinh

    return BoLamSachTaiNan(CauHinh.mac_dinh()).lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Lay bon bo dem da luu trong bang sau lam sach.

    Tham so:
        truoc: bang goc, chi kiem tra kieu DataFrame.
        sau: ket qua lam sach con nguyen attrs.
    Tra ve:
        Tu dien bon nhom thao tac voi gia tri int khong am.
    Ngoai le:
        LoiNhom: khi dau vao sai kieu, thieu metadata hoac bo dem sai.
    """
    return BoThongKeLamSach().thong_ke(truoc, sau)


def main() -> None:
    """Chay lam sach voi du lieu tho khai bao trong cau hinh mac dinh.

    Tham so:
        Khong co.
    Tra ve:
        Khong co. In kich thuoc bang truoc va sau cung bon bo dem.
    Ngoai le:
        LoiNhom: khi cau hinh, du lieu dau vao hoac ket qua khong hop le.
    """
    from .cau_hinh import CauHinh

    cau_hinh = CauHinh.mac_dinh()
    thu_muc_raw = Path(__file__).resolve().parents[2] / cau_hinh["duong_dan.raw"]
    truoc = NguonNap.chon(thu_muc_raw, cau_hinh).nap(thu_muc_raw)
    sau = BoLamSachTaiNan(cau_hinh).lam_sach(truoc)

    print(f"Truoc lam sach: {len(truoc)} dong, {len(truoc.columns)} cot")
    print(f"Sau lam sach: {len(sau)} dong, {len(sau.columns)} cot")
    for ten, so_luong in thong_ke_lam_sach(truoc, sau).items():
        print(f"{ten}: {so_luong}")
