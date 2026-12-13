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


def inject_link_conflict(tmp):
    """Both sides filled with different values: must be reported."""
    p = tmp / "theme" / "data" / "projects.js"
    text = p.read_text(encoding="utf-8")
    start = text.find(f"id: '{SAMPLE_PID}'")
    end = text.find("\n  {", start + 1)
    block = text[start:end if end > 0 else len(text)]
    m = re.search(r"website:\s*'([^']*)'", block)
    if not m:
        raise RuntimeError("fixture 中找不到 website 字段，无法注入")
    new_block = block.replace(m.group(0), "website: 'https://conflict.example/'", 1)
    p.write_text(text[:start] + new_block + text[end if end > 0 else len(text):], encoding="utf-8")


def one_side_link_empty_ok(tmp):
    """Frontmatter empty while projects.js has a value: legal, must pass."""
    p = tmp / "docs" / "projects" / SAMPLE_PID / "index.md"
    text = p.read_text(encoding="utf-8")
    new, n = re.subn(r"^website:.*$", "website: ''", text, count=1, flags=re.M)
    if n == 0:
        raise RuntimeError("fixture index.md 中找不到 website 字段")
    p.write_text(new, encoding="utf-8")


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


def inject_tip_in_deps(tmp):
    """deps.md 的 <Tip> 必须被捕获（此前只检查 README/四类文章，漏掉 deps）。"""
    p = tmp / "docs" / "projects" / SAMPLE_PID / "deps.md"
    p.write_text(p.read_text(encoding="utf-8") + "\n<Tip>注入测试</Tip>\n", encoding="utf-8")


def inject_interp_in_comment(tmp):
    """HTML 注释内的 {{...}} 是字面文本，不得误报为插值。"""
    p = tmp / "docs" / "projects" / SAMPLE_PID / "README.md"
    p.write_text(p.read_text(encoding="utf-8") + "\n<!-- 示例 {{ProjectName}} -->\n", encoding="utf-8")


def colon_table_format(tmp):
    """把骨架文改成冒号对齐表格 + 足够章节，验证详尽度表格计数兼容冒号对齐。"""
    cat = tmp / "docs" / "projects" / SAMPLE_PID / "guide"
    target = sorted(cat.glob("[0-9][0-9]-*.md"))[0]
    fm = target.read_text(encoding="utf-8").split("---", 2)[1]
    body = ("\n---\n\n[← 返回](/projects/" + SAMPLE_PID + "/)\n\n"
            "## 介绍\n\n开头。\n\n## 核心特性\n\n- **特性** — 说明\n\n"
            "## 配置\n\n| 字段 | 默认值 | 说明 |\n|:---|---:|:---|\n| `k` | 1 | v |\n\n"
            "## 注意事项\n\n无。\n" + "\n占位行\n" * 50)
    target.write_text("---" + fm + body, encoding="utf-8")


def interp_in_vpre(tmp):
    """<code v-pre> 内的 {{...}} 是刻意展示的字面文本，不得误报。"""
    p = tmp / "docs" / "projects" / SAMPLE_PID / "README.md"
    p.write_text(p.read_text(encoding="utf-8") +
                 "\n<code v-pre>{{.State.Health.Status}}</code>\n", encoding="utf-8")


def inject_scatter_modulo(tmp):
    """首页图标用取模复用坐标：项目数超过坐标数会重叠，必须被捕获。"""
    home = tmp / "theme" / "components" / "HomeContent.vue"
    home.parent.mkdir(parents=True, exist_ok=True)
    home.write_text(
        '<a v-for="(p, i) in projects"\n'
        '   :style="{ left: scatter[i % scatter.length].x + \'%\', '
        'top: scatter[i % scatter.length].y + \'%\', '
        '\'--d\': scatter[i % scatter.length].d + \'s\' }">\n'
        '</a>\n',
        encoding="utf-8",
    )


def inject_license_missing(tmp):
    """删掉整个 license/ 目录：必需的开源协议目录缺失必须被捕获。"""
    ldir = tmp / "docs" / "projects" / SAMPLE_PID / "license"
    if ldir.is_dir():
        shutil.rmtree(ldir)


def inject_license_notice_plain(tmp):
    """把 PROJECT_NOTICE.md 改成非 DocLayout 纯文本：frontmatter 缺失必须被捕获。"""
    p = tmp / "docs" / "projects" / SAMPLE_PID / "license" / "PROJECT_NOTICE.md"
    p.write_text("# 开源协议\n\n随便写写。\n", encoding="utf-8")


