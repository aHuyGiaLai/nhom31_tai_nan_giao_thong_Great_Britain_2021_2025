

class LoiNhom(Exception):
    """Loi ke thua tu lop Exception, la co so cua moi loi"""
    def __init__(self, thong_bao: str) -> None:
        super().__init__(thong_bao)
        self.thong_bao = thong_bao


class CauHinhError(LoiNhom):
    """Dung cho loi file yaml thieu / sai khoa"""


class NapDuLieuError(LoiNhom):
    """Dung cho loi tep khong doc duoc hoac dinh dang loi"""


class ThieuCotError(LoiNhom):
    """Dung cho loi cot khong co trong dataframe"""


class BangRongError(LoiNhom):
    """Dung cho loi bang khong co dong nao"""


class CotRongError(LoiNhom):
    """Dung cho loi cot chi toan gia tri null"""


class GhiTepError(LoiNhom):
    """Dung cho loi khong ghi tep vao thu_muc_ra duoc"""