#!/usr/bin/env python3
"""Validate a generated project doc set in the homepage VitePress site.

Usage:
    python validate_docs.py <project-id> [--legacy]

Checks: registration in theme/data/projects.js, required files, frontmatter,
icon, subproject paths, four-category doc structure (guide/reference/deploy/dev)
plus the required license/ directory (LICENSE + PROJECT_NOTICE.md),
doc-center README, internal .html links, leftover template placeholders,
version consistency, README article coverage, article numbering, dist parity,
Vue parse risks (bare angle brackets / interpolation), a structural detail
floor for the four-category articles, and built output.

Pass --legacy for older projects that predate the four-category structure.
The repo root is discovered by walking upward from this script (markers:
docs/.vitepress/config.mjs + theme/data/projects.js); set HOMEPAGE_ROOT to
override explicitly, which is useful when validating a throwaway test tree.
"""

import os
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent


def is_repo_root(path):
    """A homepage repo root has both the VitePress config and the project registry."""
    return ((path / "docs" / ".vitepress" / "config.mjs").is_file()
            and (path / "theme" / "data" / "projects.js").is_file())


def find_repo_root(start):
    """Locate the repo root by walking upward from the script (no hardcoded depth).

    HOMEPAGE_ROOT overrides the search, mainly for regression tests that build a
    throwaway repo tree. An invalid override is an error, never a silent fallback.
    """
    override = os.environ.get("HOMEPAGE_ROOT")
    if override:
        return Path(override).resolve() if is_repo_root(Path(override).resolve()) else None
    for candidate in (start, *start.parents):
        if is_repo_root(candidate):
            return candidate
    return None


ROOT = find_repo_root(Path(__file__).resolve().parent)

failures = []
warnings = []

# 已知配置字面量：这些 {{...}} 是文档要展示的字面文本，不是未替换的模板占位符。
ALLOWED_LITERAL_TEMPLATES = {"newVersion"}

# 已知可容忍的未注册标签：VitePress/Vue 能作为原生元素渲染，构建不失败。
# <Tip> 不在白名单：主题未注册、内容可能不渲染，约定明确禁用（独立检查会给更精确的改法）。
# 其余大写尖括号（如 Vec<Toast>）会被当成未闭合标签，导致 Vue 解析失败。
ALLOWED_ANGLE_TAGS = {"Warning"}

CATEGORIES = ("guide", "reference", "deploy", "dev")
# 可选类：组件库项目（如 qswui）把每个组件单独成篇，目录名固定为 components/。
# 其他项目没有该目录，因此只在目录存在时把它纳入覆盖/编号/详尽度检查，不能当必需类。
OPTIONAL_CATEGORIES = ("components",)
# 必需的开源协议目录：固定两个文件名，是法律文本 + DocLayout 声明页，
# 不走 NN-slug 编号、不参与详尽度下限，故不进 CATEGORIES，单独检查。
LICENSE_DIR = "license"
LICENSE_FILES = ("LICENSE", "PROJECT_NOTICE.md")


def categories_for(doc_dir):
    """必需四类 + 已存在的可选类（当前只有 components/）。"""
    return CATEGORIES + tuple(c for c in OPTIONAL_CATEGORIES if (doc_dir / c).is_dir())

# 详尽度机器下限：只锁结构性骨架（防「骨架文」），不锁字数、不锁代码块。
# 阈值取自 8 个项目 75 篇专题的实测最薄值（83 行 / 5 章 / 1 表）再留余量。
DETAIL_MIN_LINES = 60
DETAIL_MIN_H2 = 4
DETAIL_MIN_TABLES = 1
DETAIL_REQUIRED_H2 = ("注意事项",)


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


def strip_inline_code(text):
    """Remove inline `code` spans so generics like `Vec<Toast>` are not flagged."""
    return re.sub(r"`[^`\n]*`", "", text)


def strip_vpre(text):
    """Remove <code v-pre>...</code> blocks (literal {{...}} shown on purpose)."""
    return re.sub(r"<code\s+v-pre[^>]*>.*?</code>", "", text, flags=re.S)


def strip_html_comments(text):
    """Remove HTML comments (not rendered; literal {{...}} there is not interpolation)."""
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def count_tables(text):
    """Count markdown tables via their separator row.

    Accepts both `| --- |` and colon-aligned `|:---|---:|` / `| :--- | ---: |`.
    """
    return len(re.findall(r"^\s*\|(?:\s*:?-{3,}:?\s*\|)+", text, re.M))


