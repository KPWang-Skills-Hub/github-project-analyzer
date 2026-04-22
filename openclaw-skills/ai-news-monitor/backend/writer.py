"""
backend/writer.py

写入器 — v10 的 main.py 导入这个模块来写数据库

用法（v10 main.py）：
    import sys
    sys.path.insert(0, "/path/to/ai-news-monitor")  # 注意：加到 ai-news-monitor 这一层
    from backend.writer import MonitorDB

    db = MonitorDB()
    run_id = db.start_run("20260410")
    db.write_raw_news(run_id, "huxiu", items)
    db.write_step(run_id, "keyword_filter", before=33, after=25, removed=removed_items)
    db.finish_run(run_id, status="success", total_output=24)
"""
import json
import time
import os
import sys as _sys
from datetime import datetime
from typing import List, Callable

# 确保能以 package 方式导入
_self_dir = os.path.dirname(os.path.abspath(__file__))
_monitor_root = os.path.dirname(_self_dir)  # ai-news-monitor
if _monitor_root not in _sys.path:
    _sys.path.insert(0, _monitor_root)

from backend.database import get_engine
from backend.models import DailyRun, RawNews, InterceptorStep, RemovedItem
from sqlmodel import Session


class MonitorDB:
    """监控数据库写入器"""

    def __init__(self, db_path: str = None):
        if db_path:
            os.environ["MONITOR_DB_PATH"] = db_path
        self.engine = get_engine()

    def start_run(self, date: str) -> int:
        """开始一次任务，每次调用都创建新记录，返回 run_id"""
        started_at = datetime.now().isoformat()
        with Session(self.engine) as session:
            run = DailyRun(date=date, started_at=started_at, status="running")
            session.add(run)
            session.commit()
            session.refresh(run)
            return run.id

    def finish_run(self, run_id: int, status: str = "success",
                   total_output: int = 0, total_collected: int = 0,
                   error_message: str = None):
        """结束任务"""
        finished_at = datetime.now().isoformat()
        with Session(self.engine) as session:
            run = session.get(DailyRun, run_id)
            if run:
                try:
                    start = datetime.fromisoformat(run.started_at)
                    duration = (datetime.now() - start).total_seconds()
                except Exception:
                    duration = 0.0
                run.status = status
                run.finished_at = finished_at
                run.duration_seconds = duration
                run.total_collected = total_collected
                run.total_output = total_output
                if error_message:
                    run.error_message = error_message
                session.commit()

    def write_raw_news(self, run_id: int, source: str, items: List):
        """写入原始采集数据"""
        collected_at = datetime.now().isoformat()
        with Session(self.engine) as session:
            for item in items:
                raw = RawNews(
                    run_id=run_id,
                    source=source,
                    title=getattr(item, "title", ""),
                    link=getattr(item, "link", ""),
                    time_ago=getattr(item, "time_ago", ""),
                    desc=getattr(item, "desc", ""),
                    raw_extra=json.dumps(getattr(item, "extra", {}), ensure_ascii=False),
                    collected_at=collected_at,
                    filtered_by=None,
                    llm_description=getattr(item, "llm_description", "")
                )
                session.add(raw)
            session.commit()

    def upsert_llm_description(self, run_id: int, items: List):
        """upsert LLM生成的中文介绍（按 run_id+source+title 匹配，已存在则更新）"""
        with Session(self.engine) as session:
            for item in items:
                title = getattr(item, "title", "") or ""
                llm_desc = getattr(item, "llm_description", "") or ""
                # 查找已存在的记录
                existing = session.query(RawNews).filter(
                    RawNews.run_id == run_id,
                    RawNews.source == "github",
                    RawNews.title == title
                ).first()
                if existing:
                    existing.llm_description = llm_desc
                else:
                    # 不存在则插入（兜底）
                    raw = RawNews(
                        run_id=run_id,
                        source="github",
                        title=title,
                        link=getattr(item, "link", ""),
                        time_ago=getattr(item, "time_ago", ""),
                        desc=getattr(item, "desc", ""),
                        raw_extra=json.dumps(getattr(item, "extra", {}), ensure_ascii=False),
                        collected_at=datetime.now().isoformat(),
                        filtered_by=None,
                        llm_description=llm_desc
                    )
                    session.add(raw)
            session.commit()

    def write_step(self, run_id: int, step_name: str,
                   before: int, after: int,
                   removed: List = None,
                   reason_fn: Callable = None):
        """写入拦截器步骤"""
        removed_titles_json = json.dumps(
            [getattr(r, "title", str(r)) for r in (removed or [])],
            ensure_ascii=False
        )

        with Session(self.engine) as session:
            step = InterceptorStep(
                run_id=run_id,
                step=step_name,
                input_count=before,
                output_count=after,
                removed_items=removed_titles_json
            )
            session.add(step)
            session.flush()

            if removed:
                for item in removed:
                    title = getattr(item, "title", str(item))
                    src = getattr(item, "source", "")
                    cat = getattr(item, "category", "")
                    reason = reason_fn(item) if reason_fn else ""

                    detail = RemovedItem(
                        step_id=step.id,
                        title=title,
                        source=src,
                        reason=reason,
                        reason_detail=reason,
                        category=cat
                    )
                    session.add(detail)

                # 标记 raw_news 中被过滤的新闻
                removed_titles = [getattr(r, "title", str(r)) for r in removed]
                raw_items = session.query(RawNews).filter(
                    RawNews.run_id == run_id,
                    RawNews.title.in_(removed_titles),
                    RawNews.filtered_by == None
                ).all()
                for raw in raw_items:
                    raw.filtered_by = step_name

            session.commit()
