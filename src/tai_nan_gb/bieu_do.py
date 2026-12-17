import logging
from pathlib import Path
from typing import Any

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, CauHinhError, GhiTepError
from .phan_tich import TongHop

logger = logging.getLogger(__name__)


class VeBieuDo:
    """Ve va luu cac bieu do thong ke tai nan giao thong theo cau hinh."""

    DPI_TOI_THIEU: int = 150
    LOAI_HO_TRO: tuple[str, ...] = ("nhiet", "cot")

    def __init__(self, cau_hinh: CauHinh, tong_hop: TongHop | None = None) -> None:
        """Khoi tao bo ve bieu do tu cau hinh du an va doi tuong TongHop.

        Tham so:
            cau_hinh: doi tuong CauHinh chua tham so va danh sach bieu do.
            tong_hop: doi tuong TongHop dung chung; mac dinh khoi tao tu cau_hinh.

        Ngoai le:
            CauHinhError: khi cau hinh bieu do thieu khoa hoac gia tri khong hop le.
        """
        self._cau_hinh = cau_hinh
        self._tong_hop = tong_hop if tong_hop is not None else TongHop(cau_hinh)
        self._da_ve: list[Path] = []
        self._kiem_tra_cau_hinh()

    @property
    def dpi(self) -> int:
        """Lay do phan giai DPI dung khi xuat tep anh PNG.

        Tra ve:
            So nguyen bieu dien do phan giai DPI doc tu cau hinh.

        Ngoai le:
            CauHinhError: khi thieu khoa `bieu_do.dpi` trong cau hinh.
        """
        return self._cau_hinh["bieu_do.dpi"]

    def __len__(self) -> int:
        """Tra ve so luong bieu do da ve trong lan chay gan nhat.

        Tra ve:
            So nguyen la so tep bieu do da duoc tao.
        """
        return len(self._da_ve)

    def __repr__(self) -> str:
        """Tao chuoi mo ta tom tat trang thai doi tuong VeBieuDo.

        Tra ve:
            Chuoi mo ta gom gia tri `dpi` va so luong bieu do da ve.
        """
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
            GiaTriCotKhongHopLeError: khi cot muc do chua duoc chuan hoa nhan.
            GhiTepError: khi duong dan ra khong hop le hoac khong ghi duoc tep.
        """
        if df.empty:
            raise BangRongError("Bang du lieu rong, khong the ve bieu do")

        thu_muc = Path(thu_muc_ra)
        if thu_muc.exists() and not thu_muc.is_dir():
            raise GhiTepError(f"Duong dan dau ra khong phai thu muc: {thu_muc}")

        danh_sach = self._cau_hinh["bieu_do.danh_sach"]
        logger.info("Bat dau ve %d bieu do vao '%s'", len(danh_sach), thu_muc)

        ket_qua: list[Path] = []
        for muc in danh_sach:
            duong_dan = thu_muc / f"{muc['ten']}.png"
            if muc["loai"] == "nhiet":
                tep_ra = self.ve_ban_do_nhiet(df, muc, duong_dan)
            else:
                tep_ra = self.ve_bieu_do_cot(df, muc, duong_dan)
            ket_qua.append(tep_ra)

        self._da_ve = ket_qua
        logger.info("Hoan tat ve %d bieu do", len(self._da_ve))
        return list(self._da_ve)

    def ve_ban_do_nhiet(
        self, df: pd.DataFrame, muc: dict[str, Any], duong_dan_ra: Path
    ) -> Path:
        """Ve ban do nhiet theo hai cot phan nhom khai bao trong muc cau hinh.

        Tham so:
            df: bang du lieu tai nan da lam sach.
            muc: tu dien cau hinh cua mot bieu do nhiet.
            duong_dan_ra: duong dan tep .png dau ra.

        Tra ve:
            Duong dan tep anh da luu.

        Ngoai le:
            BangRongError: khi bang du lieu rong.
            ThieuCotError: khi thieu cot nhom hoac cot chi so bat buoc.
            CotRongError: khi cot bat buoc chi toan gia tri null.
            GiaTriCotKhongHopLeError: khi cot muc do chua duoc chuan hoa nhan.
            GhiTepError: khi khong luu duoc tep anh ra dia.
        """
        cot_x, cot_y, chi_so = muc["x"], muc["y"], muc["do"]
        bang_th = self._tong_hop.chay(df, [cot_y, cot_x])
        bang_xoay = bang_th.pivot(index=cot_y, columns=cot_x, values=chi_so).fillna(0.0)
        bang_nhiet = bang_xoay.reindex(
            index=self._sap_xep_nhan(cot_y, list(bang_xoay.index)),
            columns=self._sap_xep_nhan(cot_x, list(bang_xoay.columns)),
            fill_value=0.0,
        )

        gd = self._cau_hinh["bieu_do.giao_dien"]
        fig = Figure(figsize=tuple(gd["kich_thuoc_nhiet"]))
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)

        anh = ax.imshow(
            bang_nhiet.to_numpy(dtype=float),
            aspect="auto",
            cmap=gd["bang_mau_nhiet"],
            vmin=0,
        )
        fig.colorbar(anh, ax=ax).set_label(muc.get("nhan_thanh_mau", chi_so))
        ax.set_xticks(range(len(bang_nhiet.columns)))
        ax.set_xticklabels([str(c) for c in bang_nhiet.columns])
        ax.set_yticks(range(len(bang_nhiet.index)))
        ax.set_yticklabels([str(r) for r in bang_nhiet.index])
        ax.set_xlabel(muc.get("nhan_x", cot_x))
        ax.set_ylabel(muc.get("nhan_y", cot_y))
        ax.set_title(muc.get("tieu_de", muc["ten"]))
        fig.tight_layout()
        return self._luu_hinh(fig, duong_dan_ra)

    def ve_bieu_do_cot(
        self, df: pd.DataFrame, muc: dict[str, Any], duong_dan_ra: Path
    ) -> Path:
        """Ve bieu do cot ngang so sanh chi so theo nhom khai bao trong cau hinh.

        Tham so:
            df: bang du lieu tai nan da lam sach.
            muc: tu dien cau hinh cua mot bieu do cot.
            duong_dan_ra: duong dan tep .png dau ra.

        Tra ve:
            Duong dan tep anh da luu.

        Ngoai le:
            BangRongError: khi bang du lieu rong.
            ThieuCotError: khi thieu cot nhom hoac cot chi so bat buoc.
            CotRongError: khi cot bat buoc chi toan gia tri null.
            GiaTriCotKhongHopLeError: khi cot muc do chua duoc chuan hoa nhan.
            GhiTepError: khi khong luu duoc tep anh ra dia.
        """
        cot_x, chi_so = muc["x"], muc["do"]
        bang_th = self._tong_hop.chay(df, [cot_x]).sort_values(chi_so, ascending=False)

        gd = self._cau_hinh["bieu_do.giao_dien"]
        mau = gd["mau_ty_le"] if chi_so.startswith("ty_le_") else gd["mau_so_vu"]
        so_tp = gd["so_chu_so_thap_phan"]

        fig = Figure(figsize=(gd["chieu_rong_cot"], 5.0))
        FigureCanvasAgg(fig)
        ax = fig.add_subplot(111)

        nhan_x = muc.get("nhan_x", chi_so)
        cac_cot = ax.barh(
            bang_th[cot_x].astype(str), bang_th[chi_so], color=mau, label=nhan_x
        )
        dinh_dang = f"%.{so_tp}f%%" if chi_so.startswith("ty_le_") else "%d"
        ax.bar_label(cac_cot, fmt=dinh_dang, padding=3)
        ax.invert_yaxis()
        dinh = float(bang_th[chi_so].max())
        ax.set_xlim(left=0, right=dinh * 1.15 if dinh > 0 else 1.0)
        ax.set_xlabel(nhan_x)
        ax.set_ylabel(muc.get("nhan_y", cot_x))
        ax.set_title(muc.get("tieu_de", muc["ten"]))
        ax.legend(loc="lower right")
        fig.tight_layout()
        return self._luu_hinh(fig, duong_dan_ra)

    def _kiem_tra_cau_hinh(self) -> None:
        """Kiem tra tinh hop le cua khoi cau hinh `bieu_do`.

        Ngoai le:
            CauHinhError: khi DPI, danh sach, loai hoac chi so bieu do khong hop le.
        """
        dpi = self.dpi
        if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi < self.DPI_TOI_THIEU:
            raise CauHinhError(
                f"cau_hinh.yaml: 'bieu_do.dpi' phai la so nguyen >= {self.DPI_TOI_THIEU}"
            )

        danh_sach = self._cau_hinh["bieu_do.danh_sach"]
        if not isinstance(danh_sach, list) or not danh_sach:
            raise CauHinhError("cau_hinh.yaml: 'bieu_do.danh_sach' phai la danh sach khong rong")

        for vi_tri, muc in enumerate(danh_sach):
            khoa = f"bieu_do.danh_sach[{vi_tri}]"
            if not isinstance(muc, dict) or muc.get("loai") not in self.LOAI_HO_TRO:
                raise CauHinhError(f"cau_hinh.yaml: '{khoa}.loai' phai la 'nhiet' hoac 'cot'")
            if not isinstance(muc.get("do"), str) or not muc["do"].strip():
                raise CauHinhError(f"cau_hinh.yaml: '{khoa}.do' phai la chuoi khong rong")

    def _luu_hinh(self, fig: Figure, duong_dan_ra: Path) -> Path:
        """Ghi doi tuong Figure ra tep PNG theo DPI da cau hinh.

        Tham so:
            fig: doi tuong Figure cua Matplotlib can luu.
            duong_dan_ra: duong dan tep .png dich.

        Tra ve:
            Duong dan tep anh da duoc ghi ra dia.

        Ngoai le:
            GhiTepError: khi thu muc cha khong hop le hoac xay ra loi ghi tep.
        """
        thu_muc = duong_dan_ra.parent
        if thu_muc.exists() and not thu_muc.is_dir():
            raise GhiTepError(f"Duong dan dau ra khong phai thu muc: {thu_muc}")
        try:
            thu_muc.mkdir(parents=True, exist_ok=True)
            fig.savefig(duong_dan_ra, dpi=self.dpi, bbox_inches="tight")
        except OSError as exc:
            raise GhiTepError(f"Khong ghi duoc tep bieu do '{duong_dan_ra}': {exc}")
        logger.info("Da luu bieu do '%s' (%d dpi)", duong_dan_ra, self.dpi)
        return duong_dan_ra

    def _sap_xep_nhan(self, cot: str, gia_tri_hien_co: list[Any]) -> list[Any]:
        """Sap xep thu tu nhan truc theo bang_ma trong cau hinh hoac gia tri so.

        Tham so:
            cot: ten cot dang duoc bieu dien tren truc.
            gia_tri_hien_co: danh sach cac nhan xuat hien trong bang xoay.

        Tra ve:
            Danh sach nhan da duoc sap xep theo thu tu chuan, theo so hoac chuoi.

        Ngoai le:
            CauHinhError: khi thieu khoa `chuan_hoa_danh_muc.bang_ma` trong cau hinh.
        """
        bang_ma = self._cau_hinh["chuan_hoa_danh_muc.bang_ma"]
        if cot in bang_ma and isinstance(bang_ma[cot], dict):
            thu_tu_chuan = list(bang_ma[cot].values())
            da_chon = [nhan for nhan in thu_tu_chuan if nhan in gia_tri_hien_co]
            bo_sung = [nhan for nhan in gia_tri_hien_co if nhan not in da_chon]
            return da_chon + sorted(bo_sung, key=str)

        try:
            return sorted(gia_tri_hien_co, key=float)
        except (TypeError, ValueError):
            return sorted(gia_tri_hien_co, key=str)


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
        GiaTriCotKhongHopLeError: khi cot muc do chua duoc chuan hoa nhan.
        GhiTepError: khi khong tao duoc thu muc hoac khong ghi duoc tep hinh.
    """
    cau_hinh = CauHinh.mac_dinh()
    bo_ve = VeBieuDo(cau_hinh, TongHop(cau_hinh))
    return bo_ve.ve_tat_ca(df, thu_muc_ra)
