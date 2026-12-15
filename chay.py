"""Diem vao dong lenh cua du an phan tich tai nan giao thong."""

from __future__ import annotations

import argparse
from collections.abc import Callable
import json
import logging
import os
from pathlib import Path
import platform
import re
import sys
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd
    from tai_nan_gb.cau_hinh import CauHinh
    from tai_nan_gb.nap import NapCSV


logger = logging.getLogger("chay")


def _lay_duong_dan(cau_hinh: CauHinh, thu_muc_goc: Path) -> dict[str, Path]:
    """Lay duong dan tu cau hinh va bao ve thu muc du lieu tho.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc tu tep YAML.
        thu_muc_goc: thu muc goc dung de tinh duong dan tuong doi.
    Tra ve:
        Tu dien anh xa ten muc cau hinh voi duong dan tuyet doi.
    """
    from tai_nan_gb.lop_co_so import CauHinhError

    duong_dan = {}
    for ten in ("raw", "interim", "processed", "bang", "hinh", "tom_tat", "nhat_ky"):
        gia_tri = cau_hinh[f"duong_dan.{ten}"]
        if not isinstance(gia_tri, str) or not gia_tri.strip():
            raise CauHinhError(f"duong_dan.{ten} phai la duong dan khong rong.")
        duong_dan[ten] = (thu_muc_goc / gia_tri).resolve()

    thu_muc_tho = (thu_muc_goc / "data" / "raw").resolve()
    for ten, dich in duong_dan.items():
        if ten != "raw" and (
            dich.is_relative_to(duong_dan["raw"]) or dich.is_relative_to(thu_muc_tho)
        ):
            raise CauHinhError(f"duong_dan.{ten} phai nam ngoai thu muc du lieu tho.")
    return duong_dan


def _ghi_tep_nguyen_tu(tep: Path, ham_ghi: Callable[[Path], object]) -> None:
    """Thay tep dich sau khi ham ghi da ghi xong tep tam.

    Tham so:
        tep: duong dan tep dich.
        ham_ghi: ham nhan duong dan tep tam va ghi xong noi dung truoc khi tra ve.
    Tra ve:
        None.
    """
    tep.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=tep.parent) as thu_muc_tam:
        tep_tam = Path(thu_muc_tam) / tep.name
        ham_ghi(tep_tam)
        tep_tam.replace(tep)


def _ghi_csv(bang: pd.DataFrame, tep: Path) -> None:
    """Ghi bang CSV, chi thay tep dich sau khi ghi xong.

    Tham so:
        bang: bang du lieu can xuat ra CSV.
        tep: duong dan tep CSV dich.
    Tra ve:
        None.
    """
    _ghi_tep_nguyen_tu(
        tep, lambda tep_tam: bang.to_csv(tep_tam, index=False, encoding="utf-8"),
    )
    logger.info("Da luu %d dong vao %s", len(bang), tep)


def _doc_bang_truoc(bo_nap: NapCSV, tep: Path, giai_doan_truoc: str) -> pd.DataFrame:
    """Doc mot tep CSV da luu qua nhanh doc tep cua NapCSV.

    Tham so:
        bo_nap: bo nap CSV da nhan cau hinh cua lan chay.
        tep: duong dan tep CSV can doc.
        giai_doan_truoc: ten giai doan tao tep, dung trong thong bao khi thieu tep.
    Tra ve:
        DataFrame doc tu tep CSV.
    """
    from tai_nan_gb.lop_co_so import NapDuLieuError

    if not tep.is_file():
        raise NapDuLieuError(f"Thieu tep {tep}. Hay chay --giai-doan {giai_doan_truoc} truoc.")
    return bo_nap.nap(tep)