def has_placeholder(text):
    """Detect unfinished {{...}} placeholders.

    Strict whitelist: only Docker Go templates {{.Field}} and known literal
    config variables (ALLOWED_LITERAL_TEMPLATES) are legitimate. Any other
    {{...}} — including CamelCase ones like {{ProjectName}} — is a leftover
    template placeholder. HTML comments are excluded (not rendered).
    """
    text = strip_html_comments(text)
    for inner in re.findall(r"\{\{([^{}\n]*)\}\}", text):
        s = inner.strip()
        if s.startswith("."):
            continue
        if s in ALLOWED_LITERAL_TEMPLATES:
            continue
        return True
    return False


def has_vue_interpolation(text):
    """Detect a live {{...}} that Vue/VitePress would try to evaluate."""
    return "{{" in text and "}}" in text


def normalize_version(v):
    """'v1.2.3' -> '1.2.3'; tolerate surrounding quotes."""
    return v.strip().strip("'\"").lstrip("vV")


def html_to_md(href):
    href = href.split("#", 1)[0].split("?", 1)[0]
    if href.endswith("/"):
        return href + "index.md"
    if href.endswith(".html"):
        return href[:-5] + ".md"
    return None


def check_version_consistency(pid, block, doc_dir):
    """projects.js version vs index.md frontmatter version."""
    if not block:
        return
    m = re.search(r"version:\s*'([^']*)'", block)
    if not m:
        bad("projects.js 条目缺少 version 字段")
        return
    js_version = m.group(1).strip()
    index_path = doc_dir / "index.md"
    idx_version = frontmatter(index_path).get("version", "") if index_path.exists() else ""
    if not js_version:
        # 合法留空（如 rbump 版本由 tag 决定），但提示补全展示位。
        warn(f"projects.js version 为空；index.md 版本为 {idx_version or '(空)'}（如非刻意留空请补全）")
        return
    if not idx_version:
        bad(f"index.md frontmatter 缺少 version（projects.js 为 {js_version}）")
        return
    if normalize_version(js_version) != normalize_version(idx_version):
        bad(f"版本号不一致：projects.js={js_version}，index.md={idx_version}（以源码版本真源为准）")
    else:
        ok(f"版本号一致：{js_version}")


def check_link_consistency(pid, block, doc_dir):
    """Flag conflicting link values between projects.js and index.md frontmatter.

    Empty on either side is legal: detail-page buttons read frontmatter while
    home cards read projects.js, and a link only renders where a value exists.
    Only flag the case where BOTH sides provide a value and they disagree.
    """
    if not block:
        return
    index_path = doc_dir / "index.md"
    if not index_path.exists():
        return
    fm = frontmatter(index_path)
    for key in ("github", "download", "website"):
        js_match = re.search(r"\b" + key + r":\s*(?:'([^']*)'|\"([^\"]*)\")", block)
        js_val = (js_match.group(1) or js_match.group(2) or "").strip() if js_match else ""
        fm_val = (fm.get(key) or "").strip().strip("'\"")
        if js_val and fm_val and js_val != fm_val:
            bad(f"链接值冲突：{key} 两处都有值但不一致（projects.js={js_val}，index.md={fm_val}）")


def check_readme_coverage(pid, doc_dir):
    """README.md 文档中心必须链接四类目录下的全部专题文章。"""
    readme = doc_dir / "README.md"
    if not readme.exists():
        return  # 缺 README 已由主流程报错
    text = readme.read_text(encoding="utf-8")
    # 只认「文档分类」章节内的链接：同一篇可能在阅读路径/FAQ 里顺带提到，
    # 但文档中心的全量索引是「文档分类」表，必须在这里覆盖每一篇。
    cat_start = text.find("## 文档分类")
    cat_end = text.find("## 推荐阅读路径", cat_start + 1) if cat_start >= 0 else -1
    if cat_start >= 0 and cat_end > cat_start:
        text = text[cat_start:cat_end]
    linked = set(re.findall(r"\]\((/projects/[^)\s]+)\)", text))
    missing = []
    total = 0
    for category in categories_for(doc_dir):
        for article in sorted((doc_dir / category).glob("[0-9][0-9]-*.md")):
            total += 1
            href = f"/projects/{pid}/{category}/{article.stem}.html"
            if href not in linked:
                missing.append(href)
    if missing:
        for href in missing:
            bad(f"README.md 文档中心未链接文章：{href}")
    elif total:
        ok(f"README.md 文档中心覆盖全部 {total} 篇专题文章")


