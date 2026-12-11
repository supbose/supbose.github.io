#!/usr/bin/env python3
"""Validate a generated project doc set in the homepage VitePress site.

Usage:
    python validate_docs.py <project-id> [--legacy]

Checks: registration in theme/data/projects.js, required files, frontmatter,
icon, subproject paths, four-category doc structure (guide/reference/deploy/dev),
doc-center README, internal .html links, leftover template placeholders,
and (optionally) built output from npm run docs:build.

Pass --legacy for older projects that predate the four-category structure.
"""

import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
ROOT = SKILL_DIR.parent.parent.parent

failures = []
warnings = []


def ok(msg):
    print(f"[PASS] {msg}")


def bad(msg):
    failures.append(msg)
    print(f"[FAIL] {msg}")


def warn(msg):
    warnings.append(msg)
    print(f"[WARN] {msg}")


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    fields = {}
    for line in text[4:end].splitlines():
        m = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if m:
            fields[m.group(1)] = m.group(2).strip()
    return fields


def project_block(data, pid):
    start = data.find(f"id: '{pid}'")
    if start < 0:
        return None
    nxt = data.find("\n  {", start + 1)
    return data[start:nxt if nxt > 0 else len(data)]


def strip_code_blocks(text):
    """Remove fenced code blocks so # inside shell comments is not mistaken for a heading."""
    return re.sub(r"```.*?```", "", text, flags=re.S)


def has_placeholder(text):
    """Detect unfinished {{...}} placeholders.

    Skill templates use lowercase placeholders ({{title}}, {{id}}, {{tagline}}).
    Ignore legitimate literal templates in docs: Docker Go templates {{.Field}}
    and camelCase config variables like rbump's {{newVersion}}.
    """
    for inner in re.findall(r"\{\{([^{}\n]*)\}\}", text):
        s = inner.strip()
        if s.startswith("."):
            continue
        if any(ch.isupper() for ch in s):
            continue
        return True
    return False


