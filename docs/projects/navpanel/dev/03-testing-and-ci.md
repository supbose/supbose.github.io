---
layout: DocLayout
sidebar: false
title: '测试与 CI'
tagline: '后端 pytest、前端 node --test 与 push/PR/tag 三条门禁的分工、顺序与本地复现方法'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
stack: 'Python 3.11+ / FastAPI / TypeScript'
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

项目有两层测试：**后端 pytest**（接口与安全逻辑）和**前端 node --test**（真实 DOM 行为），中间用一条冒烟链路把两者串到真实服务上。CI 在 push / PR / tag 三种场景执行不同门禁，流水线定义在 `.cnb.yml`。

两套用例分别落在 `tests/` 与 `frontend/tests/`。`conftest.py` 为每个后端用例准备独立临时 SQLite 与临时数据目录，不碰 `.env` 里的数据库——本地跑测试不会污染开发库。

## 核心特性

- **测试互相隔离** — 每个用例一套临时 SQLite + 临时数据目录，用 `TestClient` 在进程内打接口，不需要启动外部服务。
- **前后端契约断言** — 部分测试直接断言前端契约（按钮 id、排序入口未被删除），避免「后端改了、前端没跟上」。
- **冒烟跑真实服务** — `scripts/dev.py test` 起带临时数据目录的真实服务，先跑 Redis 自检，再跑 `scripts/smoke.py` 全链路断言与 pytest。
- **前端 DOM 测试** — happy-dom 构造真实 DOM，覆盖面板交互、后台模块、可访问性；纯函数（如 `sharedPanels.autoOpenShareUrl`）直接单测边界条件。
- **三触发 CI 各有门禁** — push 走质量门禁，PR 走同一套但不豁免 beta，手工 tag 才构建并推送镜像。
- **镜像健康检查** — tag 流水线起容器轮询 `/api/health`，失败时输出最后 30 行日志再中止。
- **产物先校验再重建** — `scripts/check_frontend.py` 在 `build:html` 之前校验仓库里提交的 `dist/html`，顺序反了校验就永远通过。

## 目录与职责

### 后端测试

```bash
pip install -r requirements-dev.txt
python -m pytest -q tests
```

- `tests/` 约 60 个文件，按领域拆分：认证、分组/卡片、书签、配置、数据库转换/导入/备份、图标与 SSRF、缓存头、迁移、HSTS、客户端 IP、日志、发布脚本、CI 配置等；
- 使用 FastAPI `TestClient`，不需要启动外部服务；
- `conftest.py` 为每个测试准备**独立临时 SQLite** 与临时数据目录，不碰 `.env` 里的数据库；
- 部分测试直接断言前端契约（按钮 id、排序入口未被删除），避免“后端改了、前端没跟上”。

常用单测入口：

```bash
python -m pytest -q tests/test_auth.py
python -m pytest -q tests/test_db_migrations.py
python -m pytest -q tests/test_icon_ssrf.py tests/test_input_hardening.py
```

### 冒烟测试

`scripts/dev.py test` 会：

1. 起一个带**临时数据目录**的服务；
2. 先跑 Redis 自检（未配置跳过，配置了但连不上直接终止）；
3. 跑 `scripts/smoke.py` 的全链路断言；
4. 跑 pytest；
5. 不带 `--ci` 时保持服务运行并打印预览地址，`--ci` 则自动退出。

```bash
python scripts/dev.py test
python scripts/dev.py test --ci
python scripts/dev.py test --redis-url redis://127.0.0.1:6379/0 --ci
```

冒烟覆盖：

- 健康检查、静态资源、安全响应头、未登录拦截；
- 错误口令、登录、登录失败限流；
- 改密后旧 token 失效；
- 分组/卡片 CRUD、排序、编辑、删除；
- 图标库上传/单删/批删；
- SSRF 拦截（回环 + 云元数据地址）；
- 访客默认可看、公开面板脱敏、关闭访客后被拒、重新开启恢复；
- 搜索框开关与访客视图同步；
- 真实 favicon 抓取与回源（网络不可达时该项自动跳过）。

对已运行的服务可直接：

```bash
python scripts/smoke.py http://127.0.0.1:10000
```

> 冒烟会写入测试数据，请对独立测试库运行；SQLite 用 `dev.py test` 的临时目录最安全。MySQL/PostgreSQL 请指定独立测试库并在每轮前清空。

### 前端测试

```bash
npm run test:frontend     # node --test frontend/tests/*.test.ts
npm run typecheck         # 源码类型检查
npm run typecheck:test    # 测试代码类型检查
```

- 运行环境是 happy-dom，构造真实 DOM；
- 覆盖面板交互（排序、拖拽、批量、折叠、搜索、返回顶部、快捷键）、后台模块、可访问性、启动与共享面板判定；
- 纯函数（如 `sharedPanels.autoOpenShareUrl`）直接单测边界条件。

新增前端行为时，优先补一个可断言的测试，再改实现。

### 测试策略

