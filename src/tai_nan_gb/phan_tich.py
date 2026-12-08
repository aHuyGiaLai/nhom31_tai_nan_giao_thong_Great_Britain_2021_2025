from typing import TYPE_CHECKING, Any
import pandas as pd

if TYPE_CHECKING:
    from .cau_hinh import CauHinh
    

class TongHop:
    """Tong hop so lieu tai nan giao thong theo cac nhom cot chi dinh."""
    
    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khoi tao doi tuong tong hop voi cau hinh du an.
        
        Tham so:
            cau_hinh: doi tuong cau hinh doc tu cau_hinh.yaml."""
        pass
    
    def __len__(self) -> int:
        """Tra ve so dong (so nhom) cua bang ket qua tong hop gan nhat."""
        pass
    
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
        pass
        
    def chay(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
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
        """
        pass 
    
    
class TraLoiCauHoi:
    """Doc va tra loi cac cau hoi tu cau hinh thong qua TongHop."""
    
    def __init__(self, cau_hinh: CauHinh, tong_hop_obj: TongHop) -> None:
        """Khoi tao doi tuong tra loi cau hoi.

        Tham so:
            cau_hinh: doi tuong cau hinh du an.
            tong_hop_obj: doi tuong TongHop dung de tinh bang thong ke.
        """
        pass
    
    def _tra_loi_mot(self, df: pd.DataFrame, cau_hoi: dict[str, Any]) -> object:
        """Xu ly mot muc trong cau_hinh['cau_hoi'].
        
        Tham so:
            df: bang du lieu da lam sach.
            cau_hoi: tu dien mo ta mot cau hoi (gom khoa theo, do).
        Tra ve:
            Mot chuoi hoac con so don le cho tep tom_tat.json.
        Ngoai le:
            BangRongError: khi bang sau tong hop khong co nhom nao.
            ThieuCotError: khi cot chi so 'do' khong ton tai sau tong hop."""
        pass
    
    def chay(self, df: pd.DataFrame) -> dict[str, object]:
        """Tra loi toan bo danh sach cau hoi khai bao trong cau_hinh.yaml.

        Tham so:
            df: bang du lieu da lam sach.
        Tra ve:
            Tu dien anh xa ten cau hoi voi ket qua don le (so hoac chuoi).
        Ngoai le:
            BangRongError: khi bang dau vao rong.
        """
        pass 
    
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
    pass 
    
def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cac cau hoi phan tich tu du lieu da lam sach.
    
    Tham so:
        df: bang du lieu da lam sach.
    Tra ve:
        Tu dien chua cac ket qua chinh dang so hoac chuoi.
    Ngoai le:
        BangRongError: khi bang du lieu dau vao rong."""
    pass
    