def inject_license_readme_link(tmp):
    """删掉 README 文档中心的 license/ 分类入口：必须被捕获。"""
    p = tmp / "docs" / "projects" / SAMPLE_PID / "README.md"
    text = p.read_text(encoding="utf-8")
    p.write_text(text.replace("### 开源协议", "### 被删除的开源协议"), encoding="utf-8")


def inject_license_snippet_missing(tmp):
    """删掉 PROJECT_NOTICE.md 的 LICENSE 全文导入行：必须被捕获。"""
    p = tmp / "docs" / "projects" / SAMPLE_PID / "license" / "PROJECT_NOTICE.md"
    text = p.read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if not ln.startswith("<<< @/projects/")]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _patch_license_name(tmp, new_name):
    """把 SAMPLE_PID 条目的 openSource.license 改成指定值（协议无关，避免硬编码 MIT）。"""
    p = tmp / "theme" / "data" / "projects.js"
    text = p.read_text(encoding="utf-8")
    m = re.search(
        r"(id:\s*'" + re.escape(SAMPLE_PID) + r"'[\s\S]{0,600}?openSource\s*:\s*\{\s*license\s*:\s*['\"])([^'\"]+)(['\"])",
        text)
    if not m:
        raise RuntimeError("fixture 中找不到 openSource.license，无法注入")
    p.write_text(text[:m.start(2)] + new_name + text[m.end(2):], encoding="utf-8")
    return m.group(2)


def inject_license_name_mismatch(tmp):
    """openSource.license 追加 -2 后缀但声明页未同步：模拟更改协议漏改声明页，必须被捕获。
    协议无关——qsm 现为 PolyForm 而非 MIT，硬编码 'MIT' 会让注入静默失效。"""
    p = tmp / "theme" / "data" / "projects.js"
    text = p.read_text(encoding="utf-8")
    m = re.search(
        r"(id:\s*'" + re.escape(SAMPLE_PID) + r"'[\s\S]{0,600}?openSource\s*:\s*\{\s*license\s*:\s*['\"])([^'\"]+)(['\"])",
        text)
    if not m:
        raise RuntimeError("fixture 中找不到 openSource.license，无法注入")
    _patch_license_name(tmp, m.group(2) + "-2")


def inject_license_fulltext_mismatch(tmp):
    """LICENSE 全文首部与协议不符必须被捕获。
    qsm 现为 PolyForm（非标准协议，校验器有意不臆断全文首部），故先把协议名与声明页
    同步为 MIT（标准协议、会触发全文首部检查），LICENSE 全文保持原样，只制造一处缺陷。"""
    _patch_license_name(tmp, "MIT")
    notice = tmp / "docs" / "projects" / SAMPLE_PID / "license" / "PROJECT_NOTICE.md"
    text = notice.read_text(encoding="utf-8")
    text = re.sub(r"PolyForm-Noncommercial-1\.0\.0", "MIT", text)
    notice.write_text(text, encoding="utf-8")


def inject_mojibake(tmp):
    """往 README 注入 UTF-8/Latin-1 双重编码乱码（如「本站副本」→ æ¬ç«...），必须被捕获。"""
    p = tmp / "docs" / "projects" / SAMPLE_PID / "README.md"
    text = p.read_text(encoding="utf-8")
    good = "本站副本：下方展示的全文"
    bad_text = good.encode("utf-8").decode("latin-1")  # 模拟写盘时的双重编码
    p.write_text(text + "\n- " + bad_text + "\n", encoding="utf-8")


def clean_utf8_chinese_ok(tmp):
    """合法 UTF-8 中文（含书名号、破折号、emoji）不是乱码，不得误报。"""
    p = tmp / "docs" / "projects" / SAMPLE_PID / "README.md"
    text = p.read_text(encoding="utf-8")
    p.write_text(text + "\n- 本站副本：正常 UTF-8 中文 ——《测试》中文与 emoji ✅\n", encoding="utf-8")