| 层 | 关注点 | 不覆盖 |
| --- | --- | --- |
| 单元/接口测试 | 权限、校验、迁移、SSRF、缓存头、路径穿越 | 真实浏览器渲染 |
| 冒烟 | 端到端主链路、开关联动、跨接口一致性 | 精细 UI 交互 |
| 前端测试 | DOM 行为、键盘/焦点、模块状态 | 真实网络与后端 |
| CI 镜像 | 构建、启动、健康检查 | 业务数据正确性 |

真实浏览器渲染、跨浏览器兼容、反向代理行为需要人工或独立 E2E 工具验证，不在当前 CI 范围内。

## CI 流水线

配置文件 `.cnb.yml`，三种触发：

### push（分支推送）

`quality-gate` 阶段：

1. 准备 Python venv，装 `requirements.txt` + `requirements-dev.txt`（带 constraints）；
2. `pnpm install --frozen-lockfile`；
3. `pnpm run typecheck`；
4. `pnpm run typecheck:test`；
5. `pnpm run test:frontend`；
6. `pytest -q`；
7. `scripts/check_frontend.py`（**在重建之前**校验仓库里提交的 `dist/html`）；
8. `pnpm run build:html`（重建供后续使用）。

**beta 版本跳过门禁**：`package.json` 的 `version` 含 `beta` 时，各 stage 的 `if` 不成立，直接跳过。这是项目约定。

> 第 7 步必须在第 8 步之前：先校验仓库产物，再重建。顺序反了会让旧产物被重建覆盖，校验永远通过而镜像仍发布旧前端。

### pull_request

同样的门禁，但**不做 beta 豁免**：所有 PR 都跑完整检查。

### 手工 tag（发布镜像）

1. 与 push 等价的全量门禁（版本号或 tag 含 `beta` 时跳过镜像部分）；
2. 发布前校验：镜像 tag 非空、只含 `[A-Za-z0-9._-]`、`dist/html/index.html` 存在；
3. `docker login`（token 走 stdin，不进命令行）；
4. `docker build`；
5. **镜像健康检查**：起容器轮询 `/api/health`，失败时输出最后 30 行日志；
6. `docker push`。

beta 版本只跑代码检查，不构建/推送镜像。

## 快速上手

### 本地复现 CI

```bash
# 后端
python -m pytest -q

# 前端
pnpm install --frozen-lockfile
pnpm run typecheck && pnpm run typecheck:test
pnpm run test:frontend

# 产物同步
python scripts/check_frontend.py
pnpm run build:html
python scripts/check_frontend.py   # 重建后仍应通过
```

### 发布前检查

```bash
python scripts/check_frontend.py     # 产物齐备且新鲜
python scripts/make_release.py --stage-dir dist/publish --base-url https://example.com/navpanel/
```

- 发布包含 `install.sh`、`navpanel.tar.gz`、`SHA256SUMS`、`VERSION`；
- 上传用二进制模式，避免 CRLF；
- 用 `VERSION` 里的 `sha256` 核对线上文件。

## 配置

| 项 | 取值 | 说明 |
| --- | --- | --- |
| 流水线定义 | `.cnb.yml` | push / pull_request / 手工 tag 三种触发 |
| 测试依赖 | `requirements-dev.txt` | 在 `requirements.txt` 之上补 pytest 等测试依赖 |
| 冒烟退出方式 | `--ci` | 不带时保留服务并打印预览地址，带上跑完自动退出 |
| 冒烟 Redis | `--redis-url redis://…` | 不传跳过 Redis 自检；传了但连不上直接终止 |
| beta 豁免 | `package.json` 的 `version` 含 `beta` | push / tag 场景各 stage 的 `if` 不成立，直接跳过 |
| 发布产物目录 | `--stage-dir dist/publish` | `make_release.py` 输出位置，`--base-url` 决定下载地址 |

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么 push 流水线里校验产物要在重建之前？</h4>
    <p><code>check_frontend.py</code> 检查的是仓库里提交的 <code>dist/html</code>。先跑 <code>build:html</code> 会把旧产物覆盖成新的，校验永远通过，而镜像发布的仍是旧前端。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 PR 不豁免 beta？</h4>
    <p>push 与 tag 允许 beta 版本跳过门禁（项目约定），PR 一律跑完整检查，避免 beta 分支的回归混进主干。</p>
  </div>
  <div class="faq-item">
    <h4>冒烟会不会污染数据？</h4>
    <p>会写入测试数据。请对独立测试库运行；SQLite 用 <code>dev.py test</code> 的临时目录最安全，MySQL/PostgreSQL 需指定独立测试库并在每轮前清空。</p>
  </div>
</div>

- **CI 不覆盖真实浏览器**：渲染、跨浏览器兼容、反向代理行为需要人工或独立 E2E 工具验证。
- **镜像健康检查只看启动**：容器能应答 `/api/health` 不代表业务数据正确，业务回归靠冒烟与接口测试。
- **上传发布物用二进制模式**：文本模式会把换行改成 CRLF，`sha256` 核对立即失败。
- **新增前端行为先补测试**：可断言的行为优先落测试，再改实现。