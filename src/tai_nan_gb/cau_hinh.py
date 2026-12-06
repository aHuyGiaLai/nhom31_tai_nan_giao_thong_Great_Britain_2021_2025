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
            raise CauHinhError(f"Thao tac doc tep {duong_dan.name} loi")


    @property
    def seed(self) -> int:
        """Gia tri seed dung o moi cho co yeu to ngau nhien."""
        return self._du_lieu["seed"]


    def _kiem_tra(self) -> None:
        """Kiem tra du khoa cap ngoai va dung kieu."""
        for khoa, kieu in self.LUOC_DO.items():
            if khoa not in self._du_lieu:
                raise CauHinhError(f"cau_hinh.yaml: thieu khoa '{khoa}'")
            if not isinstance(self._du_lieu[khoa], kieu):
                raise CauHinhError(f"cau_hinh.yaml: '{khoa}' phai la {kieu.__name__}")
        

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