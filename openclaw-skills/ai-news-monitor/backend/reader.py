"""
backend/reader.py

读取器 — FastAPI API 调用这个模块来查询数据库（只读不写）
"""
import math
from datetime import datetime
from typing import List, Optional, Tuple
from sqlmodel import Session, select

from .database import get_engine
from .models import DailyRun, RawNews, InterceptorStep, RemovedItem, ConfigSnapshot


class Reader:
    """数据库读取器（只读不写）"""

    def __init__(self):
        self.engine = get_engine()

    # -------------------------------------------------------------------------
    # DailyRun 查询
    # -------------------------------------------------------------------------
    def get_runs(self, days: int = 30, page: int = 1,
                 page_size: int = 20) -> Tuple[List[DailyRun], int]:
        """分页查询 run 列表"""
        with Session(self.engine) as session:
            total = session.query(DailyRun).count()
            offset = (page - 1) * page_size
            runs = session.query(DailyRun).order_by(
                DailyRun.date.desc()
            ).offset(offset).limit(page_size).all()
            return list(runs), total

    def get_run_by_date(self, date: str) -> Optional[DailyRun]:
        """按日期查询最新一条 run（兼容旧逻辑）"""
        with Session(self.engine) as session:
            return session.query(DailyRun).filter(
                DailyRun.date == date
            ).order_by(DailyRun.id.desc()).first()

    def get_runs_by_date(self, date: str) -> List[DailyRun]:
        """按日期查询所有 run（按 id 降序）"""
        with Session(self.engine) as session:
            return list(session.query(DailyRun).filter(
                DailyRun.date == date
            ).order_by(DailyRun.id.desc()).all())

    def get_run_by_id(self, run_id: int) -> Optional[DailyRun]:
        """按 run_id 查询单条"""
        with Session(self.engine) as session:
            return session.get(DailyRun, run_id)

    def get_run_with_steps_by_id(self, run_id: int) -> Optional[dict]:
        """按 run_id 获取 run 及所有关联数据"""
        with Session(self.engine) as session:
            run = session.get(DailyRun, run_id)
            if not run:
                return None

            steps = session.query(InterceptorStep).filter(
                InterceptorStep.run_id == run_id
            ).all()

            raw_news = session.query(RawNews).filter(
                RawNews.run_id == run_id
            ).all()

            steps_with_removed = []
            for step in steps:
                removed = session.query(RemovedItem).filter(
                    RemovedItem.step_id == step.id
                ).all()
                steps_with_removed.append({"step": step, "removed": list(removed)})

            return {
                "run": run,
                "steps": steps_with_removed,
                "raw_news": list(raw_news)
            }

    def get_run_with_steps(self, date: str) -> Optional[dict]:
        """获取 run 及所有关联数据"""
        with Session(self.engine) as session:
            run = session.query(DailyRun).filter(DailyRun.date == date).first()
            if not run:
                return None

            steps = session.query(InterceptorStep).filter(
                InterceptorStep.run_id == run.id
            ).all()

            raw_news = session.query(RawNews).filter(
                RawNews.run_id == run.id
            ).all()

            steps_with_removed = []
            for step in steps:
                removed = session.query(RemovedItem).filter(
                    RemovedItem.step_id == step.id
                ).all()
                steps_with_removed.append({"step": step, "removed": list(removed)})

            return {
                "run": run,
                "steps": steps_with_removed,
                "raw_news": list(raw_news)
            }

    def get_funnel_data(self, date: str) -> Optional[dict]:
        """获取漏斗图数据"""
        with Session(self.engine) as session:
            run = session.query(DailyRun).filter(DailyRun.date == date).first()
            if not run:
                return None

            steps = session.query(InterceptorStep).filter(
                InterceptorStep.run_id == run.id
            ).all()

            return {
                "run": run,
                "steps": [{
                    "step": s.step,
                    "input": s.input_count,
                    "output": s.output_count,
                    "removed": s.input_count - s.output_count,
                    "duration": s.duration_seconds
                } for s in steps]
            }

    # -------------------------------------------------------------------------
    # RawNews 查询
    # -------------------------------------------------------------------------
    def get_raw_news(self, run_id: int = None, date: str = None, source: str = None,
                     page: int = 1, page_size: int = 50) -> Tuple[List[RawNews], int]:
        """分页查询原始新闻"""
        with Session(self.engine) as session:
            query = session.query(RawNews)

            if run_id is not None:
                query = query.filter(RawNews.run_id == run_id)
            elif date:
                sub = select(DailyRun.id).where(DailyRun.date == date)
                query = query.filter(RawNews.run_id.in_(sub))

            if source:
                query = query.filter(RawNews.source == source)

            total = query.count()
            offset = (page - 1) * page_size
            items = query.order_by(RawNews.id.desc()).offset(offset).limit(page_size).all()
            return list(items), total

    # -------------------------------------------------------------------------
    # RemovedItem 查询
    # -------------------------------------------------------------------------
    def get_removed(self, run_id: int = None, date: str = None, step: str = None,
                    source: str = None, page: int = 1,
                    page_size: int = 50) -> Tuple[List[tuple], int]:
        """
        分页查询被过滤的新闻

        Returns:
            [(RemovedItem, step_name, date, run_id), ...]
        """
        with Session(self.engine) as session:
            query = session.query(RemovedItem, InterceptorStep, DailyRun).join(
                InterceptorStep, RemovedItem.step_id == InterceptorStep.id
            ).join(DailyRun, InterceptorStep.run_id == DailyRun.id)

            if run_id is not None:
                query = query.filter(InterceptorStep.run_id == run_id)
            elif date:
                query = query.filter(DailyRun.date == date)
            if step:
                query = query.filter(InterceptorStep.step == step)
            if source:
                query = query.filter(RemovedItem.source == source)

            total = query.count()
            offset = (page - 1) * page_size
            results = query.order_by(
                DailyRun.date.desc(), InterceptorStep.run_id.desc()
            ).offset(offset).limit(page_size).all()

            return [(r[0], r[1].step, r[2].date, r[1].run_id) for r in results], total

    # -------------------------------------------------------------------------
    # Config 查询
    # -------------------------------------------------------------------------
    def get_latest_config_snapshot(self) -> Optional[ConfigSnapshot]:
        """获取最新配置快照"""
        with Session(self.engine) as session:
            return session.query(ConfigSnapshot).order_by(
                ConfigSnapshot.id.desc()
            ).first()

    def get_config_history(self, limit: int = 30) -> List[ConfigSnapshot]:
        """获取配置变更历史"""
        with Session(self.engine) as session:
            return list(session.query(ConfigSnapshot).order_by(
                ConfigSnapshot.id.desc()
            ).limit(limit).all())

    def save_config_snapshot(self, date: str, config_json: str):
        """保存配置快照（写操作，供 API 调用）"""
        with Session(self.engine) as session:
            snapshot = ConfigSnapshot(
                date=date,
                config_json=config_json,
                created_at=datetime.now().isoformat()
            )
            session.add(snapshot)
            session.commit()
