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

    def ve_tat_ca(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Ve toan bo bieu do trong cau hinh va luu vao thu muc dau ra.

        Tham so:
            df: bang du lieu tai nan da lam sach.
            thu_muc_ra: thu muc dich de luu cac tep .png.

        Tra ve:
            Danh sach duong dan cac tep hinh da duoc tao.

        Ngoai le:
            BangRongError: khi bang du lieu dau vao khong co dong nao.
            ThieuCotError: khi thieu cot can thiet de ve bieu do.
            CotRongError: khi cot can ve chi chua toan gia tri null.
            GhiTepError: khi khong tao duoc thu muc hoac khong ghi duoc tep anh.
        """
        if df.empty:
            raise BangRongError("Bang du lieu rong, khong the ve bieu do")

        thu_muc = self._chuan_bi_thu_muc(thu_muc_ra)
        logger.info("Bat dau ve %d bieu do vao '%s'", len(self.danh_sach_bieu_do), thu_muc)

        ket_qua: list[Path] = []
        for muc in self.danh_sach_bieu_do:
            duong_dan = thu_muc / f"{muc['ten']}.png"
            tieu_de = muc.get("tieu_de")
            if muc["loai"] == "nhiet":
                tep_ra = self.ve_ban_do_nhiet(
                    df=df,
                    cot_x=muc["x"],
                    cot_y=muc["y"],
                    duong_dan_ra=duong_dan,
                    tieu_de=tieu_de,
                )
            else:
                chi_so = self._xac_dinh_chi_so(muc)
                tep_ra = self.ve_bieu_do_cot(
                    df=df,
                    cot_x=muc["x"],
                    chi_so=chi_so,
                    duong_dan_ra=duong_dan,
                    tieu_de=tieu_de,
                )
            ket_qua.append(tep_ra)

        self._da_ve = ket_qua
        logger.info("Hoan tat ve %d bieu do", len(self._da_ve))
        return list(self._da_ve)

    def ve_ban_do_nhiet(
        self,
        df: pd.DataFrame,
        cot_x: str,
        cot_y: str,
        duong_dan_ra: str | Path,
        tieu_de: str | None = None,
    ) -> Path:
        """Ve ban do nhiet so vu tai nan theo hai chieu phan nhom.

        Tham so:
            df: bang du lieu tai nan da lam sach.
            cot_x: ten cot bieu dien tren truc hoanh.
            cot_y: ten cot bieu dien tren truc tung.
            duong_dan_ra: duong dan tep .png dau ra.
            tieu_de: tieu de tuy chon cho bieu do.

        Tra ve:
            Duong dan tep anh da luu.

        Ngoai le:
            BangRongError: khi bang du lieu rong.
            ThieuCotError: khi thieu cot_x, cot_y hoac cot khoa vu.
            CotRongError: khi cot bat buoc chi toan gia tri null.
            GhiTepError: khi khong luu duoc tep anh ra dia.
        """
        cot_khoa = self._cot_khoa_vu()
        self._kiem_tra_bang(df, [cot_x, cot_y, cot_khoa])

        bang_nhiet = self._tinh_bang_nhiet(df, cot_x, cot_y, cot_khoa)
        if bang_nhiet.empty:
            raise CotRongError(f"Khong co du lieu hop le cho cap cot ({cot_x}, {cot_y})")

        ma_tran = bang_nhiet.to_numpy(dtype=float)
        fig = Figure(figsize=(12, 5.5))
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)

        anh_nhiet = ax.imshow(ma_tran, aspect="auto", cmap="YlOrRd", vmin=0)
        thanh_mau = fig.colorbar(anh_nhiet, ax=ax, pad=0.02)
        thanh_mau.set_label("Số vụ tai nạn (vụ)", fontsize=10)
        thanh_mau.locator = MaxNLocator(integer=True)
        thanh_mau.formatter = FuncFormatter(lambda val, _: f"{int(round(val)):,}")
        thanh_mau.update_ticks()

        nhan_x = [str(c) for c in bang_nhiet.columns]
        nhan_y = [str(r) for r in bang_nhiet.index]
        ax.set_xticks(np.arange(len(nhan_x)))
        ax.set_xticklabels(nhan_x, rotation=0, fontsize=9)
        ax.set_yticks(np.arange(len(nhan_y)))
        ax.set_yticklabels(nhan_y, fontsize=9)

        hang_max, cot_max = np.unravel_index(np.argmax(ma_tran), ma_tran.shape)
        gia_tri_max = int(round(ma_tran[hang_max, cot_max]))
        ax.scatter(
            [cot_max],
            [hang_max],
            s=110,
            facecolors="none",
            edgecolors="#1a202c",
            linewidths=2.0,
            zorder=4,
            label=f"Đỉnh: {nhan_y[hang_max]}, {nhan_x[cot_max]} ({gia_tri_max:,} vụ)",
        )

        nhan_truc_x = f"{cot_x} (giờ)" if cot_x == "gio" else cot_x
        ax.set_xlabel(nhan_truc_x, fontsize=10, labelpad=8)
        ax.set_ylabel(cot_y, fontsize=10, labelpad=8)
        ax.set_title(
            tieu_de or f"Mật độ số vụ tai nạn theo {cot_y} và {cot_x}",
            fontsize=12,
            fontweight="bold",
            pad=12,
        )
        ax.legend(loc="upper right", frameon=True, facecolor="white", framealpha=0.9)
        fig.tight_layout()

        return self._luu_hinh(fig, Path(duong_dan_ra))

    def ve_bieu_do_cot(
        self,
        df: pd.DataFrame,
        cot_x: str,
        chi_so: str,
        duong_dan_ra: str | Path,
        tieu_de: str | None = None,
    ) -> Path:
        """Ve bieu do cot ngang so sanh so vu hoac ty le nghiem trong theo nhom.

        Tham so:
            df: bang du lieu tai nan da lam sach.
            cot_x: ten cot phan nhom hien thi tren truc danh muc.
            chi_so: ten chi so can ve ('so_vu' hoac 'ty_le_fatal_serious').
            duong_dan_ra: duong dan tep .png dau ra.
            tieu_de: tieu de tuy chon cho bieu do.

        Tra ve:
            Duong dan tep anh da luu.

        Ngoai le:
            CauHinhError: khi chi_so khong nam trong danh sach ho tro.
            BangRongError: khi bang du lieu rong.
            ThieuCotError: khi thieu cot can thiet trong df.
            CotRongError: khi cot can ve chi toan gia tri null.
            GhiTepError: khi khong luu duoc tep anh ra dia.
        """
        if chi_so not in self.CHI_SO_HO_TRO:
            raise CauHinhError(f"Chi so bieu do khong ho tro: '{chi_so}'")

        chuoi_gt, trung_binh, nhan_x, tieu_de_mac_dinh, mau_cot, dinh_dang = (
            self._tinh_bang_cot(df, cot_x, chi_so)
        )

        nhan_nhom = [str(k) for k in chuoi_gt.index]
        gia_tri = chuoi_gt.to_numpy(dtype=float)

        cao_hinh = max(4.2, 0.55 * len(nhan_nhom) + 1.8)
        fig = Figure(figsize=(10.5, cao_hinh))
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)

        vi_tri = np.arange(len(nhan_nhom))
        ax.barh(vi_tri, gia_tri, color=mau_cot, height=0.62, label="Giá trị theo nhóm")
        ax.axvline(
            trung_binh,
            color=self.MAU_TRUNG_BINH,
            linestyle="--",
            linewidth=1.5,
            label=f"Trung bình chung ({dinh_dang(trung_binh, la_trung_binh=True)})",
        )

        ax.set_yticks(vi_tri)
        ax.set_yticklabels(nhan_nhom, fontsize=9.5)
        ax.invert_yaxis()

        gia_tri_max = float(np.max(gia_tri)) if len(gia_tri) > 0 else 0.0
        gioi_han_phai = gia_tri_max * 1.18 if gia_tri_max > 0 else 1.0
        ax.set_xlim(left=0, right=gioi_han_phai)

        khoang_dem = gioi_han_phai * 0.015
        for idx, val in enumerate(gia_tri):
            ax.text(
                val + khoang_dem,
                idx,
                dinh_dang(val),
                va="center",
                ha="left",
                fontsize=9,
                color="#1a202c",
            )

        ax.set_xlabel(nhan_x, fontsize=10, labelpad=8)
        ax.set_ylabel(cot_x, fontsize=10, labelpad=8)
        ax.set_title(tieu_de or tieu_de_mac_dinh, fontsize=12, fontweight="bold", pad=12)
        ax.xaxis.grid(True, linestyle=":", alpha=0.6)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(loc="lower right", frameon=True, facecolor="white", framealpha=0.9)
        fig.tight_layout()

        return self._luu_hinh(fig, Path(duong_dan_ra))

    def _kiem_tra_cau_hinh(self) -> None:
        """Kiem tra tinh hop le cua khoi cau hinh bieu_do."""
        dpi = self.dpi
        if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi < self.DPI_TOI_THIEU:
            raise CauHinhError(
                f"cau_hinh.yaml: 'bieu_do.dpi' phai la so nguyen >= {self.DPI_TOI_THIEU}"
            )

        danh_sach = self.danh_sach_bieu_do
        if not isinstance(danh_sach, list) or not danh_sach:
            raise CauHinhError("cau_hinh.yaml: 'bieu_do.danh_sach' phai la danh sach khong rong")

        for muc in danh_sach:
            if not isinstance(muc, dict):
                raise CauHinhError("cau_hinh.yaml: moi muc trong 'bieu_do.danh_sach' phai la dict")
            for khoa in ("ten", "loai", "x"):
                if not muc.get(khoa):
                    raise CauHinhError(f"cau_hinh.yaml: thieu khoa '{khoa}' trong cau hinh bieu do")
            loai = muc["loai"]
            if loai not in self.LOAI_HO_TRO:
                raise CauHinhError(f"cau_hinh.yaml: loai bieu do khong ho tro '{loai}'")
            if loai == "nhiet" and not muc.get("y"):
                raise CauHinhError(
                    f"cau_hinh.yaml: bieu do nhiet '{muc['ten']}' bat buoc co khoa 'y'"
                )

    def _chuan_bi_thu_muc(self, thu_muc_ra: str | Path) -> Path:
        """Tao thu muc dich neu chua ton tai va bao loi neu duong dan khong hop le."""
        thu_muc = Path(thu_muc_ra)
        if thu_muc.exists() and not thu_muc.is_dir():
            raise GhiTepError(f"Duong dan dau ra khong phai thu muc: {thu_muc}")
        try:
            thu_muc.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise GhiTepError(f"Khong tao duoc thu muc '{thu_muc}': {exc}") from exc
        return thu_muc

    def _kiem_tra_bang(self, df: pd.DataFrame, cot_can: list[str]) -> None:
        """Xac nhan bang khong rong, du cot va khong co cot toan null."""
        if df.empty:
            raise BangRongError("Bang du lieu rong, khong the ve bieu do")
        cot_thieu = [cot for cot in cot_can if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Thieu cot bat buoc de ve bieu do: {', '.join(cot_thieu)}")
        for cot in cot_can:
            if df[cot].isna().all():
                raise CotRongError(f"Cot '{cot}' chi chua toan gia tri null")

    def _luu_hinh(self, fig: Figure, duong_dan_ra: Path) -> Path:
        """Ghi doi tuong Figure ra tep PNG theo DPI da cau hinh."""
        self._chuan_bi_thu_muc(duong_dan_ra.parent)
        try:
            fig.savefig(duong_dan_ra, dpi=self.dpi, bbox_inches="tight")
        except OSError as exc:
            raise GhiTepError(f"Khong ghi duoc tep bieu do '{duong_dan_ra}': {exc}") from exc
        logger.info("Da luu bieu do '%s' (%d dpi)", duong_dan_ra, self.dpi)
        return duong_dan_ra

    def _cot_khoa_vu(self) -> str:
        """Lay ten cot khoa dinh danh vu tai nan tu cau hinh ghep."""
        khoa = self._cau_hinh["ghep.khoa"]
        if not isinstance(khoa, list) or not khoa:
            raise CauHinhError("cau_hinh.yaml: 'ghep.khoa' phai la danh sach co it nhat 1 khoa")
        return str(khoa[0])

    def _cot_muc_do(self, df: pd.DataFrame) -> str:
        """Chon cot muc do nghiem trong hien co trong bang du lieu."""
        for cot in ("casualty_severity", "collision_severity"):
            if cot in df.columns:
                return cot
        raise ThieuCotError(
            "Thieu cot muc do nghiem trong ('casualty_severity' hoac 'collision_severity')"
        )

    def _xac_dinh_chi_so(self, muc: dict[str, Any]) -> str:
        """Xac dinh chi so cho bieu do cot tu khoa 'do' hoac ten bieu do."""
        if "do" in muc and muc["do"]:
            chi_so = str(muc["do"])
            if chi_so not in self.CHI_SO_HO_TRO:
                raise CauHinhError(f"cau_hinh.yaml: chi so '{chi_so}' khong duoc ho tro")
            return chi_so
        ten = str(muc["ten"]).lower()
        if "ty_le" in ten or "nghiem_trong" in ten:
            return "ty_le_fatal_serious"
        return "so_vu"

    def _lay_tap_nghiem_trong(self, cot_muc_do: str) -> set[Any]:
        """Lay tap gia tri ung voi muc Fatal (1) va Serious (2) tu bang_ma."""
        bang_ma = self._cau_hinh["chuan_hoa_danh_muc.bang_ma"]
        anh_xa = bang_ma.get(cot_muc_do, {})
        tap_gia_tri: set[Any] = {1, 2, "1", "2"}
        for ma in (1, 2):
            if ma in anh_xa:
                tap_gia_tri.add(anh_xa[ma])
            if str(ma) in anh_xa:
                tap_gia_tri.add(anh_xa[str(ma)])
        return tap_gia_tri

    def _sap_xep_nhan(self, cot: str, gia_tri_hien_co: list[Any]) -> list[Any]:
        """Sap xep thu tu nhan truc theo bang_ma trong cau hinh hoac theo gia tri so."""
        bang_ma = self._cau_hinh["chuan_hoa_danh_muc.bang_ma"]
        if cot in bang_ma and isinstance(bang_ma[cot], dict):
            thu_tu_chuan = list(bang_ma[cot].values())
            da_chon = [nhan for nhan in thu_tu_chuan if nhan in gia_tri_hien_co]
            bo_sung = [nhan for nhan in gia_tri_hien_co if nhan not in da_chon]
            return da_chon + sorted(bo_sung, key=str)

        try:
            return sorted(gia_tri_hien_co, key=lambda x: float(x))
        except (TypeError, ValueError):
            return sorted(gia_tri_hien_co, key=str)

    def _tinh_bang_nhiet(
        self,
        df: pd.DataFrame,
        cot_x: str,
        cot_y: str,
        cot_khoa: str,
    ) -> pd.DataFrame:
        """Tong hop bang xoay dem so vu duy nhat theo hai truc cot_y va cot_x."""
        hop_le = df[[cot_x, cot_y, cot_khoa]].dropna(subset=[cot_x, cot_y, cot_khoa])
        if hop_le.empty:
            return pd.DataFrame()

        dem_nhom = hop_le.groupby([cot_y, cot_x], observed=True)[cot_khoa].nunique()
        bang_xoay = dem_nhom.unstack(fill_value=0)

        thu_tu_hang = self._sap_xep_nhan(cot_y, list(bang_xoay.index))
        thu_tu_cot = self._sap_xep_nhan(cot_x, list(bang_xoay.columns))
        return bang_xoay.reindex(index=thu_tu_hang, columns=thu_tu_cot, fill_value=0)

    def _tinh_bang_cot(
        self,
        df: pd.DataFrame,
        cot_x: str,
        chi_so: str,
    ) -> tuple[pd.Series, float, str, str, str, Any]:
        """Tinh chuoi gia tri, moc trung binh va tham so trinh bay cho bieu do cot."""
        if chi_so == "so_vu":
            cot_khoa = self._cot_khoa_vu()
            self._kiem_tra_bang(df, [cot_x, cot_khoa])
            hop_le = df[[cot_x, cot_khoa]].dropna(subset=[cot_x, cot_khoa])
            if hop_le.empty:
                raise CotRongError(f"Khong co du lieu hop le cho '{cot_x}'")
            chuoi_gt = (
                hop_le.groupby(cot_x, observed=True)[cot_khoa]
                .nunique()
                .sort_values(ascending=False)
            )
            trung_binh = float(np.mean(chuoi_gt.to_numpy(dtype=float)))
            return (
                chuoi_gt,
                trung_binh,
                "Số vụ tai nạn (vụ)",
                f"Số vụ tai nạn giao thông theo {cot_x}",
                self.MAU_COT,
                lambda val, la_trung_binh=False: (
                    f"{val:,.1f}" if la_trung_binh and not float(val).is_integer()
                    else f"{int(round(val)):,}"
                ),
            )

        cot_muc_do = self._cot_muc_do(df)
        self._kiem_tra_bang(df, [cot_x, cot_muc_do])
        hop_le = df[[cot_x, cot_muc_do]].dropna(subset=[cot_x, cot_muc_do])
        if hop_le.empty:
            raise CotRongError(f"Khong co du lieu hop le cho '{cot_x}'")

        tap_nghiem_trong = self._lay_tap_nghiem_trong(cot_muc_do)
        co_nghiem_trong = hop_le[cot_muc_do].isin(tap_nghiem_trong).to_numpy(dtype=float) * 100.0
        bang_tam = pd.DataFrame({cot_x: hop_le[cot_x].to_numpy(), "_nghiem_trong": co_nghiem_trong})
        chuoi_gt = (
            bang_tam.groupby(cot_x, observed=True)["_nghiem_trong"]
            .mean()
            .sort_values(ascending=False)
        )
        trung_binh = float(np.mean(co_nghiem_trong))
        return (
            chuoi_gt,
            trung_binh,
            "Tỷ lệ nghiêm trọng (%)",
            f"Tỷ lệ thương vong nghiêm trọng theo {cot_x}",
            self.MAU_COT_NGHIEM_TRONG,
            lambda val, la_trung_binh=False: f"{val:.1f}%",
        )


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