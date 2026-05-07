"""软件更新模块 - 对应原'软件更新模块.vi'和'执行更新.vi'"""
import os
import hashlib
import shutil
from typing import Optional


class SoftwareUpdater:
    """软件更新管理"""

    def __init__(self, current_version: str = "2.0.0"):
        self.current_version = current_version

    def check_for_updates(self, update_server: str = "") -> Optional[dict]:
        """检查更新

        Args:
            update_server: 更新服务器版本清单URL

        Returns:
            {"version": "2.1.0", "download_url": "...", "changelog": "..."} 或 None
        """
        import json
        import urllib.request
        import urllib.error

        server = update_server or "http://<更新服务器地址>/versions.json"
        try:
            with urllib.request.urlopen(server, timeout=10) as resp:
                manifest = json.load(resp)

            latest = manifest.get("latest", {})
            latest_version = latest.get("version", "")
            if latest_version and latest_version != self.current_version:
                return {
                    "version": latest_version,
                    "download_url": latest.get("download_url", ""),
                    "changelog": latest.get("changelog", ""),
                    "package_hash": latest.get("sha256", ""),
                }
            return None
        except Exception:
            return None

    def download_update(self, url: str, target_path: str) -> bool:
        """下载更新包"""
        try:
            import urllib.request
            urllib.request.urlretrieve(url, target_path)
            return True
        except Exception:
            return False

    def verify_update(self, filepath: str, expected_hash: str = "") -> bool:
        """验证更新包完整性"""
        if not os.path.exists(filepath):
            return False
        if expected_hash:
            with open(filepath, 'rb') as f:
                file_hash = hashlib.sha256(f.read()).hexdigest()
            return file_hash == expected_hash
        return True

    def apply_update(self, update_path: str, backup_dir: str = "backup") -> bool:
        """应用更新

        Args:
            update_path: 下载的更新包路径 (zip文件)
            backup_dir: 备份目录
        """
        import zipfile

        try:
            # 1. 备份当前版本文件
            os.makedirs(backup_dir, exist_ok=True)
            app_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(os.path.dirname(app_dir))
            backup_path = os.path.join(backup_dir, f"backup-{self.current_version}")
            os.makedirs(backup_path, exist_ok=True)

            # 备份 src/ 目录
            src_dir = os.path.join(project_root, "src")
            if os.path.exists(src_dir):
                backup_src = os.path.join(backup_path, "src")
                shutil.copytree(src_dir, backup_src, dirs_exist_ok=True)

            # 备份 main.py
            main_py = os.path.join(project_root, "main.py")
            if os.path.exists(main_py):
                shutil.copy2(main_py, backup_path)

            # 2. 解压更新包并覆盖
            with zipfile.ZipFile(update_path, 'r') as zf:
                zf.extractall(project_root)

            return True
        except Exception:
            return False
