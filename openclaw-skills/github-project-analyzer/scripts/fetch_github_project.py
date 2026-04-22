#!/usr/bin/env python3
"""
GitHub 项目信息抓取脚本
用法: python3 fetch_github_project.py owner/repo [--deep]
"""
import json
import re
import sys
import urllib.request
import urllib.error
import base64
from pathlib import Path

DEFAULT_TIMEOUT = 15


def fetch_readme(owner: str, repo: str) -> str:
    """抓取 README 内容，优先 raw，次选 GitHub API"""
    for branch in ['main', 'master']:
        raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/README.md"
        try:
            req = urllib.request.Request(raw_url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT) as resp:
                content = resp.read().decode('utf-8', errors='ignore')
                if content and len(content) > 50:
                    return content[:8000]
        except Exception:
            pass

    # Fallback: GitHub API
    api_url = f"https://api.github.com/repos/{owner}/{repo}/readme"
    try:
        req = urllib.request.Request(
            api_url,
            headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github.v3+json'}
        )
        with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            content = base64.b64decode(data['content']).decode('utf-8', errors='ignore')
            return content[:8000]
    except Exception:
        pass
    return ""


def fetch_repo_metadata(owner: str, repo: str) -> dict:
    """通过 GitHub API 获取仓库元数据"""
    api_url = f"https://api.github.com/repos/{owner}/{repo}"
    try:
        req = urllib.request.Request(
            api_url,
            headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github.v3+json'}
        )
        with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return {
                "stars": data.get("stargazers_count", 0),
                "forks": data.get("forks_count", 0),
                "language": data.get("language", "N/A"),
                "description": data.get("description") or "无描述",
                "topics": data.get("topics", []),
                "license": data.get("license", {}).get("spdx_id", "无") if data.get("license") else "无",
                "open_issues": data.get("open_issues_count", 0),
                "subscribers_count": data.get("subscribers_count", 0),
                "created_at": data.get("created_at", ""),
                "pushed_at": data.get("pushed_at", ""),
                "homepage": data.get("homepage") or "",
                "owner": data.get("owner", {}).get("login", owner),
                "repo": repo,
                "url": f"https://github.com/{owner}/{repo}",
            }
    except Exception as e:
        print(f"   ⚠️ 元数据获取失败: {e}", file=sys.stderr)
        return {}


def fetch_dir_structure(owner: str, repo: str, path: str = "") -> list:
    """获取仓库目录结构（深度模式用）"""
    api_url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
    try:
        req = urllib.request.Request(
            api_url,
            headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github.v3+json'}
        )
        with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            if isinstance(data, list):
                items = []
                for item in data[:30]:  # 限制数量
                    items.append({
                        "name": item.get("name", ""),
                        "type": item.get("type", ""),  # file or dir
                        "size": item.get("size", 0),
                    })
                return items
    except Exception:
        pass
    return []


def fetch_contributors(owner: str, repo: str) -> list:
    """获取前5名贡献者"""
    api_url = f"https://api.github.com/repos/{owner}/{repo}/contributors?per_page=5"
    try:
        req = urllib.request.Request(
            api_url,
            headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/vnd.github.v3+json'}
        )
        with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return [{"login": d.get("login", ""), "contributions": d.get("contributions", 0)} for d in data[:5]]
    except Exception:
        return []


def parse_dependency_file(owner: str, repo: str) -> dict:
    """尝试抓取依赖文件内容（package.json / go.mod / requirements.txt）"""
    deps = {}
    dep_urls = [
        f"https://raw.githubusercontent.com/{owner}/{repo}/main/package.json",
        f"https://raw.githubusercontent.com/{owner}/{repo}/master/package.json",
        f"https://raw.githubusercontent.com/{owner}/{repo}/main/go.mod",
        f"https://raw.githubusercontent.com/{owner}/{repo}/master/go.mod",
        f"https://raw.githubusercontent.com/{owner}/{repo}/main/requirements.txt",
        f"https://raw.githubusercontent.com/{owner}/{repo}/master/requirements.txt",
    ]
    for url in dep_urls:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT) as resp:
                content = resp.read().decode('utf-8', errors='ignore')
                if "package.json" in url and '"dependencies"' in content:
                    pkg = json.loads(content)
                    deps["package"] = list(pkg.get("dependencies", {}).keys())[:15]
                    break
                elif "go.mod" in url:
                    lines = [l.strip() for l in content.split("\n") if l.strip() and not l.startswith("//")]
                    deps["go"] = lines[:20]
                    break
                elif "requirements.txt" in url:
                    deps["python"] = [l.strip() for l in content.split("\n") if l.strip() and not l.startswith("#")][:15]
                    break
        except Exception:
            pass
    return deps


def clean_readme(readme: str) -> str:
    """去除 HTML 标签和多余空白"""
    import re
    # 去除 HTML 标签
    text = re.sub(r'<[^>]+>', ' ', readme)
    # 去除 markdown 图片和链接
    text = re.sub(r'!\[.*?\]\(.*?\)', '', text)
    text = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', text)
    # 合并空白
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r' {2,}', ' ', text)
    return text.strip()[:6000]


def main():
    if len(sys.argv) < 2:
        print("用法: python3 fetch_github_project.py owner/repo [--deep]")
        sys.exit(1)

    repo_arg = sys.argv[1].strip().strip('/')
    deep_mode = "--deep" in sys.argv

    # 解析 owner/repo
    parts = repo_arg.split('/')
    if len(parts) < 2:
        print("错误: 请提供 owner/repo 格式的仓库名")
        sys.exit(1)
    owner, repo = parts[-2], parts[-1]

    print(f"📦 正在分析: {owner}/{repo}", file=sys.stderr)

    # 1. 抓取 README
    print("   📄 抓取 README...", file=sys.stderr)
    raw_readme = fetch_readme(owner, repo)
    readme = clean_readme(raw_readme) if raw_readme else ""
    print(f"   README 长度: {len(readme)} 字", file=sys.stderr)

    # 2. 抓取元数据
    print("   📊 抓取元数据...", file=sys.stderr)
    meta = fetch_repo_metadata(owner, repo)
    print(f"   Stars: {meta.get('stars', 'N/A')}, Forks: {meta.get('forks', 'N/A')}", file=sys.stderr)

    # 3. 深度模式额外数据
    structure = []
    contributors = []
    dependencies = {}
    if deep_mode:
        print("   🔍 深度模式: 抓取目录结构...", file=sys.stderr)
        structure = fetch_dir_structure(owner, repo)
        print(f"   目录项: {len(structure)} 个", file=sys.stderr)

        print("   🔍 深度模式: 抓取贡献者...", file=sys.stderr)
        contributors = fetch_contributors(owner, repo)

        print("   🔍 深度模式: 抓取依赖文件...", file=sys.stderr)
        dependencies = parse_dependency_file(owner, repo)

    # 组装结果
    result = {
        "owner": owner,
        "repo": repo,
        "readme": readme,
        "readme_raw": raw_readme[:2000] if raw_readme else "",
        "metadata": meta,
        "structure": structure if deep_mode else [],
        "contributors": contributors if deep_mode else [],
        "dependencies": dependencies if deep_mode else {},
        "deep_mode": deep_mode,
    }

    # 输出到 stdout（JSON格式）
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