def check_article_numbering(pid, doc_dir):
    """每类文章编号必须从 01 连续、无跳号。"""
    for category in categories_for(doc_dir):
        articles = sorted((doc_dir / category).glob("[0-9][0-9]-*.md"))
        if not articles:
            continue
        nums = sorted(int(a.name[:2]) for a in articles)
        if nums != list(range(1, len(nums) + 1)):
            bad(f"{category}/ 文章编号不连续：{nums}，应为 1..{len(nums)}")
        else:
            ok(f"{category}/ 文章编号连续 01..{len(nums):02d}")


def check_dist_parity(pid, doc_dir):
    """构建产物 html 与源码 md 一一对应，检测 emptyOutDir:false 留下的旧产物。"""
    dist = ROOT / "docs" / ".vitepress" / "dist" / "projects" / pid
    if not dist.exists():
        return  # 主流程已 warn
    expected = {p.relative_to(doc_dir).with_suffix(".html").as_posix()
                for p in doc_dir.rglob("*.md")}
    actual = {p.relative_to(dist).as_posix() for p in dist.rglob("*.html")}
    stale = sorted(actual - expected)
    missing = sorted(expected - actual)
    for rel in stale:
        bad(f"dist 残留旧产物（源码已无对应 md，emptyOutDir:false 所致）：{rel}")
    if missing:
        warn(f"dist 缺 {len(missing)} 个产物（可能未重新构建）：{missing[:5]}")
    if not stale and not missing:
        ok(f"dist 产物与源码一一对应（{len(actual)} 篇）")


def check_detail_floor(pid, doc_dir):
    """结构性详尽度下限：防骨架文，不限制篇幅上限。

    只对四类专题文章生效。阈值取实测最薄值再留余量：行数、## 章节数、
    表格数下限，以及必备章节「注意事项」。代码块不设下限（架构类文章可无）。
    """
    for category in categories_for(doc_dir):
        for article in sorted((doc_dir / category).glob("[0-9][0-9]-*.md")):
            text = article.read_text(encoding="utf-8")
            lines = len(text.splitlines())
            h2_count = len(re.findall(r"^## ", text, re.M))
            tables = count_tables(text)
            reasons = []
            if lines < DETAIL_MIN_LINES:
                reasons.append(f"仅 {lines} 行 < {DETAIL_MIN_LINES}")
            if h2_count < DETAIL_MIN_H2:
                reasons.append(f"仅 {h2_count} 个 ## 章节 < {DETAIL_MIN_H2}")
            if tables < DETAIL_MIN_TABLES:
                reasons.append(f"仅 {tables} 张表格 < {DETAIL_MIN_TABLES}")
            for heading in DETAIL_REQUIRED_H2:
                if f"## {heading}" not in text:
                    reasons.append(f"缺必备章节 ## {heading}")
            if reasons:
                rel = article.relative_to(ROOT)
                bad(f"{rel} 详尽度不足：{'；'.join(reasons)}（见约定 4.0 节）")
    ok("四类专题文章达到详尽度结构下限")


# 标准协议名 → LICENSE 全文首行应包含的标识。用于「更改协议」后的一致性检查：
# 换了 openSource.license 却没换 LICENSE 全文 / 声明页协议名，应被捕获。
# 自定义协议名（如 MIT-2）不在表中，只查声明页是否提到该名字，不臆断全文首行。
STANDARD_LICENSE_HEADS = {
    "MIT": "MIT License",
    "Apache-2.0": "Apache License",
    "Apache-2": "Apache License",
    "GPL-3.0": "GNU GENERAL PUBLIC LICENSE",
    "GPL-2.0": "GNU GENERAL PUBLIC LICENSE",
    "BSD-3-Clause": "BSD 3-Clause",
    "MPL-2.0": "Mozilla Public License",
}


