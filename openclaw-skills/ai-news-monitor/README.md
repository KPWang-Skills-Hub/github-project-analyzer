# AI资讯早报监控面板

> 项目设计文档见 `docs/` 目录

## 目录结构

```
ai-news-monitor/
├── backend/              # FastAPI 后端
│   ├── models.py         # SQLModel 数据模型
│   ├── database.py      # 数据库连接基础
│   ├── writer.py         # 写入器（v10 用）
│   ├── reader.py         # 读取器（API 用）
│   └── api.py            # FastAPI 路由
├── frontend/             # Vue3 前端
│   ├── src/
│   │   ├── api/         # API 调用层
│   │   ├── views/       # 页面组件
│   │   ├── components/   # 公共组件
│   │   ├── router/      # 路由
│   │   └── stores/       # Pinia 状态
│   └── package.json
├── scripts/
│   └── migrate.py        # 历史数据迁移脚本
└── docs/                # 设计文档
```

## 快速启动

### 1. 安装后端依赖

```bash
cd ~/.openclaw/workspace/skills/ai-news-monitor
pip3 install fastapi uvicorn sqlmodel pydantic
```

### 2. 安装前端依赖

```bash
cd frontend
npm install   # 或 pnpm install
```

### 3. 启动后端

```bash
cd ~/.openclaw/workspace/skills/ai-news-monitor
uvicorn backend.api:app --reload --port 8000 --host 127.0.0.1
```

### 4. 启动前端（开发模式）

```bash
cd frontend
npm run dev
# 浏览器打开 http://localhost:5173
```

### 5. 构建前端

```bash
cd frontend
npm run build
# 输出到 frontend/dist/
```

## 数据目录

数据库文件默认放在：
```
~/.openclaw/data/ai-news-monitor/monitor.db
```

可通过环境变量覆盖：
```bash
export MONITOR_DB_PATH=/your/custom/path/monitor.db
```

## v10 埋点改造

在 v10 的 `main.py` 中加入以下改造：

```python
import sys
sys.path.insert(0, "/Users/wangkaipeng/.openclaw/workspace/skills/ai-news-monitor/backend")
from writer import MonitorDB

monitor = MonitorDB()

# 任务开始
run_id = monitor.start_run(today)

# 收集阶段
for src, items in source_map.items():
    monitor.write_raw_news(run_id, src, items)

# 拦截器阶段
monitor.write_step(run_id, name, before, after, removed, reason_fn)

# 任务结束
monitor.finish_run(run_id, status="success", total_output=24)
```

## 历史数据迁移

```bash
cd ~/.openclaw/workspace/skills/ai-news-monitor
python3 scripts/migrate.py
```

## API 接口

启动后访问 Swagger 文档：
```
http://localhost:8000/docs
```

| 方法 | 路由 | 说明 |
|------|------|------|
| GET | `/api/runs` | 每日任务列表 |
| GET | `/api/runs/{date}` | 单日完整数据 |
| GET | `/api/runs/{date}/funnel` | 漏斗图数据 |
| GET | `/api/raw-news` | 原始数据列表 |
| GET | `/api/removed` | 被过滤的新闻 |
| GET | `/api/config/current` | 当前配置 |
| GET | `/api/config/history` | 配置变更历史 |
| POST | `/api/config` | 保存配置 |
