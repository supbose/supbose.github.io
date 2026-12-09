---
title: '第三方依赖'
tagline: '导航网站各构建单元的第三方依赖清单（库 | 版本 | 协议 | 用途）'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 导航网站](/projects/navpanel/)

本页汇总 NavPanel 各构建单元（FastAPI 后端 `app/`、TypeScript 前端 `frontend/`）的第三方依赖清单。版本口径：Python 依赖逐字取自 `requirements.txt` / `requirements-dev.txt` / `constraints.txt`，Node 依赖取自根 `package.json` 与 `pnpm-lock.yaml`；协议列为 SPDX 标识。

## FastAPI 后端（app/）

#### 直接依赖（requirements.txt，固定版本）

| 库 | 版本 | 协议 | 用途 |
|---|---|---|---|
| fastapi | 0.165.0 | MIT | Web 框架：路由、依赖注入、中间件 |
| uvicorn[standard] | 0.54.0 | BSD-3-Clause | ASGI 服务器，standard 附带 httptools / watchfiles / websockets 等 |
| SQLAlchemy | 2.1.9 | MIT | ORM 与数据库抽象（默认 SQLite，可切 MySQL/PostgreSQL） |
| httpx | 0.28.1 | BSD-3-Clause | 图标抓取与内部 HTTP 请求 |
| Pillow | 13.0.0 | MIT-CMU | 位图图标解码、缩放为 64×64 PNG |
| resvg-py | 0.5.0 | MIT | SVG 栅格化（不执行脚本、不加载外链，防存储型 XSS） |
| python-multipart | 0.0.34 | Apache-2.0 | multipart 表单解析（书签 / 图标 / 背景图上传） |

#### 测试依赖（requirements-dev.txt，生产镜像不安装）

| 库 | 版本 | 协议 | 用途 |
|---|---|---|---|
| pytest | 8.4.2 | MIT | 单元测试（TestClient，不需要启动服务） |
| PyYAML | 6.0.4 | MIT | CI 流水线配置解析与校验 |

#### 关键传递依赖（constraints.txt 锁定版本）

安装命令 `pip install -c constraints.txt -r requirements.txt` 时随之固定；只约束运行/测试实际用到的传递依赖：

| 库 | 版本 | 协议 | 用途 |
|---|---|---|---|
| starlette | 1.10.0 | BSD-3-Clause | FastAPI 的 ASGI 基础层（路由、静态文件、中间件） |
| pydantic / pydantic_core | 2.14.4 / 2.50.5 | MIT | 请求响应模型校验（`app/schemas.py`） |
| anyio | 4.16.0 | MIT | 异步运行时抽象（starlette / httpx 依赖） |
| h11 | 0.16.0 | MIT | HTTP/1.1 协议实现（uvicorn） |
| httpcore | 1.0.9 | BSD-3-Clause | httpx 底层传输（图标抓取） |
| certifi | 2026.11.20 | MPL-2.0 | HTTPS 请求的 CA 根证书 |
| idna | 3.20 | BSD-3-Clause | 国际化域名编码（URL 解析） |
| click | 8.5.1 | BSD-3-Clause | uvicorn 命令行入口 |
| httptools | 0.9.0 | MIT | 高性能 HTTP 解析器（uvicorn standard 可选加速） |
| watchfiles | 1.3.0 | MIT | `--reload` 热重载文件监听 |
| websockets | 17.4 | BSD-3-Clause | uvicorn standard 的 WebSocket 支持 |
| python-dotenv | 1.2.4 | BSD-3-Clause | uvicorn standard 附带的 .env 加载（应用自身用 `app/config.py` 的极简读取，不依赖它） |
| typing_extensions / annotated-types / annotated-doc | 4.16.0 / 0.8.0 / 0.0.7 | PSF-2.0 / MIT / MIT | pydantic / FastAPI 的类型与注解支撑 |
| colorama | 0.4.6 | BSD-3-Clause | click 的 Windows 终端着色 |

#### 可选驱动（按需安装，不在固定清单内）

| 能力 | 安装 | 协议 | 启用方式 |
|---|---|---|---|
| MySQL | `pip install pymysql` | MIT | `NAVPANEL_DATABASE_URL=mysql+pymysql://…` |
| PostgreSQL | `pip install "psycopg[binary]"` | LGPL-3.0-only | `NAVPANEL_DATABASE_URL=postgresql+psycopg://…` |
| Redis | `pip install redis` | MIT | `NAVPANEL_REDIS_URL=redis://…` |

## TypeScript 前端（frontend/）

运行时零依赖；以下全部是构建 / 测试工具链。直接依赖版本与根 `package.json` 逐字一致，传递依赖版本取自 `pnpm-lock.yaml`（lockfileVersion 9.0）。

#### 直接依赖（devDependencies）

| 库 | 版本 | 协议 | 用途 |
|---|---|---|---|
| vite | 5.4.21 | MIT | 构建工具与 dev server（三入口固定文件名产物） |
| typescript | 5.9.3 | Apache-2.0 | 类型检查（`typecheck` / `typecheck:test`，CI 门禁） |
| less | 4.9.1 | Apache-2.0 | CSS 预处理器（三页各自样式 + 全局变量/mixin 注入） |
| happy-dom | 20.8.4 | MIT | 前端行为测试的真实 DOM 环境（`node --test`） |
| @types/node | 22.18.6 | MIT | Node API 类型（vite.config.ts 使用 node:fs 等） |

#### 关键传递依赖（pnpm-lock.yaml）

| 库 | 版本 | 协议 | 用途 |
|---|---|---|---|
| esbuild | 0.21.5 | MIT | Vite 的 TS 转译与压缩引擎 |
| rollup | 4.68.8 | MIT | Vite 生产打包器（三入口单文件产物） |
| postcss | 8.5.33 | MIT | Vite CSS 处理管线 |
| nanoid / picocolors / source-map-js | 3.3.20 / 1.1.1 / 1.2.4 | MIT / ISC / BSD-3-Clause | postcss 的 ID 生成、终端着色、源码映射 |
| copy-anything / parse-node-version | 3.0.5 / 1.0.1 | MIT | less 的深拷贝与 Node 版本解析 |
| ws | 8.23.1 | MIT | happy-dom 的 WebSocket 模拟 |
| whatwg-mimetype / entities | 3.0.0 / 7.0.1 | MIT / BSD-2-Clause | happy-dom 的 MIME 解析与实体编解码 |