def check_license_dir(pid, doc_dir, has_open_source, license_name=""):
    """开源协议目录：项目配置了 openSource 时，LICENSE + PROJECT_NOTICE.md 必需。

    license/ 是固定文件名的法律文本目录，不走 NN-slug 编号、不参与详尽度下限，
    故独立于 CATEGORIES 检查；但 README 需有分类入口、index 需有导航链接。
    has_open_source 来自 projects.js 该项目条目的 openSource 字段——与 Hero 芯片、
    config.mjs 左树分组的显示条件一致：有配置才要求，无配置则跳过。
    license_name 同取自 openSource.license，用于协议一致性检查（防更改协议漏改）。
    """
    if not has_open_source:
        return
    ldir = doc_dir / LICENSE_DIR
    if not ldir.is_dir():
        bad(f"projects.js 已配置 openSource，但缺少必需目录 {LICENSE_DIR}/（开源协议）")
        return
    for name in LICENSE_FILES:
        if not (ldir / name).is_file():
            bad(f"{LICENSE_DIR}/ 缺少文件: {name}")

    notice = ldir / "PROJECT_NOTICE.md"
    if notice.is_file():
        fm = frontmatter(notice)
        for key, expected in (("layout", "DocLayout"), ("sidebar", "false"),
                              ("title", None), ("tagline", None),
                              ("parent", None), ("icon", None)):
            if key not in fm:
                bad(f"{LICENSE_DIR}/PROJECT_NOTICE.md frontmatter 缺少 {key}")
            elif expected and fm[key].strip("'\"") != expected:
                bad(f"{LICENSE_DIR}/PROJECT_NOTICE.md frontmatter {key} 应为 {expected}，实际 {fm[key]}")
        body = notice.read_text(encoding="utf-8")
        if not re.search(r"\[←\s*返回[^\]]*\]\(/projects/" + re.escape(pid) + r"/\)", body):
            bad(f"{LICENSE_DIR}/PROJECT_NOTICE.md 正文首行缺少 [← 返回] 链接")
        prose = strip_code_blocks(body)
        if re.search(r"^# ", prose, re.M):
            bad(f"{LICENSE_DIR}/PROJECT_NOTICE.md 正文含一级标题 #（应一律用 ##）")
        first_heading = next((ln for ln in prose.splitlines() if ln.startswith("#")), "")
        if first_heading and not first_heading.startswith("##"):
            bad(f"{LICENSE_DIR}/PROJECT_NOTICE.md 首个标题不是 ##: {first_heading}")
        # LICENSE 是非 md 文件、不会被 VitePress 单独发布，必须用代码片段导入把它渲染进协议页，
        # 否则用户看不到协议全文。路径 @ 指向 docs 根目录，不带 docs 前缀。
        snippet = f"<<< @/projects/{pid}/{LICENSE_DIR}/LICENSE"
        if snippet not in body:
            bad(f"{LICENSE_DIR}/PROJECT_NOTICE.md 缺少协议全文导入 `{snippet}`（LICENSE 不会被单独发布，必须内嵌展示）")
        elif f"@/docs/projects/{pid}" in body:
            bad(f"{LICENSE_DIR}/PROJECT_NOTICE.md 片段导入路径多了 docs 前缀（@ 已指向 docs 根目录）")
        # 协议一致性：openSource.license 改了，声明页正文与 LICENSE 全文也要跟着改
        if license_name:
            if license_name not in body:
                bad(f"{LICENSE_DIR}/PROJECT_NOTICE.md 正文未提到 openSource.license 指定的协议「{license_name}」（更改协议须同步声明页）")
            head_needle = STANDARD_LICENSE_HEADS.get(license_name)
            if head_needle:
                lic_file = ldir / "LICENSE"
                if lic_file.is_file():
                    lic_head = lic_file.read_text(encoding="utf-8", errors="replace")[:200]
                    if head_needle.lower() not in lic_head.lower():
                        bad(LICENSE_DIR + "/LICENSE 全文首部与协议「" + license_name
                            + "」不符（应含「" + head_needle + "」，更改协议须同步全文）")
        ok(f"{LICENSE_DIR}/PROJECT_NOTICE.md 为合规 DocLayout 声明页（含协议全文导入）")

    readme = doc_dir / "README.md"
    if readme.is_file() and "### 开源协议" not in readme.read_text(encoding="utf-8"):
        bad(f"README.md 文档中心缺少 {LICENSE_DIR}/ 分类入口（### 开源协议 小节）")
    index = doc_dir / "index.md"
    if index.is_file() and f"/projects/{pid}/{LICENSE_DIR}/" not in index.read_text(encoding="utf-8"):
        bad(f"index.md「文档导航」缺少 {LICENSE_DIR}/ 链接")


