"""配置管理模块"""
import os
import configparser
from pathlib import Path

DEFAULT_CONFIG_PATH = Path(__file__).parent.parent / 'config' / 'database.ini'


def load_config(config_path: str = None) -> dict:
    """加载数据库配置"""
    path = config_path or os.environ.get('DB_CONFIG', str(DEFAULT_CONFIG_PATH))

    if not os.path.exists(path):
        raise FileNotFoundError(f"配置文件不存在: {path}")

    parser = configparser.ConfigParser()
    parser.read(path)

    if 'postgresql' not in parser:
        raise ValueError("配置文件缺少 [postgresql] 区段")

    section = parser['postgresql']
    return {
        'host': section.get('host', 'localhost'),
        'port': section.getint('port', 5432),
        'database': section.get('database', 'thermoprop'),
        'user': section.get('user', 'postgres'),
        'password': section.get('password', ''),
    }
