---
layout: DocLayout
sidebar: false
title: '脚本与命令'
tagline: 'npm scripts 与 scripts/*.py 的用法、参数、退出码'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
stack: 'Node.js / Python 3.11+ / Vite'
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

仓库有两套命令入口：**npm scripts**（前端构建、测试、启动）和 **`scripts/*.py`**（后端启动、冒烟、备份、发布）。`package.json` 只做薄封装，真正的动作都在 Python 脚本与 Vite / tsc 里；同一个动作两套入口等价，按环境就近选一种。

脚本默认在项目根目录执行。`scripts/dev.py` 会在执行动作前确保 `.venv` 就绪，因此 `serve`、`test`、`redis` 三个动作不必事先激活虚拟环境；`serve_html.py`、`auto_backup.py` 面向生产或定时任务，用当前解释器直接运行。

## 核心特性

- **双入口分层** — npm scripts 转发到 `scripts/start.py`、`dev.py serve`、`dev.py test`、`make_release.py`；构建与类型检查直接调 Vite、tsc、`node --test`
- **venv 自举** — `scripts/dev.py` 先确保 `.venv` 与依赖就绪，再执行 `serve` / `test` / `redis` 三个动作，Windows / macOS / Linux 同一条命令
- **构建门禁** — `build:html` 先跑 `typecheck`，类型错误直接终止构建；`check_frontend.py` 校验产物齐备与新鲜度，失败退出码 1 可直接接 CI
- **冒烟覆盖真实链路** — `smoke.py` 对已运行服务断言健康检查、登录限流、CRUD、SSRF 拦截、访客脱敏等 15 类行为
- **发布打包自校验** — `make_release.py` 打包前先 `npm run build:html`，`install.sh` 第 3、4 行注入源码包地址与 SHA256，安装时默认校验
- **运维不经过 HTTP** — `auto_backup.py` 由 systemd timer / cron 调用，不需要管理员口令

## npm scripts

| 命令 | 等价 | 用途 |
| --- | --- | --- |
| `npm run dev` | `python scripts/start.py` | 开发模式：后端热重载 + Vite（5173），Vite 代理 `/api`、`/icons`、`/backgrounds` |
| `npm run dev:html` | `vite --config frontend/vite.config.ts` | 只起前端开发服务器（需要后端另行启动） |
| `npm run build:html` | 三次 `vite build --mode app/admin/database` | 生产构建，产物写入 `dist/html` |
| `npm run build:html:check` | `python scripts/check_frontend.py` | 校验产物齐备且不比源码旧；CI/发布前置 |
| `npm run start` | `python scripts/dev.py serve` | 跨平台启动（自动建 venv、装依赖、清理端口） |
| `npm run start:html` | `python scripts/serve_html.py` | 生产形态启动：读产物、单 worker、启动前校验 |
| `npm run test` | `python scripts/dev.py test` | 起临时服务跑冒烟，再跑 pytest |
| `npm run test:all` | `dev.py test --ci` + 前端测试 | CI 全量 |
| `npm run test:frontend` | `node --test frontend/tests/*.test.ts` | 前端（happy-dom）行为测试 |
| `npm run typecheck` | `tsc -p frontend/tsconfig.json --noEmit` | 源码类型检查 |
| `npm run typecheck:test` | `tsc -p frontend/tsconfig.test.json --noEmit` | 测试代码类型检查 |
| `npm run package:release` | `python scripts/make_release.py` | 打一键安装包与发布目录 |

`build:html` 会先跑 `typecheck`；类型错误会直接终止构建。

## dev.py 开发入口

跨平台入口，负责“确保 `.venv` 就绪”后再执行动作：

```bash
python scripts/dev.py serve   # 启动 uvicorn（带 --reload）
python scripts/dev.py test    # 起临时服务跑冒烟 + pytest
python scripts/dev.py redis   # Redis 连通性与能力自检
```

`serve` / `test` 支持：

| 参数 | 等价环境变量 | 说明 |
| --- | --- | --- |
| `--redis-url URL` | `NAVPANEL_REDIS_URL` | 启用缓存/限流/令牌存储 |
| `--cache-ttl N` | `NAVPANEL_CACHE_TTL_SECONDS` | 面板缓存秒数 |
| `--icon-limit N` | `NAVPANEL_ICON_FETCH_LIMIT` | 每 IP 每小时图标抓取上限 |