def check_vue_parse_risks(rel, body):
    """检测会被 Vue 编译器当成未闭合标签/插值的裸写法。

    扫描全部 md（含 deps.md / index.md），代码块、<code v-pre> 与行内代码中
    的写法是字面文本，先剔除再判断，避免误报。
    """
    prose = strip_code_blocks(body)
    prose = strip_vpre(prose)
    prose = strip_html_comments(prose)
    prose = strip_inline_code(prose)
    for tag in re.findall(r"<([A-Z][A-Za-z0-9_]*)>", prose):
        if tag == "Tip":
            bad(f"{rel} 使用了未注册的 <Tip>（改用 ::: tip 或 <p class=\"tip tip-<id>\">）")
        elif tag not in ALLOWED_ANGLE_TAGS:
            bad(f"{rel} 裸尖括号 <{tag}> 会被 Vue 当成标签导致构建失败（加反引号或 <code v-pre>）")
    if has_vue_interpolation(prose):
        bad(f"{rel} 裸 {{{{...}}}} 会被 Vue 当插值求值（配置字面量用 <code v-pre> 包裹）")


# UTF-8 双重编码乱码特征：中文 UTF-8 字节被按 Latin-1 解读后再以 UTF-8 存盘。
# 典型表现「本站」→「æ¬」：高位 Latin-1 字母（Ã..ÿ）后跟 C1 控制字符 U+0080..U+009F。
# 正常中文文档不会出现 C1 控制字符，故以此为零误报的判定信号。
MOJIBAKE_RE = re.compile(r"[\u00c0-\u00ff][\u0080-\u009f]")


def check_mojibake(rel, body):
    """检测 UTF-8 被按 Latin-1 解码后重新存盘产生的乱码（如「本站副本」→「æ¬ç«...」）。

    这类乱码含 C1 控制字符（U+0080..U+009F），正常文档不会出现，故零误报。
    报告时尝试无损逆转，给出原文提示便于修复。
    """
    m = MOJIBAKE_RE.search(body)
    if not m:
        return
    line_no = body[:m.start()].count("\n") + 1
    snippet = body[m.start():m.start() + 40].split("\n")[0]
    hint = ""
    try:
        fixed = snippet.encode("latin-1").decode("utf-8")
        hint = f"，可逆转为「{fixed.strip()}」"
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    bad(f"{rel} 第 {line_no} 行含 UTF-8/Latin-1 双重编码乱码「{snippet.strip()}」{hint}"
        "（写入脚本须显式 encoding='utf-8'，勿做 encode/decode 链式转换）")