def html_to_md(href):
    href = href.split("#", 1)[0].split("?", 1)[0]
    if href.endswith("/"):
        return href + "index.md"
    if href.endswith(".html"):
        return href[:-5] + ".md"
    return None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    legacy = "--legacy" in sys.argv[1:]
    if len(args) != 1:
        print(__doc__)
        return 2
    pid = args[0]
    print(f"Validating project docs: {pid}  (root: {ROOT})")
    if legacy:
        warn("--legacy: 跳过四类文档结构检查")

    projects_js = ROOT / "theme" / "data" / "projects.js"
    doc_dir = ROOT / "docs" / "projects" / pid
    data = projects_js.read_text(encoding="utf-8") if projects_js.exists() else ""

    block = project_block(data, pid)
    if block is None:
        bad(f"projects.js 未登记 id: '{pid}'")
    else:
        ok(f"projects.js 已登记 id: '{pid}'")
        for field in ("name:", "fullName:", "desc:", "tags:", "icon:", "type:", "version:"):
            if field not in block:
                bad(f"projects.js 条目缺少字段 {field.rstrip(':')}")
        icon = re.search(r"icon:\s*'([^']+)'", block)
        if icon and icon.group(1).startswith("/icons/"):
            icon_path = ROOT / "docs" / "public" / icon.group(1).lstrip("/")
            if icon_path.exists():
                ok(f"图标存在: {icon.group(1)}")
            else:
                bad(f"图标缺失: {icon_path}")

    for name in ("index.md", "deps.md"):
        path = doc_dir / name
        if not path.exists():
            bad(f"缺少 {path.relative_to(ROOT)}")
            continue
        fm = frontmatter(path)
        for key, expected in (("layout", "DocLayout"), ("sidebar", "false"), ("title", None)):
            if key not in fm:
                bad(f"{name} frontmatter 缺少 {key}")
            elif expected and fm[key].strip("'\"") != expected:
                bad(f"{name} frontmatter {key} 应为 {expected}，实际 {fm[key]}")
        body = path.read_text(encoding="utf-8")
        prose = strip_code_blocks(body)
        if re.search(r"^# ", prose, re.M):
            bad(f"{name} 正文含一级标题 #（DocLayout 的 Hero 已渲染 h1）")
        if has_placeholder(body):
            bad(f"{name} 仍含模板占位符 {{{{...}}}}")

    if block and "subprojects:" in block:
        for href in re.findall(r"path:\s*'([^']+)'", block):
            md = html_to_md(href)
            if md and (ROOT / "docs" / md.lstrip("/")).exists():
                ok(f"子项目页可解析: {href}")
            else:
                bad(f"子项目路径无对应 md: {href}")

    if doc_dir.exists():
        for path in sorted(doc_dir.rglob("*.md")):
            text = path.read_text(encoding="utf-8")
            if has_placeholder(text):
                bad(f"模板占位符未替换: {path.relative_to(ROOT)}")
            for href in re.findall(r"\]\((/projects/[^)\s]+)\)", text):
                md = html_to_md(href)
                if md is None:
                    continue
                target = ROOT / "docs" / md.lstrip("/")
                if target.exists():
                    ok(f"站内链接有效: {href}")
                else:
                    bad(f"站内死链: {href}（来自 {path.relative_to(ROOT)}）")
    else:
        bad(f"文档目录不存在: {doc_dir}")

    if not legacy and doc_dir.exists():
        for category in ("guide", "reference", "deploy", "dev"):
            cat_dir = doc_dir / category
            if not cat_dir.is_dir():
                bad(f"缺少四类目录之一: {category}/")
                continue
            articles = sorted(cat_dir.glob("[0-9][0-9]-*.md"))
            if not articles:
                bad(f"{category}/ 下没有 NN-slug.md 文章")
            else:
                ok(f"{category}/ 有 {len(articles)} 篇文章")

        # 四类文章与 README 都按 navpanel 样板使用 DocLayout + parent + 首行返回链接，
        # 正文首标题必须是 ##（Hero 已渲染 h1）。
        article_pages = [doc_dir / "README.md"]
        for category in ("guide", "reference", "deploy", "dev"):
            article_pages.extend(sorted((doc_dir / category).glob("[0-9][0-9]-*.md")))
        for path in article_pages:
            if not path.exists():
                continue
            rel = path.relative_to(ROOT)
            fm = frontmatter(path)
            if fm.get("layout", "").strip("'\"") != "DocLayout":
                bad(f"{rel} frontmatter 缺少 layout: DocLayout（四类文章也与总览页同布局）")
            if fm.get("sidebar", "").strip("'\"") != "false":
                bad(f"{rel} frontmatter 缺少 sidebar: false")
            if "title" not in fm or "tagline" not in fm:
                bad(f"{rel} frontmatter 缺少 title / tagline")
            if "parent" not in fm:
                bad(f"{rel} frontmatter 缺少 parent: '/projects/{pid}/'")
            if "icon" not in fm:
                bad(f"{rel} frontmatter 缺少 icon")
            body = path.read_text(encoding="utf-8")
            if not re.search(r"\[←\s*返回[^\]]*\]\(/projects/" + re.escape(pid) + r"/\)", body):
                bad(f"{rel} 正文首行缺少 [← 返回] 链接")
            prose = strip_code_blocks(body)
            if re.search(r"^# ", prose, re.M):
                bad(f"{rel} 正文含一级标题 #（应一律用 ##）")
            first_heading = next((ln for ln in prose.splitlines() if ln.startswith("#")), "")
            if first_heading and not first_heading.startswith("##"):
                bad(f"{rel} 首个标题不是 ##: {first_heading}")
            if "<Tip>" in body:
                bad(f"{rel} 使用了未注册的 <Tip>（改用 ::: tip 或 tip-<id>）")

        readme = doc_dir / "README.md"
        if not readme.exists():
            bad("缺少 README.md 文档中心（四类总索引）")
        else:
            text = readme.read_text(encoding="utf-8")
            for category in ("guide", "reference", "deploy", "dev"):
                if f"{category}/" not in text:
                    bad(f"README.md 文档中心缺少 {category}/ 分类入口")
            ok("README.md 文档中心包含四类入口")

        index_text = (doc_dir / "index.md").read_text(encoding="utf-8") if (doc_dir / "index.md").exists() else ""
        for category in ("guide", "reference", "deploy", "dev"):
            if f"/projects/{pid}/{category}/" not in index_text:
                bad(f"index.md「文档导航」缺少 {category}/ 首篇链接")
        if "README.html" not in index_text:
            bad("index.md「文档导航」缺少文档中心 README.html 链接")

    dist = ROOT / "docs" / ".vitepress" / "dist" / "projects" / pid
    if dist.exists():
        ok("构建产物目录存在")
    else:
        warn("未找到构建产物，请运行 npm run docs:build 后复验")

    print(f"\n结果: {len(failures)} 失败, {len(warnings)} 警告")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
