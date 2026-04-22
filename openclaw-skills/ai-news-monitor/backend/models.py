"""
backend/models.py

SQLModel 数据模型 — 所有表结构定义
读写共用，v10 和 monitor 后端都 import 这个文件
"""
from typing import Optional
from sqlmodel import SQLModel, Field


class DailyRun(SQLModel, table=True):
    """每日任务记录"""
    __tablename__ = "daily_runs"

    id: Optional[int] = Field(default=None, primary_key=True)
    date: str = Field(index=True, description="日期 20260410")
    started_at: str = Field(description="开始时间 ISO8601")
    finished_at: Optional[str] = Field(default=None, description="结束时间 ISO8601")
    status: str = Field(default="running", description="running / success / failed")
    duration_seconds: Optional[float] = Field(default=None, description="总耗时（秒）")
    total_collected: int = Field(default=0, description="HTML来源总采集数")
    total_output: int = Field(default=0, description="最终输出数")
    error_message: Optional[str] = Field(default=None, description="错误信息（如有）")


class RawNews(SQLModel, table=True):
    """各数据源原始采集数据快照"""
    __tablename__ = "raw_news"

    id: Optional[int] = Field(default=None, primary_key=True)
    run_id: int = Field(foreign_key="daily_runs.id", index=True, description="关联 run_id")
    source: str = Field(index=True, description="来源")
    title: str = Field(description="标题")
    link: str = Field(default="", description="原文链接")
    time_ago: str = Field(default="", description="相对时间")
    desc: str = Field(default="", description="列表页描述")
    raw_extra: str = Field(default="{}", description="原始 extra JSON")
    collected_at: str = Field(description="采集时间 ISO8601")
    filtered_by: Optional[str] = Field(default=None, description="被哪个拦截器过滤")
    llm_description: str = Field(default="", description="LLM生成的中文介绍（GitHub项目）")


class InterceptorStep(SQLModel, table=True):
    """每个拦截器的执行记录"""
    __tablename__ = "interceptor_steps"

    id: Optional[int] = Field(default=None, primary_key=True)
    run_id: int = Field(foreign_key="daily_runs.id", index=True, description="关联 run_id")
    step: str = Field(index=True, description="拦截器名称")
    input_count: int = Field(description="输入新闻数")
    output_count: int = Field(description="输出新闻数")
    duration_seconds: Optional[float] = Field(default=None, description="该步骤耗时（秒）")
    removed_items: str = Field(default="[]", description="JSON：被过滤的新闻标题列表")


class RemovedItem(SQLModel, table=True):
    """被过滤的新闻明细"""
    __tablename__ = "removed_items"

    id: Optional[int] = Field(default=None, primary_key=True)
    step_id: int = Field(foreign_key="interceptor_steps.id", index=True, description="关联 step_id")
    title: str = Field(description="新闻标题")
    source: str = Field(default="", description="来源")
    reason: str = Field(default="", description="过滤原因（简述）")
    reason_detail: str = Field(default="", description="过滤原因（详细）")
    category: str = Field(default="", description="LLM 分类结果")


class ConfigSnapshot(SQLModel, table=True):
    """配置变更快照"""
    __tablename__ = "config_snapshots"

    id: Optional[int] = Field(default=None, primary_key=True)
    date: str = Field(index=True, description="日期")
    config_json: str = Field(description="完整配置 JSON")
    created_at: str = Field(description="创建时间 ISO8601")
