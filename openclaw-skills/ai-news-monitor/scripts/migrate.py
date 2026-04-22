"""
scripts/migrate.py

历史日志迁移脚本 — 解析现有的 logs/interceptors_*.log 文件，导入 SQLite

用法：
    cd ~/.openclaw/workspace/skills/ai-news-monitor
    python3 scripts/migrate.py

注意：此脚本只往 monitor.db 里写数据，不修改 v10 的日志文件
"""
import re
import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
from writer import MonitorDB


def parse_log_blocks(content: str) -> list:
    """解析日志块"""
    blocks = []
    current = None
    current_items = []

    for line in content.split("\n"):
        header = re.match(
            r'\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\] (\w+) - (INPUT|OUTPUT): (\d+)条',
            line.strip()
        )
        if header:
            if current:
                blocks.append((*current, list(current_items)))
            timestamp, step, direction, count = header.groups()
            current = (timestamp, step, direction, int(count))
            current_items = []
        else:
            item_match = re.match(r"\s+-\s+\[([^\]]+)\]\[([^\]]*)\]\s+(.+)", line)
            if item_match and current:
                source, category, title = item_match.groups()
                current_items.append({
                    "source": source,
                    "category": category,
                    "title": title.strip()
                })

    if current:
        blocks.append((*current, list(current_items)))

    return blocks


def migrate_log_file(log_path: Path, db: MonitorDB) -> dict:
    """迁移单个日志文件"""
    content = log_path.read_text(encoding="utf-8")
    date_match = re.search(r"interceptors_(\d{8})", log_path.name)
    date = date_match.group(1) if date_match else ""

    if not date:
        return {}

    blocks = parse_log_blocks(content)

    # 聚合每个拦截器的输入输出
    steps_data = {}
    for timestamp, step, direction, count, items in blocks:
        if step not in steps_data:
            steps_data[step] = {"input": 0, "output": 0, "removed": []}
        if direction == "INPUT":
            steps_data[step]["input"] = count
        elif direction == "OUTPUT":
            steps_data[step]["output"] = count
            steps_data[step]["removed"] = items

    try:
        run_id = db.start_run(date)
    except Exception:
        print(f"  ⚠️ {date} 已存在，跳过")
        return {}

    for step_name, data in steps_data.items():
        if data["input"] == 0:
            continue

        # 构造伪 NewsItem
        class FakeItem:
            def __init__(self, title, source, category):
                self.title = title
                self.source = source
                self.category = category

        removed_items = [
            FakeItem(i["title"], i["source"], i["category"])
            for i in data["removed"]
        ]

        db.write_step(
            run_id=run_id,
            step_name=step_name,
            before=data["input"],
            after=data["output"],
            removed=removed_items
        )

    total_input = sum(s["input"] for s in steps_data.values())
    total_output = sum(s["output"] for s in steps_data.values())
    db.finish_run(run_id, status="success",
                  total_collected=total_input,
                  total_output=total_output)

    return {
        "date": date,
        "steps": len(steps_data),
        "input": total_input,
        "output": total_output
    }


def main():
    print("📦 AI资讯早报 - 历史数据迁移")
    print("=" * 50)

    db = MonitorDB()

    # v10 的日志目录
    log_dir = Path.home() / ".openclaw" / "workspace" / "skills" / "ai-news-v10" / "scripts" / "output" / "logs"
    log_files = sorted(log_dir.glob("interceptors_*.log"))

    print(f"找到 {len(log_files)} 个日志文件\n")

    stats = {"files": 0}
    for log_file in log_files:
        print(f"处理: {log_file.name} ...", end=" ")
        result = migrate_log_file(log_file, db)
        if result:
            print(f"✅ {result['steps']} 步骤, {result['input']}→{result['output']}")
            stats["files"] += 1
        else:
            print("⏭️ 跳过")

    print(f"\n✅ 迁移完成！共 {stats['files']} 个文件")


if __name__ == "__main__":
    main()