def no_open_source_license_absent_ok(tmp):
    """移除 openSource 配置且删掉 license/：有值才要求，无配置应放行（不误报）。"""
    # 删除 license 目录及其 dist 产物（否则 dist parity 会报 stale）
    ldir = tmp / "docs" / "projects" / SAMPLE_PID / "license"
    if ldir.is_dir():
        shutil.rmtree(ldir)
    dist_lic = tmp / "docs" / ".vitepress" / "dist" / "projects" / SAMPLE_PID / "license"
    if dist_lic.is_dir():
        shutil.rmtree(dist_lic)
    # 删除 README 的开源协议分类入口 + index 的 license 导航（无配置时不应强制）
    for name in ("README.md", "index.md"):
        p = tmp / "docs" / "projects" / SAMPLE_PID / name
        text = p.read_text(encoding="utf-8")
        if name == "README.md":
            text = re.sub(r"### 开源协议\n\n.*?(?=## 推荐阅读路径)", "", text, flags=re.S)
        else:
            text = "\n".join(ln for ln in text.split("\n") if "/license/" not in ln)
        p.write_text(text, encoding="utf-8")
    # 删除 projects.js 中 qsm 的 openSource 行
    p = tmp / "theme" / "data" / "projects.js"
    text = p.read_text(encoding="utf-8")
    text = re.sub(r"\s*openSource:\s*\{[^\n]*\},", "", text, count=1)
    p.write_text(text, encoding="utf-8")


def scatter_dynamic_ok(tmp):
    """首页图标用 scatterPoints 动态坐标：合法写法，不得误报。"""
    home = tmp / "theme" / "components" / "HomeContent.vue"
    home.parent.mkdir(parents=True, exist_ok=True)
    home.write_text(
        'const scatterPoints = (() => { /* 动态挑空位 */ })()\n'
        '<a v-for="(p, i) in projects"\n'
        '   :style="{ left: scatterPoints[i].x + \'%\', '
        'top: scatterPoints[i].y + \'%\', '
        '\'--d\': scatterPoints[i].d + \'s\' }">\n'
        '</a>\n',
        encoding="utf-8",
    )


# (用例名, 注入函数, 期望在校验输出中出现的 FAIL 片段)
CASES = [
    ("基线：未注入缺陷应为 0 失败", None, None),
    ("版本号不一致", inject_version, "版本号不一致"),
    ("链接两处有值但不一致", inject_link_conflict, "链接值冲突"),
    ("单边有值 / 另一边留空放行（不误报）", one_side_link_empty_ok, "__NO_FAIL__"),
    ("README 文档分类漏链", inject_readme_link, "README.md 文档中心未链接文章"),
    ("文章编号跳号", inject_numbering, "文章编号不连续"),
    ("dist 旧产物残留", inject_dist_stale, "dist 残留旧产物"),
    ("裸尖括号导致 Vue 解析失败", inject_angle_bracket, "裸尖括号"),
    ("大写占位符残留", inject_uppercase_placeholder, "模板占位符未替换"),
    ("详尽度低于下限（骨架文）", inject_detail_floor, "详尽度不足"),
    ("deps.md 内 <Tip> 被捕获", inject_tip_in_deps, "未注册的 <Tip>"),
    ("注释内插值放行（不误报）", inject_interp_in_comment, "__NO_FAIL__"),
    ("v-pre 内插值放行（不误报）", interp_in_vpre, "__NO_FAIL__"),
    ("冒号对齐表格计入详尽度（不误报）", colon_table_format, "__NO_FAIL__"),
    ("首页图标取模复用坐标被捕获", inject_scatter_modulo, "取模复用坐标"),
    ("首页图标动态坐标放行（不误报）", scatter_dynamic_ok, "__NO_FAIL__"),
    ("license/ 目录缺失被捕获", inject_license_missing, "缺少必需目录 license/"),
    ("PROJECT_NOTICE 非 DocLayout 被捕获", inject_license_notice_plain, "frontmatter 缺少 layout"),
    ("README 缺 license 分类入口被捕获", inject_license_readme_link, "缺少 license/ 分类入口"),
    ("PROJECT_NOTICE 缺 LICENSE 全文导入被捕获", inject_license_snippet_missing, "缺少协议全文导入"),
    ("更改协议漏改声明页被捕获", inject_license_name_mismatch, "正文未提到"),
    ("LICENSE 全文与协议不符被捕获", inject_license_fulltext_mismatch, "全文首部与协议"),
    ("无 openSource 配置时 license 缺失放行（不误报）", no_open_source_license_absent_ok, "__NO_FAIL__"),
    ("UTF-8/Latin-1 双重编码乱码被捕获", inject_mojibake, "双重编码乱码"),
    ("合法 UTF-8 中文放行（不误报）", clean_utf8_chinese_ok, "__NO_FAIL__"),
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
                if expected is None or expected == "__NO_FAIL__":
                    # 基线 / 应放行用例：注入后仍须 0 失败，否则说明规则误报。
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