def check_home_scatter():
    """首页项目图标散点坐标必须能容纳全部项目，不能重叠或越界。

    这是跨项目的全局检查：新增项目会让图标数量 +1，若坐标数组长度固定且
    用取模复用（scatter[i % scatter.length]），项目数超过坐标数时图标会完全
    重叠；若用裸索引 scatter[i]，越界会让 SSR 报 undefined 读取错误。
    正确做法是 scatterPoints 动态分配：手绘坐标不足时从网格挑最远空位补齐。
    """
    home = ROOT / "theme" / "components" / "HomeContent.vue"
    if not home.exists():
        warn("找不到 theme/components/HomeContent.vue，跳过首页图标散点检查")
        return
    src = home.read_text(encoding="utf-8")

    # 只取图标 v-for 绑定的坐标表达式（:style 里给 left/top 的那段），
    # 避免与 scatter 数组定义本身或无关代码混淆。
    style_exprs = re.findall(r":style=\"\{([^\"]*)\}\"", src)
    coord_exprs = [e for e in style_exprs if "left:" in e and "scatter" in e]
    if not coord_exprs:
        warn("HomeContent.vue 未找到基于 scatter 的图标坐标绑定，跳过散点检查")
        return

    joined = " ".join(coord_exprs)
    if re.search(r"scatter\[\s*i\s*%\s*scatter\.length\s*\]", joined):
        bad("HomeContent.vue 首页图标用 scatter[i % scatter.length] 取模复用坐标："
            "项目数超过坐标数时图标完全重叠；改用 scatterPoints 动态挑空位")
        return
    if re.search(r"scatter\[\s*i\s*\]", joined) and "scatterPoints" not in joined:
        bad("HomeContent.vue 首页图标用裸 scatter[i]：项目数超过坐标数会越界导致 SSR 报错；"
            "改用 scatterPoints 动态挑空位")
        return

    if "scatterPoints" not in src:
        bad("HomeContent.vue 缺少 scatterPoints 动态坐标分配：新增项目会导致图标重叠或越界")
        return
    ok("首页图标坐标为 scatterPoints 动态分配（可容纳任意项目数）")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    legacy = "--legacy" in sys.argv[1:]
    if len(args) != 1:
        print(__doc__)
        return 2
    pid = args[0]
    if ROOT is None:
        override = os.environ.get("HOMEPAGE_ROOT")
        hint = (f"HOMEPAGE_ROOT={override} 指向的目录缺少 docs/.vitepress/config.mjs 或 theme/data/projects.js"
                if override else
                "从脚本位置向上未找到同时含 docs/.vitepress/config.mjs 与 theme/data/projects.js 的目录")
        bad(f"无法定位 homepage 仓库根目录：{hint}（可设 HOMEPAGE_ROOT 显式指定）")
        return 2
    print(f"Validating project docs: {pid}  (root: {ROOT})")
    if legacy:
        warn("--legacy: 跳过四类文档结构检查、README 覆盖与编号检查")

    # 全局检查（与 pid 无关）：新增项目会让首页图标数 +1，坐标分配必须能容纳。
    check_home_scatter()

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
            check_vue_parse_risks(path.relative_to(ROOT).as_posix(), text)
            check_mojibake(path.relative_to(ROOT).as_posix(), text)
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
        for category in CATEGORIES:
            cat_dir = doc_dir / category
            if not cat_dir.is_dir():
                bad(f"缺少四类目录之一: {category}/")
                continue
            articles = sorted(cat_dir.glob("[0-9][0-9]-*.md"))
            if not articles:
                bad(f"{category}/ 下没有 NN-slug.md 文章")
            else:
                ok(f"{category}/ 有 {len(articles)} 篇文章")

        check_detail_floor(pid, doc_dir)
        # openSource 配置在 projects.js 项目条目上，与芯片/左树分组显示条件一致
        has_open_source = bool(block and re.search(r"\bopenSource\s*:", block))
        # 解析 openSource.license，用于协议一致性检查（防止「更改协议」漏改声明页/全文）
        lic_match = re.search(r"\bopenSource\s*:\s*\{[^}]*?\blicense\s*:\s*['\"]([^'\"]+)['\"]", block or "")
        license_name = lic_match.group(1) if lic_match else ""
        check_license_dir(pid, doc_dir, has_open_source, license_name)

        article_pages = [doc_dir / "README.md"]
        for category in categories_for(doc_dir):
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

        readme = doc_dir / "README.md"
        if not readme.exists():
            bad("缺少 README.md 文档中心（四类总索引）")
        else:
            text = readme.read_text(encoding="utf-8")
            for category in categories_for(doc_dir):
                if f"{category}/" not in text:
                    bad(f"README.md 文档中心缺少 {category}/ 分类入口")
            ok("README.md 文档中心包含四类入口" + ("（含组件）" if (doc_dir / "components").is_dir() else ""))

        index_text = (doc_dir / "index.md").read_text(encoding="utf-8") if (doc_dir / "index.md").exists() else ""
        for category in categories_for(doc_dir):
            if f"/projects/{pid}/{category}/" not in index_text:
                bad(f"index.md「文档导航」缺少 {category}/ 首篇链接")
        if "README.html" not in index_text:
            bad("index.md「文档导航」缺少文档中心 README.html 链接")

    # 新增的五项检查
    check_version_consistency(pid, block, doc_dir)
    check_link_consistency(pid, block, doc_dir)
    if not legacy and doc_dir.exists():
        check_readme_coverage(pid, doc_dir)
        check_article_numbering(pid, doc_dir)
    check_dist_parity(pid, doc_dir)

    dist = ROOT / "docs" / ".vitepress" / "dist" / "projects" / pid
    if not dist.exists():
        warn("未找到构建产物，请运行 npm run docs:build 后复验")

    print(f"\n结果: {len(failures)} 失败, {len(warnings)} 警告")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
