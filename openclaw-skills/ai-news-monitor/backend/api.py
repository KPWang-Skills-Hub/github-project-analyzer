"""
backend/api.py

FastAPI 后端 — 全部 GET 接口（只读数据库）

启动命令：
    cd ~/.openclaw/workspace/skills/ai-news-monitor
    uvicorn backend.api:app --reload --port 8000 --host 127.0.0.1

API 文档（Swagger）：
    http://localhost:8000/docs
"""
import json
import math
from datetime import datetime
from typing import Optional
from pathlib import Path

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .reader import Reader

# ============================================================================
# 无缓存中间件（防止浏览器缓存 index.html 导致引用旧资源）
# ============================================================================
class NoCacheMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        if request.url.path in ("/", "/index.html") or not request.url.path.startswith("/api"):
            response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
            response.headers["Pragma"] = "no-cache"
            response.headers["Expires"] = "0"
        return response


# ============================================================================
# 应用初始化
# ============================================================================
app = FastAPI(title="AI资讯早报监控面板", version="1.0")
app.add_middleware(NoCacheMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

reader = Reader()


# ============================================================================
# 辅助函数：SQLModel 对象转 dict
# ============================================================================
def run_to_dict(r) -> dict:
    """将 DailyRun SQLModel 对象转为 dict"""
    return {
        "id": r.id,
        "date": r.date,
        "started_at": r.started_at,
        "finished_at": r.finished_at,
        "status": r.status,
        "duration_seconds": r.duration_seconds,
        "total_collected": r.total_collected,
        "total_output": r.total_output,
        "error_message": r.error_message,
    }


def raw_news_to_dict(r, run_id: Optional[int] = None) -> dict:
    """将 RawNews SQLModel 对象转为 dict"""
    d = {
        "id": r.id,
        "run_id": run_id if run_id is not None else r.run_id,
        "source": r.source,
        "title": r.title,
        "link": r.link,
        "time_ago": r.time_ago,
        "desc": r.desc,
        "raw_extra": r.raw_extra,
        "collected_at": r.collected_at,
        "filtered_by": r.filtered_by,
    }
    return d


def removed_to_dict(r, step: str, date: str, run_id: int) -> dict:
    """将 RemovedItem SQLModel 对象转为 dict"""
    return {
        "id": r.id,
        "title": r.title,
        "source": r.source,
        "reason": r.reason,
        "reason_detail": r.reason_detail,
        "category": r.category,
        "step": step,
        "date": date,
        "run_id": run_id,
    }


# ============================================================================
# API 路由
# ============================================================================

@app.get("/")
async def root():
    """返回前端入口文件"""
    frontend_index = Path(__file__).parent.parent / "frontend" / "dist" / "index.html"
    if frontend_index.exists():
        return FileResponse(str(frontend_index))
    raise HTTPException(
        status_code=404,
        detail="前端未构建，请先运行: cd frontend && npm install && npm run build"
    )


@app.get("/api/runs")
async def get_runs(
    days: int = Query(default=30, ge=1, le=365),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100)
):
    """全部任务列表（按 started_at 降序）"""
    runs, total = reader.get_runs(days=days, page=page, page_size=page_size)
    return {
        "runs": [run_to_dict(r) for r in runs],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": math.ceil(total / page_size) if total else 0
    }


@app.get("/api/runs/by-date/{date}")
async def get_runs_by_date(date: str):
    """按日期查询所有采集场次列表"""
    runs = reader.get_runs_by_date(date)
    return {
        "runs": [run_to_dict(r) for r in runs]
    }


@app.get("/api/runs/{run_id}/source-ranks")
async def get_source_ranks(run_id: int, source: str = Query(..., description="来源：github / huggingface / openrouter")):
    """指定 run 内某个 source 的原始数据排名（按分数排序）"""
    items, total = reader.get_raw_news(run_id=run_id, source=source, page=1, page_size=10000)
    import json
    result = []
    for r in items:
        extra = json.loads(r.raw_extra) if r.raw_extra else {}
        if source == "github":
            score = float(extra.get("total_score", 0) or 0)
        elif source == "huggingface":
            score = float(extra.get("trendingScore", 0) or 0)
        elif source == "openrouter":
            score = float(extra.get("rank", 0) or 0)
        else:
            score = 0
        result.append({"item": raw_news_to_dict(r), "score": score})
    result.sort(key=lambda x: x["score"], reverse=True)
    return {
        "source": source,
        "run_id": run_id,
        "total": len(result),
        "items": [{"score": r["score"], **r["item"]} for r in result]
    }


