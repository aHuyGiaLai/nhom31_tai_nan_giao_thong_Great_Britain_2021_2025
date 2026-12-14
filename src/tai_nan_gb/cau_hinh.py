from __future__ import annotations
import yaml
import copy
from typing import Any
from pathlib import Path
from .lop_co_so import CauHinhError


class CauHinh:
    """Doc va cung cap cau hinh da kiem tra cho cac buoc xu ly du lieu.

    Tham so:
        du_lieu: tu dien cau hinh da doc tu YAML.
    Tra ve:
        Doi tuong CauHinh cho phep tra cuu tham so theo duong dan khoa.
    Ngoai le:
        CauHinhError: cau hinh thieu khoa bat buoc hoac co gia tri sai kieu.
    """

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

        Tham so:
            du_lieu: tu dien cau hinh da doc tu YAML.
        Tra ve:
            Khong co.
        Ngoai le:
            CauHinhError: cau hinh thieu khoa bat buoc hoac co gia tri sai kieu.
        """
        self._du_lieu = du_lieu
        self._kiem_tra()


    @classmethod
    def mac_dinh(cls) -> CauHinh:
        """Doc cau_hinh.yaml tu thu muc goc cua du an.

        Tham so:
            Khong co.
        Tra ve:
            Doi tuong CauHinh tu tep mac dinh.
        Ngoai le:
            CauHinhError: tep khong doc duoc hoac noi dung khong hop le.
        """
        root = Path(__file__).resolve().parents[2]
        return cls.tu_tep(root / "cau_hinh.yaml")


    @classmethod
    def tu_tep(cls, duong_dan: Path) -> CauHinh:
        """Doc YAML UTF-8 va kiem tra noi dung cau hinh.

        Tham so:
            duong_dan: duong dan den tep YAML.
        Tra ve:
            Doi tuong CauHinh da qua kiem tra.
        Ngoai le:
            CauHinhError: tep khong doc duoc, YAML sai cu phap hoac cau hinh khong hop le.
        """
        try:
            with duong_dan.open(encoding="utf-8") as tep:
                return cls(yaml.safe_load(tep))
        except (OSError, UnicodeError, yaml.YAMLError, CauHinhError) as loi:
            raise CauHinhError(f"Tep {duong_dan.name}: {loi}") from loi


    @property
    def seed(self) -> int:
        """Lay seed de lap lai cac thao tac ngau nhien.

        Tham so:
            Khong co.
        Tra ve:
            Gia tri seed da khai bao trong cau hinh.
        Ngoai le:
            Khong co.
        """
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
        

    def cot_can_doc(self, tep: Path, ten_nguon: str | None = None) -> set[str]:
        """Lay cac cot bat buoc va khoa ghep cho tep du lieu.

        Tham so:
            tep: tep can xac dinh luoc do theo ten.
            ten_nguon: ten nguon da biet, hoac None de tra theo ten tep.
        Tra ve:
            Tap cot cua nguon va khoa ghep. Tep khong khop ten nguon dung tap cot cua ca hai.
        Ngoai le:
            CauHinhError: ten tep mo ho hoac nguon chua khai bao cot.
        """
        cot_bat_buoc = self["cot_bat_buoc"]
        if ten_nguon is None:
            ten_khop = [
                nguon["ten"]
                for nguon in self["nguon_du_lieu"]
                if Path(nguon["tep"]).name.lower() == tep.name.lower()
            ]
            if len(ten_khop) > 1:
                raise CauHinhError(f"Nhieu nguon cung ten tep {tep.name}.")
            ten_nguon = ten_khop[0] if ten_khop else None

        khoa = set(self["ghep.khoa"])
        if ten_nguon is None:
            return khoa.union(*cot_bat_buoc.values())
        if ten_nguon not in cot_bat_buoc:
            raise CauHinhError(f"Tep {tep}: chua khai bao cot bat buoc cho nguon {ten_nguon}.")
        return khoa.union(cot_bat_buoc[ten_nguon])

    def nguon_ghep(
        self, loai: str = "csv",
    ) -> tuple[dict[str, Any], dict[str, str], dict[str, str]]:
        """Lay cau hinh ghep cho thu muc hai tep cung dinh dang.

        Tham so:
            loai: dinh dang cua bo nap, vi du csv hoac xlsx.
        Tra ve:
            Quy tac ghep, khai bao nguon chinh va khai bao nguon phu.
        Ngoai le:
            CauHinhError: nguon hoac quy tac ghep khong hop le.
        """
        ghep, nguon = self["ghep"], self["nguon_du_lieu"]
        try:
            if len(nguon) != 2 or any(n["loai"].lower() != loai for n in nguon):
                raise CauHinhError(f"Nap thu muc can dung hai nguon {loai} trong cau hinh.")

            theo_ten = {n["ten"]: n for n in nguon}
            if len(theo_ten) != 2:
                raise CauHinhError("Hai nguon phai co ten khac nhau.")
            for muc in ("nguon_chinh", "bo_cot_trung_o"):
                if ghep[muc] not in theo_ten:
                    raise CauHinhError(f"ghep.{muc} phai la ten mot nguon.")

            khoa = ghep["khoa"]
            if (
                not isinstance(khoa, list)
                or not khoa
                or any(not isinstance(c, str) or not c for c in khoa)
                or len(set(khoa)) != len(khoa)
            ):
                raise CauHinhError("ghep.khoa can it nhat mot ten cot va khong duoc lap.")

            tep_dau, tep_sau = (Path(n["tep"]) for n in nguon)
            for tep in (tep_dau, tep_sau):
                if tep.is_absolute() or ".." in tep.parts:
                    raise CauHinhError(f"Tep nguon phai nam trong thu muc dau vao: {tep}")
            if tep_dau == tep_sau:
                raise CauHinhError("Hai nguon khong duoc dung cung mot tep.")

            chinh = theo_ten.pop(ghep["nguon_chinh"])
            (phu,) = theo_ten.values()
            return ghep, chinh, phu
        except (KeyError, TypeError, AttributeError) as loi:
            raise CauHinhError(f"Cau hinh nguon/ghep khong hop le: {loi}") from loi

    def __getitem__(self, duong: str) -> Any:
        """Tra cuu gia tri cau hinh theo duong dan khoa.

        Tham so:
            duong: cac khoa cach nhau bang dau cham, vi du "ghep.khoa".
        Tra ve:
            Ban sao cua gia tri tai duong dan da cho.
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
        """Tao chuoi mo ta cau hinh.

        Tham so:
            Khong co.
        Tra ve:
            Chuoi chua ten lop va danh sach khoa cap ngoai.
        Ngoai le:
            Khong co.
        """
        return f"CauHinh(khoa={list(self._du_lieu)})"


if __name__ == "__main__":
    tep = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
    cau_hinh = CauHinh.tu_tep(tep)
    print(cau_hinh["nguong_lam_sach"])
    print(cau_hinh)
