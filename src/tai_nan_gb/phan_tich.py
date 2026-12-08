class TongHop:
    """Tong hop so lieu tai nan giao thong theo cac nhom cot chi dinh."""
    
    def __init__(self, cau_hinh):
        """Khoi tao doi tuong tong hop voi cau hinh du an."""
        pass
    
    def __len__(self):
        """Tra ve so dong (so nhom) cua bang ket qua tong hop."""
        pass
    
    def _kiem_tra_cot(self, df, theo):
        """Kiem tra bang rong, thieu cot hoac cot toan gia tri thieu."""
        pass
        
    def chay(self, df, theo):
        """Nhom du lieu va tinh toan thong ke mo ta."""
        pass 
    
    
class TraLoiCauHoi:
    """Doc va tra loi cac cau hoi tu cau hinh thong qua TongHop."""
    
    def __init__(self, cau_hinh, tong_hop_obj):
        """Khoi tao doi tuong tra loi cau hoi."""
        pass
    
    def _tra_loi_mot(self, df, cau_hoi):
        """Xu ly mot muc trong cau_hinh['cau_hoi']."""
        pass
    
    def chay(self, df):
        """Tra loi toan bo danh sach cau hoi khai bao trong cau_hinh.yaml."""
        pass 
    
def tong_hop(df, theo):
    """Tong hop so lieu theo cac cot duoc chi dinh."""        
    pass 
    
def tra_loi_cau_hoi(df):
    """Tra loi cac cau hoi phan tich tu du lieu da lam sach."""
    pass
    