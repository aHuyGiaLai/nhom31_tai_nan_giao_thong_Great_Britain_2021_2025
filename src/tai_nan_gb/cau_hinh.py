from __future__ import annotations
import yaml
import copy
from typing import Any
from pathlib import Path
from .lop_co_so import CauHinhError


class CauHinh:
    """Doc cau_hinh.yaml, kiem tra gia tri va tra tham so qua cac property."""

    LUOC_DO: dict[str, type] = {
        "nhom": str, "seed": int, "duong_dan": dict, "nguon_du_lieu": list,
        "ghep": dict, "kieu_cot": dict, "cot_bat_buoc": dict,
        "chuan_hoa_danh_muc": dict, "nguong_lam_sach": dict,
        "cau_hoi": list, "bieu_do": dict,
        "cot_thoi_gian": dict, "xu_ly_thieu": dict, "cot_dan_xuat": list,
        "dinh_dang_ngay": str, "dinh_dang_gio": str,
    }

    def __init__(self, du_lieu: dict[str, Any]) -> None:
        """Nhan noi dung yaml da doc va kiem tra theo LUOC_DO.

        Ngoai le:
            CauHinhError: khi thieu khoa cap ngoai hoac sai kieu.
        """
        self._du_lieu = du_lieu
        self._kiem_tra()


    @classmethod
    def mac_dinh(cls) -> CauHinh:
        """Doc cau hinh tu file cau_hinh.yaml tu thu muc root"""
        root = Path(__file__).resolve().parents[2]
        return cls.tu_tep(root / "cau_hinh.yaml")


    @classmethod
    def tu_tep(cls, duong_dan: Path) -> CauHinh:
        """Tao doi tuong CauHinh tu tep voi duong_dan"""
        if not duong_dan.is_file():
            raise CauHinhError(f"Tep {duong_dan.name} khong ton tai")

        if not duong_dan.name.endswith(".yaml"):
            raise CauHinhError(f"Tep cau hinh phai ket thuc voi .yaml")

        try:
            with open(duong_dan, "r", encoding="utf-8") as tep:
                du_lieu = CauHinh(yaml.safe_load(tep))

            return du_lieu
        except CauHinhError as e:
            raise CauHinhError(f"Tep {duong_dan.name}: {e}") from e


    @property
    def seed(self) -> int:
        """Gia tri seed dung o moi cho co yeu to ngau nhien."""
        return self._du_lieu["seed"]


    def _kiem_tra(self) -> None:
        """Kiem tra du khoa cap ngoai va dung kieu."""
        if not isinstance(self._du_lieu, dict):
            raise CauHinhError("Noi dung cau hinh phai la tu dien.")
        for khoa, kieu in self.LUOC_DO.items():
            if khoa not in self._du_lieu:
                raise CauHinhError(f"cau_hinh.yaml: thieu khoa '{khoa}'")
            if not isinstance(self._du_lieu[khoa], kieu):
                raise CauHinhError(f"cau_hinh.yaml: '{khoa}' phai la {kieu.__name__}")
        for duong in ["nguong_lam_sach.cot_tuoi", "nguong_lam_sach.cot_nam",
                      "cot_thoi_gian.ngay", "cot_thoi_gian.gio"]:
            gia_tri = self[duong]
            if not isinstance(gia_tri, str) or not gia_tri.strip():
                raise CauHinhError(f"{duong} phai la ten cot khong rong.")
        for duong in ["xu_ly_thieu.cot_loai_dong", "chuan_hoa_danh_muc.cot_ma_thieu"]:
            danh_sach = self[duong]
            if (not isinstance(danh_sach, list)
                    or any(not isinstance(c, str) or not c.strip() for c in danh_sach)):
                raise CauHinhError(f"{duong} phai la danh sach ten cot.")
        tuoi_min = self["nguong_lam_sach.tuoi_toi_thieu"]
        if type(tuoi_min) not in [int, float]:
            raise CauHinhError("nguong_lam_sach.tuoi_toi_thieu phai la so.")
        

    def __getitem__(self, duong: str) -> Any:
        """Tra tham so theo duong dan, vd cau_hinh["ghep.khoa"]. Tra ve ban sao.

        Ngoai le:
            CauHinhError: khi khong co khoa tren duong dan.
        """
        nut: Any = self._du_lieu
        for khoa in duong.split("."):
            if not isinstance(nut, dict) or khoa not in nut:
                raise CauHinhError(f"cau_hinh.yaml: thieu khoa '{duong}'")
            nut = nut[khoa]
        return copy.deepcopy(nut)


    def __repr__(self) -> str:
        return f"CauHinh(khoa={list(self._du_lieu)})"


if __name__ == "__main__":
    tep = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
    cau_hinh = CauHinh.tu_tep(tep)
    print(cau_hinh["nguong_lam_sach"])
    print(cau_hinh)
