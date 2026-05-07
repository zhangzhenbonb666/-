"""加解密工具 - 对应原'加解密.vi'"""
from cryptography.fernet import Fernet


class Encryption:
    """数据加解密"""

    def __init__(self, key: bytes = None):
        if key is None:
            key = Fernet.generate_key()
        self.key = key
        self._fernet = Fernet(key)

    def encrypt(self, data: str) -> bytes:
        """加密字符串"""
        return self._fernet.encrypt(data.encode('utf-8'))

    def decrypt(self, encrypted: bytes) -> str:
        """解密为字符串"""
        return self._fernet.decrypt(encrypted).decode('utf-8')

    def encrypt_file(self, input_path: str, output_path: str):
        """加密文件"""
        with open(input_path, 'rb') as f:
            data = f.read()
        encrypted = self._fernet.encrypt(data)
        with open(output_path, 'wb') as f:
            f.write(encrypted)

    def decrypt_file(self, input_path: str, output_path: str):
        """解密文件"""
        with open(input_path, 'rb') as f:
            encrypted = f.read()
        data = self._fernet.decrypt(encrypted)
        with open(output_path, 'wb') as f:
            f.write(data)

    @staticmethod
    def generate_key() -> bytes:
        """生成新的加密密钥"""
        return Fernet.generate_key()
