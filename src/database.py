# -*- coding: utf-8 -*-
"""
数据库连接模块 (Database Module)

提供数据库连接管理和基础查询功能。
"""
import os
import sys
from typing import Optional, List, Dict, Any, Tuple
from contextlib import contextmanager
import configparser

try:
    import psycopg2
    from psycopg2 import pool
except ImportError:
    print("ERROR: psycopg2 未安装。请运行: pip install psycopg2-binary")
    sys.exit(1)


class Database:
    """数据库管理类（单例）"""

    _instance: Optional['Database'] = None
    _connection_pool = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._connection_pool is None:
            self._init_pool()

    def _init_pool(self):
        """初始化连接池"""
        config = self._load_config()
        try:
            self._connection_pool = pool.SimpleConnectionPool(
                minconn=1,
                maxconn=10,
                host=config['host'],
                port=config['port'],
                database=config['database'],
                user=config['user'],
                password=config['password'],
            )
        except psycopg2.Error as e:
            print(f"ERROR: 无法连接到数据库: {e}")
            sys.exit(1)

    def _load_config(self) -> dict:
        """加载配置"""
        config_path = os.environ.get('DB_CONFIG')
        if config_path and os.path.exists(config_path):
            parser = configparser.ConfigParser()
            parser.read(config_path)
            section = parser['postgresql']
            return {
                'host': section.get('host', 'localhost'),
                'port': section.getint('port', 5432),
                'database': section.get('database', 'thermoprop'),
                'user': section.get('user', 'postgres'),
                'password': section.get('password', ''),
            }

        # 环境变量或默认值
        return {
            'host': os.environ.get('PGHOST', 'localhost'),
            'port': int(os.environ.get('PGPORT', 5432)),
            'database': os.environ.get('PGDATABASE', 'thermoprop'),
            'user': os.environ.get('PGUSER', 'postgres'),
            'password': os.environ.get('PGPASSWORD', ''),
        }

    @contextmanager
    def get_connection(self):
        """获取数据库连接的上下文管理器"""
        conn = self._connection_pool.getconn()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self._connection_pool.putconn(conn)

    @contextmanager
    def get_cursor(self, cursor_factory=None):
        """获取游标的上下文管理器"""
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=cursor_factory)
            try:
                yield cursor
            finally:
                cursor.close()

    def execute(self, query: str, params: tuple = None) -> None:
        """执行 SQL（用于 INSERT/UPDATE/DELETE）"""
        with self.get_cursor() as cursor:
            cursor.execute(query, params)

    def fetch_one(self, query: str, params: tuple = None) -> Optional[tuple]:
        """查询单行"""
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchone()

    def fetch_all(self, query: str, params: tuple = None) -> List[tuple]:
        """查询所有行"""
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            return cursor.fetchall()

    def fetch_dict(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """查询并返回字典列表"""
        with self.get_cursor() as cursor:
            cursor.execute(query, params)
            columns = [desc[0] for desc in cursor.description]
            return [dict(zip(columns, row)) for row in cursor.fetchall()]

    def close(self):
        """关闭所有连接"""
        if self._connection_pool:
            self._connection_pool.closeall()


# ==================== 便捷函数 ====================

_db_instance: Optional[Database] = None


def get_db() -> Database:
    """获取数据库单例"""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance


def init_schema(schema_path: str = None) -> None:
    """初始化数据库 schema"""
    if schema_path is None:
        import pathlib
        schema_path = pathlib.Path(__file__).parent.parent / 'db' / 'schema.sql'

    with open(schema_path, 'r', encoding='utf-8') as f:
        sql = f.read()

    db = get_db()
    with db.get_cursor() as cursor:
        cursor.execute(sql)
    print("✓ Schema 初始化完成")


def seed_property_definitions(seed_path: str = None) -> None:
    """预置物性定义"""
    if seed_path is None:
        import pathlib
        seed_path = pathlib.Path(__file__).parent.parent / 'db' / 'seed_property_definitions.sql'

    with open(seed_path, 'r', encoding='utf-8') as f:
        sql = f.read()

    db = get_db()
    with db.get_cursor() as cursor:
        cursor.execute(sql)
    print("✓ 物性定义预置完成")


if __name__ == '__main__':
    # 测试连接
    db = get_db()
    result = db.fetch_one("SELECT version()")
    print(f"Connected: {result[0]}")