@app.get("/api/runs/{run_id}")
async def get_run_detail(run_id: int):
    """单条 run 完整数据（漏斗 + 步骤 + per_source）"""
    run = reader.get_run_by_id(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="未找到该条记录")

    data = reader.get_run_with_steps_by_id(run_id)
    if not data:
        raise HTTPException(status_code=404, detail="未找到该条记录的数据")

    # 聚合来源数据
    source_stats: dict[str, dict] = {}
    for rn in data["raw_news"]:
        src = rn.source
        if src not in source_stats:
            source_stats[src] = {"total": 0, "kept": 0, "filtered": 0}
        source_stats[src]["total"] += 1
    removed_sources: dict[str, int] = {}
    for s in data["steps"]:
        for r in s["removed"]:
            src = r.source
            removed_sources[src] = removed_sources.get(src, 0) + 1
    for src, cnt in removed_sources.items():
        if src in source_stats:
            source_stats[src]["kept"] = source_stats[src]["total"] - cnt
            source_stats[src]["filtered"] = cnt
    per_source = [{"source": src, **v} for src, v in source_stats.items()]

    steps = []
    for s in data["steps"]:
        step_obj = s["step"]
        removed_list = [
            removed_to_dict(r, step_obj.step, run.date, run_id)
            for r in s["removed"]
        ]
        steps.append({
            "step": step_obj.step,
            "input_count": step_obj.input_count,
            "output_count": step_obj.output_count,
            "removed_count": step_obj.input_count - step_obj.output_count,
            "duration_seconds": step_obj.duration_seconds,
            "removed": removed_list
        })

    return {"run": run_to_dict(run), "steps": steps, "per_source": per_source}


@app.get("/api/runs/{date}/funnel")
async def get_funnel(date: str):
    """漏斗图数据"""
    data = reader.get_funnel_data(date)
    if not data or not data.get("run"):
        raise HTTPException(status_code=404, detail="未找到该日期的数据")

    run = run_to_dict(data["run"])
    funnel_steps = [
        {
            "step": s["step"],
            "input": s["input"],
            "output": s["output"],
            "removed": s["removed"],
            "duration": s.get("duration")
        }
        for s in data["steps"]
    ]

    return {"run": run, "steps": funnel_steps}


@app.get("/api/raw-news")
async def get_raw_news(
    run_id: Optional[int] = Query(default=None),
    date: Optional[str] = Query(default=None),
    source: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200)
):
    """原始数据列表"""
    items, total = reader.get_raw_news(
        run_id=run_id, date=date, source=source, page=page, page_size=page_size
    )

    return {
        "items": [raw_news_to_dict(r) for r in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": math.ceil(total / page_size) if total else 0
    }



@app.get("/api/removed")
async def get_removed(
    run_id: Optional[int] = Query(default=None),
    date: Optional[str] = Query(default=None),
    step: Optional[str] = Query(default=None),
    source: Optional[str] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=200)
):
    """被过滤的新闻列表"""
    items, total = reader.get_removed(
        run_id=run_id, date=date, step=step, source=source,
        page=page, page_size=page_size
    )

    result = [
        removed_to_dict(r, step_name, d, run_id)
        for r, step_name, d, run_id in items
    ]

    return {
        "items": result,
        "total": total,
        "page": page,
        "page_size": page_size,
        "pages": math.ceil(total / page_size) if total else 0
    }


@app.get("/api/config/current")
async def get_current_config():
    """获取当前生效配置"""
    snapshot = reader.get_latest_config_snapshot()
    if snapshot:
        return {
            "config": json.loads(snapshot.config_json),
            "date": snapshot.date
        }
    return {"config": None, "date": None}


@app.get("/api/config/history")
async def get_config_history(
    limit: int = Query(default=30, ge=1, le=100)
):
    """配置变更历史"""
    snapshots = reader.get_config_history(limit=limit)
    return [
        {
            "id": s.id,
            "date": s.date,
            "created_at": s.created_at
        }
        for s in snapshots
    ]


class ConfigUpdateRequest(BaseModel):
    config: dict


@app.post("/api/config")
async def update_config(req: ConfigUpdateRequest):
    """保存配置（写入数据库快照 + config.json）"""
    today = datetime.now().strftime("%Y%m%d")
    config_json_str = json.dumps(req.config, ensure_ascii=False, indent=2)

    import os
    config_path = Path.home() / ".openclaw" / "data" / "ai-news-monitor" / "config.json"
    config_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        if config_path.exists():
            with open(config_path) as f:
                existing = json.load(f)
        else:
            existing = {}
        existing["ai-news-v10"] = req.config
        with open(config_path, "w") as f:
            json.dump(existing, f, ensure_ascii=False, indent=2)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"写入配置失败: {e}")

    reader.save_config_snapshot(today, config_json_str)

    return {"success": True, "date": today}


# ============================================================================
# 前端静态文件（构建后）
# ============================================================================
frontend_dist = Path(__file__).parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    # 先挂载 /assets 指向构建资源目录
    app.mount("/assets", StaticFiles(directory=str(frontend_dist / "assets")), name="static")
    # 再挂载 / 指向根目录，包含 favicon.svg 和 SPA fallback
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="root")
