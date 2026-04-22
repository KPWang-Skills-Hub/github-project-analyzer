"""
backend/database.py

数据库连接基础 — 读写共用
"""
import os
from sqlmodel import Session, create_engine, SQLModel

# 数据库路径从环境变量读取，默认为 ~/.openclaw/data/ai-news-monitor/monitor.db
DB_PATH = os.environ.get(
    "MONITOR_DB_PATH",
    os.path.join(os.path.expanduser("~"), ".openclaw", "data", "ai-news-monitor", "monitor.db")
)


def get_engine():
    """获取数据库引擎"""
    # 确保目录存在
    db_dir = os.path.dirname(DB_PATH)
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
    # 自动建表（如果不存在）
    SQLModel.metadata.create_all(engine)
    return engine