`test` 默认**忽略** `.env` 里的 Redis，避免共享 Redis 的残留限流计数污染结果；需要连 Redis 验证时显式传 `--redis-url`。`test --ci` 测试完自动退出，不带 `--ci` 时服务保持运行并打印预览地址。

## serve_html.py 生产启动

读 `dist/html`、单 worker、无热重载：

```bash
python scripts/serve_html.py --host 127.0.0.1 --port 8000
```

| 参数 | 说明 |
| --- | --- |
| `--host` | 默认 `127.0.0.1`；前面挂反代时保持 |
| `--port` | 默认 `PORT` 或 `8000` |
| `--web-dir` | 指定产物目录（等价 `NAVPANEL_WEB_DIR`） |
| `--source` | 源码目录，默认 `frontend/`，用于新鲜度校验 |
| `--no-check` | 跳过产物与源码同步校验（发布包不含 `frontend/` 时用） |
| `--reload` | 本地预览用；生产不要开 |

产物缺失或过期时直接退出（码 1），不会带旧前端上线。

## start.py 开发模式

一键启动开发环境：

```bash
python scripts/start.py --api-port 8001 --web-port 5174
```

- 后端调用 `dev.py serve`；
- 首选端口不可绑定时自动改用 `8100~8119` 中第一个可用端口，Vite 代理同步跟随；
- 任一进程退出或 `Ctrl+C`，两个进程一起结束。

## smoke.py 冒烟测试

对**已运行**的服务跑完整链路：

```bash
python scripts/smoke.py http://127.0.0.1:8000
```

- 管理员口令取 `NAVPANEL_ADMIN_PASSWORD`（默认 `Test123456`）；
- 覆盖：健康检查、静态资源、安全响应头、未登录拦截、错误口令、登录、登录失败限流、改密吊销旧 token、分组/卡片 CRUD 与排序、图标库上传/单删/批删、SSRF 拦截（回环 + 云元数据地址）、访客开关、公开面板脱敏、搜索框同步、真实 favicon 抓取（网络不可达时跳过）；
- 会写入测试数据，请对独立测试库运行；SQLite 场景建议直接用 `dev.py test`（临时数据目录）。

## redis_check.py Redis 自检

复用 `app/cache.py` 的真实实现：

```bash
python scripts/redis_check.py                        # 读 NAVPANEL_REDIS_URL / .env
python scripts/redis_check.py redis://127.0.0.1:6379/0
```

逐项验证：连接与 PING、面板缓存读写与写后失效、图标限流（放行 N 次后拒绝）、令牌写入/校验/登出吊销；测试键结束时清理。

| 退出码 | 含义 |
| --- | --- |
| `0` | 全部通过 |
| `1` | 连接或检查失败 |
| `2` | 未配置 Redis（能力关闭） |

## check_frontend.py 产物校验

```bash
python scripts/check_frontend.py
python scripts/check_frontend.py --no-freshness --quiet
```

- 校验 `dist/html` 是否齐备（固定产物清单）；
- 默认还比对“源码树最新 mtime vs 产物树最早 mtime”，源码更新则视为需要重建；
- `--no-freshness` 只校验齐备（发布包不带源码时用）；
- `--quiet` 只在失败时输出；
- 失败退出码 1，可直接接 CI。

## make_release.py 打包发布

打包一键安装包与发布目录：

```bash
# 版本化目录：dist/release/<name>-<version>/
python scripts/make_release.py

# 固定发布目录：dist/publish/，顶层同名覆盖即升级
python scripts/make_release.py --stage-dir dist/publish --base-url https://example.com/navpanel/
```

| 参数 | 说明 |
| --- | --- |
| `--name` | 项目名，默认 `NavPanel` 对应的包名 |
| `--version` | 版本号，默认取 `package.json` |
| `--base-url` | 固定托管前缀，用于推导 `install.sh` 与源码包地址 |
| `--install-url` / `--archive-url` | 直接指定两个对外地址（优先于 `--base-url`） |
| `--stage-dir` | 固定发布目录（如 `dist/publish`） |
| `--out-dir` | 版本化产物根目录，默认 `dist/release` |
| `--zip` | 额外生成 zip |
| `--no-stable` | 不生成固定名副本，只出带版本号的包 |
| `--strict` | 工作区有未提交改动时直接失败 |
| `--force` | 版本化目录已存在时覆盖 |