def _nap(bo_nap: NapCSV, thu_muc_raw: Path, tep_da_ghep: Path) -> pd.DataFrame:
    """Nap va luu bang da ghep tu thu muc du lieu tho.

    Tham so:
        bo_nap: bo nap CSV da nhan cau hinh nguon du lieu va khoa ghep.
        thu_muc_raw: thu muc chua cac tep du lieu tho.
        tep_da_ghep: duong dan CSV dung de luu bang da ghep.
    Tra ve:
        DataFrame ket qua sau khi ghep hai nguon.
    """
    from tai_nan_gb.lop_co_so import NapDuLieuError

    if not thu_muc_raw.is_dir():
        raise NapDuLieuError(f"Thieu thu muc du lieu tho {thu_muc_raw}.")
    bang_tho = bo_nap.nap(thu_muc_raw)
    _ghi_csv(bang_tho, tep_da_ghep)
    print("[xong] nap", flush=True)
    return bang_tho


def _lam_sach(
    cau_hinh: CauHinh, bang_tho: pd.DataFrame, tep_da_sach: Path,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Lam sach bang da ghep va luu bang sach ra CSV.

    Tham so:
        cau_hinh: doi tuong cau hinh chua cac quy tac lam sach.
        bang_tho: bang du lieu da ghep truoc khi lam sach.
        tep_da_sach: duong dan CSV dung de luu bang sach.
    Tra ve:
        DataFrame sach va tu dien thong ke cac thao tac lam sach.
    """
    from tai_nan_gb.lam_sach import BoLamSachTaiNan, BoThongKeLamSach

    bang_sach = BoLamSachTaiNan(cau_hinh).lam_sach(bang_tho)
    thong_ke = BoThongKeLamSach().thong_ke(bang_tho, bang_sach)
    _ghi_csv(bang_sach, tep_da_sach)
    print("[xong] lam-sach", flush=True)
    return bang_sach, thong_ke


def _phan_tich(
    cau_hinh: CauHinh, bang_sach: pd.DataFrame, thu_muc_bang: Path,
) -> tuple[dict[str, object], list[Path]]:
    """Dung cung bang tong hop de tra loi cau hoi va xuat CSV.

    Tham so:
        cau_hinh: doi tuong cau hinh chua danh sach cau hoi va cac chi so phan tich.
        bang_sach: bang du lieu da lam sach.
        thu_muc_bang: thu muc dich de luu cac bang tong hop.
    Tra ve:
        Tu dien cau tra loi va danh sach duong dan cac tep CSV.
    """
    from tai_nan_gb.phan_tich import TongHop, TraLoiCauHoi

    logger.info("Bat dau phan tich: vao=%d dong", len(bang_sach))
    bo_tra_loi = TraLoiCauHoi(cau_hinh, TongHop(cau_hinh))
    ket_qua, cac_bang = bo_tra_loi.chay_kem_bang(bang_sach)
    tep_bang = []
    for so_thu_tu, (theo, bang) in enumerate(cac_bang.items(), start=1):
        ten_nhom = re.sub(r"[^a-zA-Z0-9_]+", "_", "_".join(theo))
        tep = thu_muc_bang / f"b{so_thu_tu}_tong_hop_{ten_nhom}.csv"
        _ghi_csv(bang, tep)
        tep_bang.append(tep)
        so_dong_loai = int(bang_sach[list(theo)].isna().any(axis=1).sum())
        logger.info(
            "Nhom theo %s: vao=%d, ra=%d nhom, loai=%d dong (thieu gia tri cot nhom)",
            ", ".join(theo), len(bang_sach), len(bang), so_dong_loai,
        )
    logger.info("Xong phan tich: %d bang, %d cau tra loi", len(tep_bang), len(ket_qua))
    print("[xong] phan-tich", flush=True)
    return ket_qua, tep_bang


def _bieu_do(cau_hinh: CauHinh, bang_sach: pd.DataFrame, thu_muc_hinh: Path) -> list[Path]:
    """Ve cac bieu do trong cau hinh va luu duoi dang PNG.

    Tham so:
        cau_hinh: doi tuong cau hinh chua danh sach va tham so bieu do.
        bang_sach: bang du lieu da lam sach.
        thu_muc_hinh: thu muc dich de luu cac tep PNG.
    Tra ve:
        Danh sach duong dan cac tep PNG da luu.
    """
    from tai_nan_gb.bieu_do import VeBieuDo
    from tai_nan_gb.lop_co_so import CauHinhError

    thu_muc_hinh = thu_muc_hinh.resolve()
    bo_ve = VeBieuDo(cau_hinh)
    for muc in bo_ve.danh_sach_bieu_do:
        ten_tep = f"{muc['ten']}.png"
        if Path(ten_tep).name != ten_tep:
            raise CauHinhError(f"Ten bieu do phai la ten tep: {muc['ten']}")
        tep = thu_muc_hinh / ten_tep
        if not tep.resolve().is_relative_to(thu_muc_hinh):
            raise CauHinhError(f"Tep bieu do phai nam trong thu muc hinh: {tep}")

    logger.info("Du lieu dau vao cua buoc ve: %d dong", len(bang_sach))
    tep_hinh = bo_ve.ve_tat_ca(bang_sach, thu_muc_hinh)
    print("[xong] bieu-do", flush=True)
    return tep_hinh


def _duong_dan_tuong_doi(tep: Path, thu_muc_goc: Path) -> str:
    """Doi duong dan ve dang tuong doi de ghi vao JSON.

    Tham so:
        tep: duong dan tep can chuyen doi.
        thu_muc_goc: thu muc goc dung lam moc tinh duong dan.
    Tra ve:
        Chuoi duong dan tuong doi dung dau gach xuoi.
    """
    return Path(os.path.relpath(tep, thu_muc_goc)).as_posix()


def _ghi_tom_tat(
    cau_hinh: CauHinh, duong_dan: dict[str, Path], thu_muc_goc: Path,
    ket_qua_chay: dict[str, object],
) -> None:
    """Ket hop thong tin du an va ket qua cua bon giai doan thanh JSON.

    Tham so:
        cau_hinh: doi tuong cau hinh chua thong tin nhom va nguon du lieu.
        duong_dan: tu dien duong dan da kiem tra, gom thu muc raw va tep tom_tat.
        thu_muc_goc: thu muc goc dung de ghi duong dan nguon tuong doi.
        ket_qua_chay: thong ke, cau tra loi, duong dan dau ra va thoi gian chay.
    Tra ve:
        None.
    """
    tom_tat = {
        "nhom": cau_hinh["nhom"],
        "thanh_vien": cau_hinh["thanh_vien"],
        "cau_hoi": cau_hinh["cau_hoi_chinh"],
        "nguon_du_lieu": [
            {
                "ten": muc["ten"],
                "loai": muc["loai"],
                "duong_dan": _duong_dan_tuong_doi(duong_dan["raw"] / muc["tep"], thu_muc_goc),
            }
            for muc in cau_hinh["nguon_du_lieu"]
        ],
        **ket_qua_chay,
        "seed": cau_hinh.seed,
        "phien_ban_python": platform.python_version(),
    }
    tep = duong_dan["tom_tat"]
    noi_dung = json.dumps(tom_tat, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    _ghi_tep_nguyen_tu(
        tep, lambda tep_tam: tep_tam.write_text(noi_dung, encoding="utf-8", newline="\n"),
    )
    logger.info("Da luu tom tat vao %s", tep)


def main(argv: list[str] | None = None) -> int:
    """Chay giai doan duoc chon tu dong lenh.

    Tham so:
        argv: danh sach tham so. None de argparse doc tu dong lenh.
    Tra ve:
        Ma 0 khi thanh cong, ma 1 khi xu ly gap loi.
    Ngoai le:
        SystemExit: khi argparse hien tro giup (ma 0) hoac tham so khong hop le (ma 2).
    """
    parser = argparse.ArgumentParser(description="Phan tich tai nan giao thong Great Britain.")
    parser.add_argument(
        "--giai-doan",
        choices=("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"),
        default="tat-ca",
        help="Giai doan can chay, mac dinh la tat-ca.",
    )
    parser.add_argument(
        "--cau-hinh", type=Path, default=Path("cau_hinh.yaml"),
        help="Tep YAML. Duong dan tuyet doi dung truc tiep, tuong doi tinh tu thu muc goc.",
    )
    tham_so = parser.parse_args(argv)
    thu_muc_goc = Path(__file__).resolve().parent
    thu_muc_src = str(thu_muc_goc / "src")
    if thu_muc_src not in sys.path:
        sys.path.insert(0, thu_muc_src)

    bat_dau = perf_counter()
    giai_doan = "cau-hinh"
    da_mo_nhat_ky = False
    try:
        from tai_nan_gb.cau_hinh import CauHinh
        from tai_nan_gb.nap import NapCSV

        tep_cau_hinh = thu_muc_goc / tham_so.cau_hinh
        cau_hinh = CauHinh.tu_tep(tep_cau_hinh)
        duong_dan = _lay_duong_dan(cau_hinh, thu_muc_goc)

        tep_nhat_ky = duong_dan["nhat_ky"]
        tep_nhat_ky.parent.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(
            filename=tep_nhat_ky, filemode="w", encoding="utf-8", level=logging.INFO,
            format="%(asctime)s %(levelname)s %(name)s - %(message)s", force=True,
        )
        da_mo_nhat_ky = True
        logger.info("Bat dau chay %s voi %s", tham_so.giai_doan, tep_cau_hinh)

        che_do = tham_so.giai_doan
        tep_da_ghep = duong_dan["interim"] / "tai_nan_da_ghep.csv"
        tep_da_sach = duong_dan["processed"] / "tai_nan_da_lam_sach.csv"
        bo_nap = NapCSV(cau_hinh)
        giai_doan = che_do

        if che_do == "tat-ca":
            giai_doan = "nap"
            bang_tho = _nap(bo_nap, duong_dan["raw"], tep_da_ghep)

            giai_doan = "lam-sach"
            so_dong_tho = len(bang_tho)
            bang_sach, thong_ke = _lam_sach(cau_hinh, bang_tho, tep_da_sach)
            del bang_tho

            giai_doan = "phan-tich"
            ket_qua, tep_bang = _phan_tich(cau_hinh, bang_sach, duong_dan["bang"])

            giai_doan = "bieu-do"
            tep_hinh = _bieu_do(cau_hinh, bang_sach, duong_dan["hinh"])

            giai_doan = "tom-tat"
            ket_qua_chay = {
                "so_dong_tho": so_dong_tho,
                "so_dong_sach": len(bang_sach),
                "thong_ke_lam_sach": thong_ke,
                "ket_qua": ket_qua,
                "hinh": [_duong_dan_tuong_doi(tep, thu_muc_goc) for tep in tep_hinh],
                "bang": [_duong_dan_tuong_doi(tep, thu_muc_goc) for tep in tep_bang],
                "thoi_gian_chay_giay": round(perf_counter() - bat_dau, 2),
            }
            _ghi_tom_tat(cau_hinh, duong_dan, thu_muc_goc, ket_qua_chay)
        elif che_do == "nap":
            _nap(bo_nap, duong_dan["raw"], tep_da_ghep)
        elif che_do == "lam-sach":
            bang_tho = _doc_bang_truoc(bo_nap, tep_da_ghep, "nap")
            _lam_sach(cau_hinh, bang_tho, tep_da_sach)
        else:
            bang_sach = _doc_bang_truoc(bo_nap, tep_da_sach, "lam-sach")
            if che_do == "phan-tich":
                _phan_tich(cau_hinh, bang_sach, duong_dan["bang"])
            else:
                _bieu_do(cau_hinh, bang_sach, duong_dan["hinh"])

        logger.info("Hoan tat %s trong %.2f giay", che_do, perf_counter() - bat_dau)
        return 0
    except Exception as loi:
        thong_bao = f"Loi o buoc {giai_doan}: {loi}"
        if da_mo_nhat_ky:
            logger.error("%s", thong_bao)
        print(thong_bao, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
