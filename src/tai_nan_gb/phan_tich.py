from __future__ import annotations

from typing import TYPE_CHECKING, Any
import pandas as pd

from .lop_co_so import (
    BangRongError,
    CotRongError,
    GiaTriCotKhongHopLeError,
    ThieuCotError,
)

if TYPE_CHECKING:
    from .cau_hinh import CauHinh
    

class TongHop:
    """Tong hop so lieu tai nan giao thong theo cac nhom cot chi dinh."""
    
    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khoi tao doi tuong tong hop voi cau hinh du an.
        
        Tham so:
            cau_hinh: doi tuong cau hinh doc tu cau_hinh.yaml.
        """
        self._ch = cau_hinh
        self._ket_qua: pd.DataFrame | None = None
    
    def __len__(self) -> int:
        """Tra ve so dong (so nhom) cua bang ket qua tong hop gan nhat."""
        if self._ket_qua is None:
            return 0
        return len(self._ket_qua)
    
    def _lay_cot_nguon(self) -> tuple[str, str]:
        """Lay ten cot khoa vu tai nan va cot muc do thuong vong tu cau hinh."""
        cot_khoa = str(self._ch["ghep.khoa"][0])
        cot_muc_do = str(self._ch["phan_tich.cot_muc_do"])
        return cot_khoa, cot_muc_do
    
    def _kiem_tra_cot(self, df: pd.DataFrame, theo: list[str]) -> None:
        """Kiem tra bang rong, thieu cot hoac cot toan gia tri thieu.

        Tham so:
            df: bang du lieu dau vao.
            theo: danh sach ten cot dung de nhom.
        Ngoai le:
            BangRongError: khi df khong co dong nao.
            ThieuCotError: khi thieu cot nhom hoac cot chi so bat buoc.
            CotRongError: khi cot can dung chi toan gia tri thieu.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dau vao rong.")
        if not theo:
            raise ThieuCotError("Danh sach cot nhom 'theo' khong duoc rong.")
        
        cot_khoa, cot_muc_do = self._lay_cot_nguon()
        cot_bat_buoc = list(dict.fromkeys([*theo, cot_khoa, cot_muc_do]))
        
        for cot in cot_bat_buoc:
            if cot not in df.columns:
                raise ThieuCotError(f"Thieu cot bat buoc trong bang: {cot}")
            if df[cot].isna().all():
                raise CotRongError(f"Cot chi toan gia tri thieu: {cot}")
        
    def chay(
        self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Nhom du lieu va tinh so vu, tong nan nhan, ty le thuong vong nang.

        Tham so:
            df: bang du lieu da lam sach.
            theo: danh sach ten cot dung de nhom.
        Tra ve:
            Bang moi gom cac nhom va cac cot so_vu, tong_nan_nhan, ty_le_fatal_serious.
        Ngoai le:
            BangRongError: khi bang dau vao rong.
            ThieuCotError: khi thieu cot trong theo hoac cot chi so.
            CotRongError: khi cot can dung chi toan gia tri thieu.
            GiaTriCotKhongHopLeError: khi cot muc do co gia tri khong phai nhan trong bang ma.
        """
        self._kiem_tra_cot(df, theo) 
        
        cot_khoa, cot_muc_do = self._lay_cot_nguon()
        bang_ma = self._ch["chuan_hoa_danh_muc.bang_ma"][cot_muc_do]
        if not df[cot_muc_do].dropna().isin(bang_ma.values()).all():
            raise GiaTriCotKhongHopLeError(
                f"Gia tri muc do chua chuan hoa trong cot: {cot_muc_do}. "
                "Hay chay LamSach truoc khi tong hop."
            )

        muc_nghiem_trong = self._ch["phan_tich.muc_nghiem_trong"]
        cac_chi_so = {str(muc["do"]) for muc in self._ch["cau_hoi"]}
        
        ban_sao = df.copy()
        ban_sao["_la_nghiem_trong"] = ban_sao[cot_muc_do].isin(muc_nghiem_trong)
        
        kq = ban_sao.groupby(theo, observed=True, as_index=False).agg(
            so_vu=(cot_khoa, "nunique"),
            tong_nan_nhan=(cot_muc_do, "count"),
            so_nghiem_trong=("_la_nghiem_trong", "sum"),
        )
        kq["ty_le_fatal_serious"] = (kq["so_nghiem_trong"] / kq["tong_nan_nhan"]) * 100

        cot_giu = list(dict.fromkeys(theo))
        if "so_vu" in cac_chi_so and "so_vu" not in cot_giu:
            cot_giu.append("so_vu")
        if "ty_le_fatal_serious" in cac_chi_so:
            for cot in ("tong_nan_nhan", "ty_le_fatal_serious"):
                if cot not in cot_giu:
                    cot_giu.append(cot)
                    
        kq = kq[cot_giu]
        self._ket_qua = kq
        return kq
    
    
class TraLoiCauHoi:
    """Doc va tra loi cac cau hoi tu cau hinh thong qua TongHop."""
    
    def __init__(self, cau_hinh: CauHinh, tong_hop_obj: TongHop) -> None:
        """Khoi tao doi tuong tra loi cau hoi.

        Tham so:
            cau_hinh: doi tuong cau hinh du an.
            tong_hop_obj: doi tuong TongHop dung de tinh bang thong ke.
        """
        self._ch = cau_hinh
        self._tong_hop = tong_hop_obj
    
    def _tra_loi_mot(self, bang: pd.DataFrame, cau_hoi: dict[str, Any]) -> object:
        """Lay cau tra loi tu bang da tong hop theo cac cot cua cau hoi.
        
        Tham so:
            bang: bang tong hop theo cac cot trong cau hoi.
            cau_hoi: tu dien mo ta mot cau hoi (gom khoa theo, do).
        Tra ve:
            Mot chuoi hoac con so don le cho tep tom_tat.json.
        Ngoai le:
            ThieuCotError: khi cot chi so 'do' khong ton tai sau tong hop.
        """
        cot_nhom: list[str] = cau_hoi["theo"]
        cot_do = str(cau_hoi["do"])
        
        if cot_do not in bang.columns:
            raise ThieuCotError(f"Khong tim thay cot chi so: {cot_do}")
        if bang[cot_do].isna().all():
            raise CotRongError(f"Cot chi toan gia tri thieu: {cot_do}")
        
        idx_max = bang[cot_do].idxmax()
        nhan = " - ".join(str(bang.at[idx_max, cot]) for cot in cot_nhom)
        
        if cot_do.startswith("ty_le_"):
            gia_tri = float(bang.at[idx_max, cot_do])
            return f"{nhan} ({gia_tri:.2f}%)"
        return nhan
        
    
    def chay(self, df: pd.DataFrame) -> dict[str, object]:
        """Tra loi toan bo danh sach cau hoi khai bao trong cau_hinh.yaml.

        Tham so:
            df: bang du lieu da lam sach.
        Tra ve:
            Tu dien anh xa ten cau hoi voi ket qua don le (so hoac chuoi).
        Ngoai le:
            BangRongError: khi bang dau vao rong.
        """
        ket_qua, _ = self.chay_kem_bang(df)
        return ket_qua

    def chay_kem_bang(
        self, df: pd.DataFrame,
    ) -> tuple[dict[str, object], dict[tuple[str, ...], pd.DataFrame]]:
        """Tra loi cac cau hoi va tra lai cac bang tong hop da su dung.

        Tham so:
            df: bang du lieu da lam sach.
        Tra ve:
            Tu dien cau tra loi va tu dien bang tong hop theo tung bo cot nhom.
        Ngoai le:
            BangRongError: bang dau vao rong hoac khong co nhom sau khi tong hop.
            ThieuCotError: thieu cot nhom hoac cot chi so can de tra loi.
            CotRongError: cot can de tong hop hoac tra loi toan gia tri thieu.
            GiaTriCotKhongHopLeError: gia tri muc do chua duoc chuan hoa.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dau vao rong.")
        
        ket_qua: dict[str, object] = {}
        cac_bang: dict[tuple[str, ...], pd.DataFrame] = {}
        for muc in self._ch["cau_hoi"]:
            theo = tuple(muc["theo"])
            if theo not in cac_bang:
                bang = self._tong_hop.chay(df, list(theo))
                if len(self._tong_hop) == 0:
                    raise BangRongError("Khong co nhom du lieu nao khi tong hop.")
                cac_bang[theo] = bang
            ket_qua[str(muc["ten"])] = self._tra_loi_mot(cac_bang[theo], muc)
        return ket_qua, cac_bang
    
def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.
    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.
    Ngoai le:
        ThieuCotError: khi mot ten cot trong theo khong co trong df.
    """       
    from .cau_hinh import CauHinh
    
    return TongHop(CauHinh.mac_dinh()).chay(df, theo) 
    
def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cac cau hoi phan tich tu du lieu da lam sach.
    
    Tham so:
        df: bang du lieu da lam sach.
    Tra ve:
        Tu dien chua cac ket qua chinh dang so hoac chuoi.
    Ngoai le:
        BangRongError: khi bang du lieu dau vao rong.
    """
    from .cau_hinh import CauHinh
    
    ch = CauHinh.mac_dinh()
    return TraLoiCauHoi(ch, TongHop(ch)).chay(df)