打包前会先 `npm run build:html`；源码包内含 `dist/html` 产物与 `frontend/` 源码，**不含** `tests/` 与任何 `.md` 文档。`install.sh` 第 3、4 行会注入源码包地址与 SHA256，安装时默认校验。

发布目录包含：`install.sh`、`navpanel.tar.gz`（固定名）、`<name>-<version>.tar.gz`、`SHA256SUMS`、`VERSION`；固定目录下带版本号的包归档在 `archive/<版本>/`。

## auto_backup.py 定时备份

由 systemd timer / cron 调用，不经过 HTTP 与管理员口令：

```bash
python scripts/auto_backup.py
python scripts/auto_backup.py --keep 14
```

- 创建一份全库快照（`kind=snapshot`）；
- `--keep N` 只保留最近 N 份普通快照，默认 14；
- `pre-restore`（回滚前安全副本）**永不自动删除**。

## import_navpanel.py 批量导入

按批次导入导航数据（适合从其他系统整理后灌入）：

```bash
python scripts/import_navpanel.py data/import --dry-run
python scripts/import_navpanel.py bookmarks.json
```

JSON 结构（一个文件对应一个分组）：

```json
{
  "group": "常用",
  "items": [
    {"title": "GitHub", "url": "https://github.com", "description": "", "icon": "https://..."}
  ]
}
```

规则：分组按标题复用，不存在才新建（追加到末尾）；同分组内 URL 相同的卡片跳过；可重复执行；`--dry-run` 只统计不写库。

## gen_favicon.py 图标生成

用 Pillow 纯几何绘制站点图标（不依赖字体）：

```bash
python scripts/gen_favicon.py
python scripts/gen_favicon.py --bg '#1E40AF' --shade '#BFD7FF'
python scripts/gen_favicon.py --out /tmp/icon.ico
```

生成 `frontend/public/favicon.ico`；改完需 `npm run build:html` 才会更新到 `dist/html`。

## 常用命令组合

```bash
# 本地从零到可访问
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
npm install && npm run build:html
python scripts/serve_html.py

# 提交前自检
npm run typecheck && npm run typecheck:test
npm run test:frontend
python -m pytest -q tests
python scripts/check_frontend.py

# 发布
python scripts/make_release.py --stage-dir dist/publish --base-url https://example.com/navpanel/
```

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么 <code>npm run test</code> 默认不连 Redis？</h4>
    <p><code>dev.py test</code> 会忽略 <code>.env</code> 里的 <code>NAVPANEL_REDIS_URL</code>，避免共享 Redis 上残留的限流计数与缓存污染断言结果；要验证 Redis 链路时显式传 <code>--redis-url</code>。</p>
  </div>
  <div class="faq-item">
    <h4><code>serve_html.py</code> 启动即退出（码 1）是怎么回事？</h4>
    <p>启动前的产物校验没通过：<code>dist/html</code> 缺失或比 <code>frontend/</code> 旧。先跑 <code>npm run build:html</code>；发布包不带源码时用 <code>--no-check</code> 跳过同步校验。</p>
  </div>
  <div class="faq-item">
    <h4><code>smoke.py</code> 能在生产库上跑吗？</h4>
    <p>不能。它会对目标环境写入测试数据，必须指向独立测试库；SQLite 场景直接用 <code>dev.py test</code>，它起临时数据目录。</p>
  </div>
  <div class="faq-item">
    <h4>发布包里为什么没有 <code>tests/</code> 和 <code>.md</code> 文档？</h4>
    <p><code>make_release.py</code> 的源码包只收 <code>dist/html</code> 与 <code>frontend/</code>，<code>tests/</code> 与 <code>.md</code> 文档不进运行包。</p>
  </div>
  <div class="faq-item">
    <h4>改了 <code>favicon</code> 为什么不生效？</h4>
    <p>脚本只写 <code>frontend/public/favicon.ico</code>，站点下发的是 <code>dist/html</code> 里的副本，需要重新 <code>npm run build:html</code>。</p>
  </div>
</div>