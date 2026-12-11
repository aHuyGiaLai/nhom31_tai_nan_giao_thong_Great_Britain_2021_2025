"""Lam sach bang da ghep, khong sua dau vao va khong ghi tep.

Ten cot, kieu du lieu, nguong va bang ma deu lay tu cau_hinh.yaml.
Chi loai dong thieu khoa ghep/ma nan nhan; cac o thieu khac giu NA.
Bo dem duoc luu trong DataFrame.attrs de
thong_ke_lam_sach doc lai; CSV khong luu metadata nay.
"""

from __future__ import annotations

import hashlib # Tao dau vet cua du lieu de phat hien bang bi sua
import logging
import math # Kiem tra nguong co phai so huu han
from typing import TYPE_CHECKING

import pandas as pd

from .lop_co_so import BangRongError, CauHinhError, CotRongError, LoiNhom, ThieuCotError

if TYPE_CHECKING:
    from .cau_hinh import CauHinh


class BoLamSachTaiNan:
    """Lam sach bang tai nan da ghep, moi dong la mot nan nhan.

    Tham so:
        cau_hinh: doi tuong chua quy tac lam sach.
    Tra ve:
        Doi tuong lam sach co the dung lai cho nhieu bang.
    Ngoai le:
        CauHinhError: khi quy tac khong hop le luc chay.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Luu cau hinh, khong luu bang du lieu hay bo dem trong doi tuong.

        Tham so:
            cau_hinh: cau hinh cua lan chay.
        Tra ve:
            Khong co.
        Ngoai le:
            Khong co.
        """
        self._cau_hinh = cau_hinh

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tra bang sach moi va metadata thong ke tung nhom thao tac.

        Tham so:
            df: bang da hop nhat cac nguon khai bao trong cau hinh.
        Tra ve:
            DataFrame moi; giu index cua cac dong con lai, ke ca index trung.
        Ngoai le:
            BangRongError: khi dau vao hoac ket qua rong.
            ThieuCotError: khi thieu cot bat buoc.
            CotRongError: khi cot bat buoc toan gia tri thieu.
            CauHinhError: khi quy tac khong hop le.
            LoiNhom: khi dau vao khong phai DataFrame hoac ten cot bi trung.
        """

        # Neu phat hien loi, raise va dung chuong trinh
        self._kiem_tra_cau_hinh()
        self._kiem_tra_dau_vao(df)
        logger = logging.getLogger(__name__) # Lay logger cua module ghi so dong ban dau
        logger.info("Bat dau lam sach: %s dong vao", len(df))
        sach = df.copy(deep=True)
        # Dung vi tri goc de theo doi o, ke ca khi index dau vao bi trung.
        chi_so_goc = df.index.copy()
        # Index dau vao co the bi trung, index tam giup phan biet cac dong
        sach.index = pd.RangeIndex(len(sach))
        # Tao metadata thong ke luu trong attrs (thuoc tinh cua dataframe)
        sach.attrs["thong_ke_lam_sach"] = {
            "truoc": BoThongKeLamSach._dau_vet(df), # Du lieu truoc khi lam sach
            "o_thieu_da_dem": set(),
            "so_luong": {
                "gia_tri_thieu": 0,
                "ban_ghi_trung": 0,
                "kieu_sai": 0,
                "danh_muc_chuan_hoa": 0,
            },
        }
        # Loai trung tren toan bo cot goc, truoc khi mat thong tin do lam sach.
        cac_buoc = [
            self._loai_ban_ghi_trung,
            self._chuan_hoa_ma_thieu,
            self._chuyen_kieu,
            self._xu_ly_mien_gia_tri,
            self._xu_ly_gia_tri_thieu,
            self._chuan_hoa_danh_muc,
            self._tao_cot_dan_xuat,
        ]
        for buoc in cac_buoc:
            so_dong = len(sach)
            sach = buoc(sach)
            # Ghi log sau moi buoc lam sach
            logger.info("%s: vao=%s, ra=%s, loai=%s", buoc.__name__,
                        so_dong, len(sach), so_dong - len(sach))
            if sach.empty:
                raise BangRongError(f"Khong con dong sau buoc {buoc.__name__}.")
        self._kiem_tra_cot_rong(sach)
        sach.index = chi_so_goc.take(sach.index.to_numpy())
        del sach.attrs["thong_ke_lam_sach"]["o_thieu_da_dem"]
        sach.attrs["thong_ke_lam_sach"]["sau"] = BoThongKeLamSach._dau_vet(sach)
        logger.info("Xong lam sach: vao=%s, ra=%s, loai=%s", len(df), len(sach),
                    len(df) - len(sach))
        return sach

    def _cot_bao_ve(self) -> list[str]:
        """Cac cot khong duoc bo: bat buoc, khoa, phan tich va nguon dan xuat."""
        cot = []
        for danh_sach in self._cau_hinh["cot_bat_buoc"].values():
            cot.extend(danh_sach)
        cot.extend(self._cau_hinh["ghep.khoa"])
        cot.extend(self._cau_hinh["xu_ly_thieu.cot_loai_dong"])
        cot.extend(self._cau_hinh["cot_thoi_gian"].values())
        cot.extend([self._cau_hinh["nguong_lam_sach.cot_tuoi"],
                    self._cau_hinh["nguong_lam_sach.cot_nam"]])
        dan_xuat = self._cau_hinh["cot_dan_xuat"]
        ten_moi = [quy_tac["ten"] for quy_tac in dan_xuat]
        for quy_tac in dan_xuat:
            cot.append(quy_tac["tu"])
        for cau_hoi in self._cau_hinh["cau_hoi"]:
            cot.extend(c for c in cau_hoi["theo"] if c not in ten_moi)
        return list(dict.fromkeys(cot))

    def _kiem_tra_cau_hinh(self) -> None:
        """Kiem tra nguong va cac quy tac module nay ho tro."""
        try:
            nguong = self._cau_hinh["nguong_lam_sach"]
            # Kiem tra cac nguong la so huu han
            for ten in ["ty_le_thieu_toi_da", "tuoi_toi_thieu", "tuoi_toi_da"]:
                gia_tri = nguong[ten]
                if (type(gia_tri) not in [int, float] or not math.isfinite(gia_tri)):
                    # Gia tri phai la int | float; khong là NaN hoac inf, -inf
                    raise CauHinhError(f"{ten} phai la so huu han.")
            # Kiem tra khoang gia tri cua ty_le_thieu_toi_da
            if not 0 <= nguong["ty_le_thieu_toi_da"] <= 1:
                raise CauHinhError("ty_le_thieu_toi_da phai nam trong [0, 1].")
            # Kiem tra khoang gia tri cua tuoi
            if not 0 <= nguong["tuoi_toi_thieu"] <= nguong["tuoi_toi_da"]:
                raise CauHinhError("Khoang tuoi lam sach khong hop le.")
            # Kiem tra khoang gia tri cua nam (year)
            dau, cuoi = nguong["nam_bat_dau"], nguong["nam_ket_thuc"]
            for nam in [dau, cuoi]:
                if nam is not None and (type(nam) is not int):
                    raise CauHinhError("Moc nam phai la so nguyen hoac null.")
            if dau is not None and cuoi is not None and dau > cuoi:
                raise CauHinhError("nam_bat_dau phai <= nam_ket_thuc.")
            # Kiem tra kieu du lieu cua cac cot
            for cot, kieu in self._cau_hinh["kieu_cot"].items():
                if kieu not in ["str", "string", "int", "Int64", "float", "Float64"]:
                    raise CauHinhError(f"Cot {cot}: khong ho tro kieu {kieu}.")
            # Kiem tra quy tac tao cot dan xuat
            ten_dan_xuat = set()
            for quy_tac in self._cau_hinh["cot_dan_xuat"]:
                if quy_tac["cach"] != "gio_cua_ngay":
                    raise CauHinhError(f"Khong ho tro cot dan xuat: {quy_tac}.")
                if quy_tac["ten"] == quy_tac["tu"] or quy_tac["ten"] in ten_dan_xuat:
                    raise CauHinhError("Cot dan xuat bi trung ten hoac ghi de cot nguon.")
                if quy_tac["ten"] in self._cot_bao_ve():
                    raise CauHinhError("Cot dan xuat khong duoc ghi de cot can bao ve.")
                ten_dan_xuat.add(quy_tac["ten"])
            # Kiem tra dinh dang ngay, gio
            for loai in ["ngay", "gio"]:
                if not isinstance(self._cau_hinh[f"dinh_dang_{loai}"], str):
                    raise CauHinhError(f"dinh_dang_{loai} phai la chuoi.")
            quy_tac = self._cau_hinh["chuan_hoa_danh_muc"]
            if not isinstance(quy_tac["ma_thieu"], list):
                raise CauHinhError("ma_thieu phai la danh sach.")
            for cot, bang_ma in quy_tac["bang_ma"].items():
                if not isinstance(bang_ma, dict):
                    raise CauHinhError(f"Bang ma cot {cot} phai la tu dien.")
            self._cot_bao_ve()
        except (KeyError, TypeError, AttributeError) as loi:
            raise CauHinhError(f"Cau hinh lam sach thieu hoac sai: {loi}") from loi

    def _kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra bang rong, ten cot trung va cot bat buoc."""
        if not isinstance(df, pd.DataFrame):
            raise LoiNhom("Du lieu lam sach phai la DataFrame.")
        if df.empty:
            raise BangRongError("Bang dau vao khong co du lieu.")
        if not df.columns.is_unique:
            raise LoiNhom("Bang dau vao co ten cot trung nhau.")
        thieu = [cot for cot in self._cot_bao_ve() if cot not in df.columns]
        if thieu:
            raise ThieuCotError(f"Bang lam sach thieu cot: {', '.join(thieu)}")

    def _kiem_tra_cot_rong(self, df: pd.DataFrame) -> None:
        """Bao loi cot duoc bao ve nhung toan NA; cho phep thieu mot phan."""
        for cot in self._cot_bao_ve():
            if df[cot].isna().all():
                raise CotRongError(f"Cot {cot} toan gia tri thieu sau chuan hoa.")

    def _cong_dem(self, df: pd.DataFrame, nhom: str, so_luong: int) -> None:
        """Cong so thao tac cua buoc hien tai vao metadata cua ban sao."""
        df.attrs["thong_ke_lam_sach"]["so_luong"][nhom] += int(so_luong)

    def _dem_o_thieu(self, df: pd.DataFrame, cot: str, mat_na: pd.Series) -> None:
        """Moi o chi tinh mot lan trong nhom thieu, theo vi tri dong goc."""
        ban_ghi = df.attrs["thong_ke_lam_sach"]
        da_dem = ban_ghi["o_thieu_da_dem"]
        for dong in df.index[mat_na.fillna(False)]:
            da_dem.add((int(dong), cot))
        ban_ghi["so_luong"]["gia_tri_thieu"] = len(da_dem)

    def _loai_ban_ghi_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chi bo dong trung hoan toan, khong bo theo ma vu tai nan."""
        trung = df.duplicated(keep="first")
        self._cong_dem(df, "ban_ghi_trung", trung.sum())
        return df.loc[~trung].copy()

    def _chuan_hoa_ma_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa chuoi rong va ma thieu, giu nguyen kinh do am."""
        quy_tac = self._cau_hinh["chuan_hoa_danh_muc"]
        ma_thieu = quy_tac["ma_thieu"]
        for cot in df.columns:
            chuoi = df[cot].astype("string").str.strip()
            thieu = chuoi.eq("").fillna(False)
            if cot in quy_tac["cot_ma_thieu"]:
                thieu = thieu | df[cot].isin(ma_thieu)
                thieu = thieu | chuoi.isin([str(ma) for ma in ma_thieu])
                thieu = thieu | pd.to_numeric(chuoi, errors="coerce").isin(ma_thieu)
            self._dem_o_thieu(df, cot, thieu)
            df[cot] = df[cot].mask(thieu)
        return df

    def _chuyen_kieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuyen kieu tung cot; gia tri khong chuyen duoc thanh NA/NaT."""
        kieu_cot = self._cau_hinh["kieu_cot"]
        for cot, kieu in kieu_cot.items():
            if cot not in df.columns:
                continue
            cu = df[cot]
            if kieu in ["str", "string"]:
                moi = cu.astype("string").str.strip()
                sai = cu.notna() & cu.map(lambda gia_tri: not isinstance(gia_tri, str))
                sai = sai | (cu.notna() & cu.ne(moi).fillna(False))
            else:
                moi = pd.to_numeric(cu, errors="coerce")
                moi = moi.replace([float("inf"), float("-inf")], float("nan"))
                if kieu in ["int", "Int64"]:
                    # So thap phan khong duoc cat thanh so nguyen am tham.
                    moi = moi.where(moi.mod(1).eq(0))
                    moi = moi.where(moi.ge(-(2 ** 63)) & moi.lt(2 ** 63)).astype("Int64")
                else:
                    moi = moi.astype("Float64")
                sai = cu.notna() & (moi.isna() | cu.ne(moi).fillna(False))
            self._cong_dem(df, "kieu_sai", sai.sum())
            df[cot] = moi
        for loai, cot in self._cau_hinh["cot_thoi_gian"].items():
            if cot not in df.columns:
                continue
            if pd.api.types.is_datetime64_any_dtype(df[cot]):
                continue
            cu = df[cot]
            try:
                moi = pd.to_datetime(cu, format=self._cau_hinh[f"dinh_dang_{loai}"],
                                     errors="coerce", exact=True)
            except (TypeError, ValueError) as loi:
                raise CauHinhError(f"Dinh dang cot {cot} khong hop le: {loi}") from loi
            self._cong_dem(df, "kieu_sai", cu.notna().sum())
            df[cot] = moi
        return df

    def _xu_ly_mien_gia_tri(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tuoi ngoai mien thanh NA; loc nam neu co moc cau hinh."""
        nguong = self._cau_hinh["nguong_lam_sach"]
        cot = nguong["cot_tuoi"]
        tuoi = pd.to_numeric(df[cot], errors="coerce")
        sai = tuoi.notna() & ~tuoi.between(nguong["tuoi_toi_thieu"], nguong["tuoi_toi_da"])
        df[cot] = df[cot].mask(sai)
        logging.getLogger(__name__).info("Cot %s: %s tuoi ngoai mien chuyen NA", cot, sai.sum())
        # Loi mien gia tri khong phai loi kieu: ghi log, khong cong vao kieu_sai.
        nam = pd.to_numeric(df[nguong["cot_nam"]], errors="coerce")
        giu = pd.Series(True, index=df.index)
        if nguong["nam_bat_dau"] is not None:
            giu = giu & nam.ge(nguong["nam_bat_dau"]).fillna(False)
        if nguong["nam_ket_thuc"] is not None:
            giu = giu & nam.le(nguong["nam_ket_thuc"]).fillna(False)
        return df.loc[giu].copy()

    def _xu_ly_gia_tri_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bo dong thieu khoa, bo cot phu thieu qua nguong; giu NA con lai."""
        self._kiem_tra_cot_rong(df)
        cot_khoa = list(self._cau_hinh["ghep.khoa"])
        cot_khoa.extend(self._cau_hinh["xu_ly_thieu.cot_loai_dong"])
        cot_khoa = list(dict.fromkeys(cot_khoa))
        loai = df[cot_khoa].isna().any(axis=1)
        for cot in df.columns:
            self._dem_o_thieu(df, cot, loai & df[cot].isna())
        df = df.loc[~loai].copy()
        if df.empty:
            return df
        bao_ve = self._cot_bao_ve()
        nguong = self._cau_hinh["nguong_lam_sach.ty_le_thieu_toi_da"]
        bo_cot = []
        for cot in df.columns:
            if cot not in bao_ve and df[cot].isna().mean() > nguong:
                bo_cot.append(cot)
        for cot in bo_cot:
            self._dem_o_thieu(df, cot, df[cot].isna())
        logging.getLogger(__name__).info("Bo cot thieu qua nguong: %s", bo_cot)
        return df.drop(columns=bo_cot)

    def _chuan_hoa_danh_muc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Doi ma da biet thanh nhan; giu ma la va nhan da chuan hoa."""
        for cot, bang_ma in self._cau_hinh["chuan_hoa_danh_muc.bang_ma"].items():
            if cot not in df.columns:
                continue
            cu = df[cot]
            chuoi = cu.astype("string").str.strip()
            # Ho tro ca 1, "1" va 1.0 tu tep CSV co gia tri thieu.
            so = pd.to_numeric(chuoi, errors="coerce")
            nhan = so.map(bang_ma)
            nhan = nhan.fillna(chuoi.map({str(k): v for k, v in bang_ma.items()}))
            hop_le = nhan.notna() | chuoi.isin(list(bang_ma.values()))
            # Chi sua ma/nhan da biet; ma la giu dung gia tri ban dau.
            moi = cu.astype("object").where(~hop_le, chuoi)
            moi = moi.where(nhan.isna(), nhan)
            doi = cu.notna() & cu.ne(moi).fillna(False)
            self._cong_dem(df, "danh_muc_chuan_hoa", doi.sum())
            la = cu.notna() & ~hop_le
            if la.any():
                logging.getLogger(__name__).warning("Cot %s: giu %s ma chua biet", cot, la.sum())
            df[cot] = moi
        return df

    def _tao_cot_dan_xuat(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lay gio 0..23 tu cot thoi gian, gio thieu van la NA."""
        for quy_tac in self._cau_hinh["cot_dan_xuat"]:
            cot = quy_tac["tu"]
            if not pd.api.types.is_datetime64_any_dtype(df[cot]):
                raise CauHinhError(f"Cot {cot} phai la cot ngay/gio da chuyen kieu.")
            df[quy_tac["ten"]] = df[cot].dt.hour.astype("Int64")
        return df


class BoThongKeLamSach:
    """Doc bo dem va kiem tra chung thuoc dung cap bang truoc/sau.

    Tham so:
        Khong co.
    Tra ve:
        Doi tuong thong ke khong giu trang thai.
    Ngoai le:
        Khong co khi khoi tao.
    """

    @staticmethod
    def _dau_vet(df: pd.DataFrame) -> str:
        """Dau van tay cua gia tri, index, cot va kieu; khong luu ban sao bang."""
        try:
            gia_tri = pd.util.hash_pandas_object(df, index=True).to_numpy().tobytes()
        except (TypeError, ValueError) as loi:
            raise LoiNhom("Bang phai chua gia tri don, khong chua list/dict trong o.") from loi
        luoc_do = repr((list(df.columns), list(map(str, df.dtypes)), df.index.names))
        return hashlib.sha256(gia_tri + luoc_do.encode("utf-8")).hexdigest()

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Tra so thao tac da dem ngay tai tung buoc lam sach.

        Tham so:
            truoc: bang dau vao ban dau.
            sau: bang do lam_sach tra ve, con nguyen metadata trong attrs.
        Tra ve:
            Dung bon khoa int khong am: gia_tri_thieu, ban_ghi_trung,
            kieu_sai, danh_muc_chuan_hoa. Gia tri thieu tinh ca chuan hoa
            ma thieu va loai o NA; moi o chi dem mot lan trong nhom thieu.
            O NA duoc giu nguyen khong tinh; cot dan xuat khong tinh.
        Ngoai le:
            LoiNhom: khi thieu metadata, sai bo dem hoac bang da bi sua.
        """
        if not isinstance(truoc, pd.DataFrame) or not isinstance(sau, pd.DataFrame):
            raise LoiNhom("Thong ke can hai DataFrame truoc va sau.")
        ban_ghi = sau.attrs.get("thong_ke_lam_sach")
        if not isinstance(ban_ghi, dict):
            raise LoiNhom("Thieu metadata thong ke; hay dung ket qua truc tiep tu lam_sach.")
        if (ban_ghi.get("truoc") != self._dau_vet(truoc)
                or ban_ghi.get("sau") != self._dau_vet(sau)):
            raise LoiNhom("Bang truoc/sau khong khop lan lam sach hoac da bi sua.")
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

    cau_hinh = CauHinh.mac_dinh() # Doc cau hinh mac dinh
    bo_lam_sach = BoLamSachTaiNan(cau_hinh) # Tao doi tuong lam sach
    ket_qua = bo_lam_sach.lam_sach(df) # Dua bang vao phuong thuc xu li

    return ket_qua # Tra ve bang sach


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Goi bo thong ke cho cap bang truoc/sau cua cung mot lan lam sach.

    Tham so:
        truoc: bang goc.
        sau: ket qua lam sach con nguyen attrs.
    Tra ve:
        Tu dien bon nhom thao tac voi gia tri int khong am.
    Ngoai le:
        LoiNhom: khi khong du thong tin hoac hai bang khong khop metadata.
    """
    return BoThongKeLamSach().thong_ke(truoc, sau)
