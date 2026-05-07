"""产品控制器层"""
from src.products.base_product import BaseProduct
from src.products.xw_product import XWProduct
from src.products.xw_group_star_product import XWGroupStarProduct
from src.products.fgw_low_product import FGWLowProduct
from src.products.fgw_high_product import FGWHighProduct
from src.products.xxjh_product import XXJHProduct
from src.products.xw1t1_product import XW1T1Product

PRODUCT_CLASS_MAP = {
    "XW": XWProduct,
    "XW组网星": XWGroupStarProduct,
    "FGW低轨": FGWLowProduct,
    "FGW高轨": FGWHighProduct,
    "XXJH": XXJHProduct,
    "XW1拖1": XW1T1Product,
}


def create_product(product_type: str, serial_port: str, baudrate: int = 115200) -> BaseProduct:
    """工厂方法: 创建产品控制器实例"""
    cls = PRODUCT_CLASS_MAP.get(product_type)
    if cls is None:
        raise ValueError(f"未知产品型号: {product_type}")
    return cls(serial_port=serial_port, baudrate=baudrate)
