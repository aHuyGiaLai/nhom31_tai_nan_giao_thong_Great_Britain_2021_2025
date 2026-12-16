"""Kiem thu bo nap voi du lieu mau, khong can mang hay data/raw."""

import sys
import yaml
import pytest
import shutil
import logging
import pandas as pd
from pathlib import Path
from pandas.testing import assert_frame_equal


THU_MUC_GOC = Path(__file__).resolve().parents[1]
DU_LIEU_MAU = Path(__file__).resolve().parent / "du_lieu_mau" / "nap"
sys.path.insert(0, str(THU_MUC_GOC / "src"))

from tai_nan_gb.nap import nap_du_lieu
from tai_nan_gb.cau_hinh import CauHinh
from tai_nan_gb.lop_co_so import BangRongError, NapDuLieuError, ThieuCotError


@pytest.fixture
def thu_muc_csv(tmp_path: Path) -> Path:
    for tep in DU_LIEU_MAU.glob("*.csv"):
        shutil.copyfile(tep, tmp_path / tep.name)
    return tmp_path


def test_nap_du_lieu_ghep_csv(thu_muc_csv: Path) -> None:
    truoc = {tep.name: tep.read_bytes() for tep in thu_muc_csv.iterdir()}

    bang = nap_du_lieu(str(thu_muc_csv))

    assert len(bang) == 4
    assert bang["collision_index"].dropna().tolist() == ["001", "001", "002"]
    assert bang["road_type"].iloc[:2].tolist() == [3, 3]
    assert bang["road_type"].iloc[2:].isna().all()
    assert bang["collision_year"].tolist() == [2024, 2024, 2024, 2024]
    assert {tep.name: tep.read_bytes() for tep in thu_muc_csv.iterdir()} == truoc


def test_nap_du_lieu_ghi_log_khoa_khong_khop(
    thu_muc_csv: Path, caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.INFO, logger="tai_nan_gb.lop_co_so"):
        nap_du_lieu(thu_muc_csv)

    assert "chinh_vao=4, phu_vao=3, ra=4" in caplog.text
    assert "phu_thieu_khoa=1" in caplog.text
    assert "2 dong nguon chinh, 1 khoa nguon phu" in caplog.text


def test_nap_du_lieu_ghep_excel(
    thu_muc_csv: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    bang_csv = nap_du_lieu(thu_muc_csv)
    cau_hinh = yaml.safe_load((THU_MUC_GOC / "cau_hinh.yaml").read_text(encoding="utf-8"))
    for nguon in cau_hinh["nguon_du_lieu"]:
        tep_csv = thu_muc_csv / nguon["tep"]
        tep_xlsx = tep_csv.with_suffix(".xlsx")
        bang_nguon = pd.read_csv(tep_csv, dtype={"collision_index": "string"})
        bang_nguon.to_excel(tep_xlsx, index=False, engine="openpyxl")
        nguon.update(loai="xlsx", tep=tep_xlsx.name)
        tep_csv.unlink()

    monkeypatch.setattr(CauHinh, "mac_dinh", classmethod(lambda cls: cls(cau_hinh)))

    assert_frame_equal(nap_du_lieu(thu_muc_csv), bang_csv)


@pytest.mark.parametrize("ten_tep", ["collision.csv", "collision.xlsx"])
def test_nap_du_lieu_tu_choi_tep_le(tmp_path: Path, ten_tep: str) -> None:
    tep = tmp_path / ten_tep
    tep.touch()

    with pytest.raises(NapDuLieuError, match="thu muc") as loi:
        nap_du_lieu(tep)
    assert ten_tep in str(loi.value)


def test_nap_du_lieu_thieu_tep(thu_muc_csv: Path) -> None:
    (thu_muc_csv / "collision.csv").unlink()

    with pytest.raises(NapDuLieuError, match=r"collision\.csv"):
        nap_du_lieu(thu_muc_csv)


@pytest.mark.parametrize("noi_dung", ["", "collision_index,road_type\n"])
def test_nap_du_lieu_csv_rong(thu_muc_csv: Path, noi_dung: str) -> None:
    (thu_muc_csv / "collision.csv").write_text(noi_dung, encoding="utf-8")

    with pytest.raises(BangRongError, match=r"collision\.csv"):
        nap_du_lieu(thu_muc_csv)


def test_nap_du_lieu_thieu_cot_bat_buoc(thu_muc_csv: Path) -> None:
    tep = thu_muc_csv / "collision.csv"
    bang = pd.read_csv(tep, dtype={"collision_index": "string"})
    bang.drop(columns="road_type").to_csv(tep, index=False)

    with pytest.raises(ThieuCotError, match=r"collision\.csv.*road_type"):
        nap_du_lieu(thu_muc_csv)


def test_nap_du_lieu_csv_hong(thu_muc_csv: Path) -> None:
    tep = thu_muc_csv / "collision.csv"
    tep.write_text('collision_index,road_type\n"001,3\n', encoding="utf-8")

    with pytest.raises(NapDuLieuError, match=r"collision\.csv"):
        nap_du_lieu(thu_muc_csv)


def test_nap_du_lieu_khoa_nguon_phu_trung(thu_muc_csv: Path) -> None:
    tep = thu_muc_csv / "collision.csv"
    with tep.open("a", encoding="utf-8") as tep_phu:
        tep_phu.write("001,2024,01/01/2024,2,08:10,6,2\n")

    with pytest.raises(NapDuLieuError, match="collision_index"):
        nap_du_lieu(thu_muc_csv)
