#!/usr/bin/env python3
"""Regression tests for validate_docs.py.

Runs the real validator against throwaway repo trees (never touches docs/).
Each case injects one known defect and asserts the validator reports it, so a
future edit cannot silently turn a check into a no-op.

Usage:
    python .workbuddy/skills/homepage-doc-writer/scripts/test_validate_docs.py

Exit code: 0 = all cases pass, 1 = at least one case failed.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
VALIDATOR = SCRIPTS_DIR / "validate_docs.py"
SKILL_DIR = SCRIPTS_DIR.parent
SAMPLE_PID = "qsm"


def find_repo_root(start):
    for candidate in (start, *start.parents):
        if ((candidate / "docs" / ".vitepress" / "config.mjs").is_file()
                and (candidate / "theme" / "data" / "projects.js").is_file()):
            return candidate
    return None


ROOT = find_repo_root(SKILL_DIR)
if ROOT is None:
    print("[FAIL] 无法定位 homepage 仓库根目录", file=sys.stderr)
    sys.exit(2)


def build_fixture(tmp):
    """Minimal repo tree with one real project doc set (the baseline sample)."""
    (tmp / "docs" / ".vitepress").mkdir(parents=True)
    (tmp / "docs" / ".vitepress" / "config.mjs").write_text("// test marker\n", encoding="utf-8")
    (tmp / "theme" / "data").mkdir(parents=True)
    shutil.copy2(ROOT / "theme" / "data" / "projects.js", tmp / "theme" / "data" / "projects.js")
    shutil.copytree(ROOT / "docs" / "projects" / SAMPLE_PID, tmp / "docs" / "projects" / SAMPLE_PID)
    shutil.copytree(ROOT / "docs" / "public" / "icons", tmp / "docs" / "public" / "icons")
    dist_src = ROOT / "docs" / ".vitepress" / "dist" / "projects" / SAMPLE_PID
    if dist_src.is_dir():
        dist_dst = tmp / "docs" / ".vitepress" / "dist" / "projects" / SAMPLE_PID
        dist_dst.parent.mkdir(parents=True)
        shutil.copytree(dist_src, dist_dst)


def run_validator(tmp):
    env = os.environ.copy()
    env["HOMEPAGE_ROOT"] = str(tmp)
    proc = subprocess.run(
        [sys.executable, str(VALIDATOR), SAMPLE_PID],
        capture_output=True, text=True, encoding="utf-8", env=env,
    )
    return proc.stdout + proc.stderr, proc.returncode


def inject_version(tmp):
    p = tmp / "theme" / "data" / "projects.js"
    text = p.read_text(encoding="utf-8")
    start = text.find(f"id: '{SAMPLE_PID}'")
    end = text.find("\n  {", start + 1)
    block = text[start:end if end > 0 else len(text)]
    m = re.search(r"version:\s*'([^']*)'", block)
    if not m:
        raise RuntimeError("fixture 中找不到 version 字段，无法注入")
    new_block = block.replace(m.group(0), f"version: 'v9.9.9'", 1)
    p.write_text(text[:start] + new_block + text[end if end > 0 else len(text):], encoding="utf-8")


def inject_readme_link(tmp):
    p = tmp / "docs" / "projects" / SAMPLE_PID / "README.md"
    text = p.read_text(encoding="utf-8")
    start = text.find("## 文档分类")
    end = text.find("## 推荐阅读路径", start + 1)
    section = text[start:end]
    # 删掉分类表里第一条文章链接；阅读路径里的同款链接保留，验证只扫分类表
    section2, n = re.subn(r"\[[^\]]+\]\(/projects/" + SAMPLE_PID + r"/guide/[^)]+\.html\)",
                          "被删除的链接", section, count=1)
    if n == 0:
        raise RuntimeError("fixture README 文档分类表中找不到文章链接")
    p.write_text(text[:start] + section2 + text[end:], encoding="utf-8")


def inject_numbering(tmp):
    cat = tmp / "docs" / "projects" / SAMPLE_PID / "guide"
    files = sorted(cat.glob("[0-9][0-9]-*.md"))
    if len(files) < 2:
        raise RuntimeError("fixture guide/ 文章不足两篇")
    files[1].rename(cat / ("99" + files[1].name[2:]))


def inject_dist_stale(tmp):
    dist = tmp / "docs" / ".vitepress" / "dist" / "projects" / SAMPLE_PID
    dist.mkdir(parents=True, exist_ok=True)
    (dist / "stale-old-page.html").write_text("<html>stale</html>", encoding="utf-8")


def inject_angle_bracket(tmp):
    p = tmp / "docs" / "projects" / SAMPLE_PID / "README.md"
    p.write_text(p.read_text(encoding="utf-8") + "\n裸标签 Vec<Toast> 注入测试\n", encoding="utf-8")


def inject_uppercase_placeholder(tmp):
    p = tmp / "docs" / "projects" / SAMPLE_PID / "README.md"
    p.write_text(p.read_text(encoding="utf-8") + "\n{{ProjectName}} 注入测试\n", encoding="utf-8")


def inject_detail_floor(tmp):
    """Strip a topic article to a skeleton: no tables, no commands, too few headings."""
    cat = tmp / "docs" / "projects" / SAMPLE_PID / "guide"
    target = sorted(cat.glob("[0-9][0-9]-*.md"))[0]
    fm = target.read_text(encoding="utf-8").split("---", 2)[1]
    body = ("\n---\n\n[← 返回](/projects/" + SAMPLE_PID + "/)\n\n"
            "## 介绍\n\n只有一句话，没有展开。\n")
    target.write_text("---" + fm + body, encoding="utf-8")


# (用例名, 注入函数, 期望在校验输出中出现的 FAIL 片段)
CASES = [
    ("基线：未注入缺陷应为 0 失败", None, None),
    ("版本号不一致", inject_version, "版本号不一致"),
    ("README 文档分类漏链", inject_readme_link, "README.md 文档中心未链接文章"),
    ("文章编号跳号", inject_numbering, "文章编号不连续"),
    ("dist 旧产物残留", inject_dist_stale, "dist 残留旧产物"),
    ("裸尖括号导致 Vue 解析失败", inject_angle_bracket, "裸尖括号"),
    ("大写占位符残留", inject_uppercase_placeholder, "模板占位符未替换"),
    ("详尽度低于下限（骨架文）", inject_detail_floor, "详尽度不足"),
]


def main():
    print(f"Validator regression tests  (repo: {ROOT})")
    passed = failed = 0
    for name, inject, expected in CASES:
        with tempfile.TemporaryDirectory(prefix="docvalidate_") as td:
            tmp = Path(td)
            try:
                build_fixture(tmp)
                if inject:
                    inject(tmp)
                output, code = run_validator(tmp)
                if expected is None:
                    good = code == 0 and "[FAIL]" not in output
                    detail = f"exit={code}, FAIL={output.count('[FAIL]')}"
                else:
                    good = expected in output and "[FAIL]" in output
                    matched = [ln for ln in output.splitlines() if expected in ln]
                    detail = matched[0][:160] if matched else f"未捕获，exit={code}"
                print(f"[{'PASS' if good else 'FAIL'}] {name} — {detail}")
                if good:
                    passed += 1
                else:
                    failed += 1
            except Exception as exc:  # fixture 或注入失败也算测试失败
                print(f"[FAIL] {name} — 注入/运行异常：{exc}")
                failed += 1
    print(f"\n结果: {passed} 通过, {failed} 失败")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
