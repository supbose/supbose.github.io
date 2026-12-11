---
layout: DocLayout
sidebar: false
title: '后端服务 (musicdl-server)'
tagline: 'Flask + musicdl 本机 HTTP 服务：搜索、下载、测速、转码、自定义音源，产出 qsm-server.exe'
parent: '/projects/qsm/'
icon: /icons/qsm.svg
stack: 'Python 3.14 / Flask / musicdl / waitress'
---

## 介绍

musicdl-server（[cnb.cool/supbose/python/musicdl-server](https://cnb.cool/supbose/python/musicdl-server)）是 QSM 的业务核心：一个只监听 `127.0.0.1:52341` 的本机 Flask 服务，用 [musicdl](https://pypi.org/project/musicdl/) 聚合 60+ 国内外音乐平台，对外提供搜索、歌单解析、下载、测速、播放缓存、转码、自定义音源与配置的 HTTP API（含 SSE 流式接口），供桌面客户端或本机任意程序调用。

当前采用 `src-modular/` 目录的模块化实现（由 3700+ 行单文件 `src/server.py` 按职责重构，接口逐字等价，有 `verify_parity.py` 自动比对守护）：

- **入口** `src-modular/app.py`：只做初始化与启动，业务全部在 `qsm_server` 包内
- **分层**：`routes/`（11 个蓝图，只解析请求组装响应）→ 领域层（speedtest / cache / history / transcode / quality / music…）→ 基础层（bootstrap / conn / config / security / sse）
- **运行形态**三种：源码 `py -3.14 src-modular/app.py`；PyInstaller 单文件 `qsm-server.exe` 直接运行；NSSM 包装为 Windows 服务 `QsmMusicDlServer`（SYSTEM 账户）
- 服务版本号 `SERVER_VERSION = 1.1.6`（build.py 打包时自动从仓库根 package.json 注入），经 `/api/health` 下发；接口契约版本 `api_version = 2`

## 核心特性

### HTTP API 一览

| 分组 | 接口 | 说明 |
| --- | --- | --- |
| 健康与源 | `GET /api/health` | `ok`、`sources_count`、`api_version`、`version`、`musicdl_version` |
| | `GET /api/sources` | 全部源 + 国内/海外分区 + 推荐默认源 + 自定义源 labels/custom/custom_groups |
| 搜索 | `POST /api/search`（SSE） | 多源并发搜索；`keyword` 必填，`sources` 缺省回落咪咕/网易云/QQ/酷我/千千 5 源，`quality` 缺省 `128` |
| | `POST /api/search/suggest` | 搜索联想词（直连酷我热词，失败静默返回空列表） |
| | `POST /api/parse_playlist` | 解析歌单分享链接 |
| 下载 | `POST /api/download`（SSE） | 批量下载，条目原样回传搜索结果；逐首批量结算推 `item`，完成自动搬运目标目录 |
| 测速 | `POST /api/speedtest`（SSE） | 手动测速，`region`（domestic/overseas/all）或显式 `sources` |
| | `GET /api/speedtest/summary` | 最近一轮结果与运行状态，毫秒级只读 |
| 缓存 | `GET /api/cache-file` | 播放缓存下发（Range + `.part` 半成品回退，即点即放的音频源） |
| | `GET/DELETE /api/local-file` | 已下载文件直读 / 删除（白名单路径） |
| | `GET /api/cache-stat` · `POST /api/cache-clean` · `POST /api/cache-release` | 缓存统计 / 清空 / 释放 |
| 历史 | `GET/DELETE /api/history` · `DELETE /api/history/<id>` | 下载历史（SQLite，分页查询、删除） |
| 转码 | `POST /api/transcode` · `GET /api/transcode/tasks` · `POST /api/transcode/files` 等 10 个 | 任务提交 / 排队 / 重试 / 取消 / 产物与缩略图 |
| 配置 | `GET/POST /api/settings` | 下载目录、测速范围等，支持部分更新；目标目录保存前实际写探测文件验证可写 |
| 自定义音源 | `/api/custom-sources` 系列 11 个 | 导入 / 启停 / 改名 / 删除 / 在线导入 / 社区仓库同步 / 代理池管理 |
| 系统 | `POST /api/open-folder` · `POST /api/open-folder/claim` | 资源管理器定位（Session 0 服务模式下入队等认领） |

SSE 接口以 `data: <JSON>` 事件流推送进度、`data: [DONE]` 结束；参数校验失败走普通 JSON 400，流内错误走 `{type:"error"}` 事件；单源失败不影响其他源。

### 音质双层控制

第一层在搜索阶段裁剪各源音质档位表并禁用第三方无损快捷分支；第二层对结果按「大小×8÷时长」估算码率做硬校验（容差 12% + 8kbps），超限丢弃计入 `dropped`；目标档全无时按 `128 → 320 → highest` 阶梯降级重搜并打 `quality_fallback` 标记。

### 后台任务（进程级，runner 启动）

- **自动测速**：每 24 小时一轮（有搜索/下载进行中则延后 10 分钟再看），结果原子写 `speedtest.json`，客户端启动只读结果不等待
- **播放缓存 TTL**：条目满 `cache_ttl_hours`（默认 24h）失效，后台每小时扫描回收；另有容量上限（默认 500MB）按最旧优先清理，下载中的 `.part` 不参与 LRU
- **musicdl 预热**：启动即后台构造默认源组合、加载自定义源、社区仓库自检，保证首次搜索与 `/api/health` 秒回

### 安全模型

只监听回环；全局 `before_request` 依次做 Host 白名单（防 DNS rebinding）与 Origin 正则白名单（只放行 localhost 系与 tauri origin，防跨站 CSRF——CORS 头只管读响应，闸门是 guard_origin）；文件操作路径走白名单（下载根 / 缓存 / 目标目录 / 转码产物）；启动期清空系统代理环境变量并置 `NO_PROXY=*`，仅 `QSM_PROXY` 显式生效。

## 使用场景

- 随 QSM 桌面客户端分发：`qsm-server.exe` 与 `qsm.exe` 同目录，由壳自动拉起
- 独立常驻服务：NSSM 注册 `QsmMusicDlServer`（SYSTEM、开机自启、崩溃重启、stdout 日志重定向）
- 本机程序复用音乐聚合能力：直接调用 REST/SSE API（无需认证）
- Linux 部署：源码运行，数据目录 `~/.qsm`（见仓库《Linux启动服务.md》）

## 快速上手

### 源码运行（Python 3.14）

```bash
# 装依赖（仓库依赖装在 Python 3.14 上，用 Windows 自带 py launcher 锁版本）
py -3.14 -m pip install -r requirements.txt

# 起服务（默认 127.0.0.1:52341；BACKEND_PORT 可临时改端口，QSM_DATA_DIR 可指定独立数据目录）
py -3.14 src-modular/app.py

# 验证
curl http://127.0.0.1:52341/api/health
curl http://127.0.0.1:52341/api/settings
```

pnpm/npm 封装脚本（仓库根 `package.json`）：`pnpm dev:modular`（源码起服务）、`pnpm dev:check`（健康检查）、`pnpm logs`（跟踪 `%ProgramData%\qsm\logs\server.log`）。

### 搜索 / 下载调用示例

```bash
curl -N -X POST http://127.0.0.1:52341/api/search \
  -H "Content-Type: application/json" \
  -d '{"keyword": "晴天", "sources": ["MiguMusicClient", "NeteaseMusicClient"], "quality": "128"}'

# 把搜索到的条目原样回传即可下载
curl -N -X POST http://127.0.0.1:52341/api/download \
  -H "Content-Type: application/json" \
  -d '{"songs": [{"source": "NeteaseMusicClient", "identifier": "186016", "...": "原样回传"}]}'
```

### 构建单文件 exe

```bash
py -3.14 src-modular/build.py                # PyInstaller 编译 → dist/qsm-server.exe + .sha256
py -3.14 src-modular/build.py --check-only   # 只自检（入口/语法/导入/7 个运行时依赖）
py -3.14 src-modular/build.py --dry-run      # 只打印编译命令
py -3.14 src-modular/build.py --smoke        # 打包后拉起 exe 冒烟打 /api/health + /api/sources
```

### 注册 Windows 服务

管理员终端，把 `nssm.exe`、`qsm-server.exe` 与 `install.bat` 放同目录：`install.bat` 一键完成清理旧服务 → nssm install → 工作目录/日志重定向/UTF-8 环境 → 开机自启 + 崩溃重启延迟 5s → 启动；卸载用 `uninstall.bat`。管理命令：`nssm status|start|stop|restart QsmMusicDlServer`。

## 配置

### 环境变量

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `BACKEND_PORT` | `52341` | 监听端口覆盖（优先级高于 `conn.SERVER_PORT`） |
| `QSM_DATA_DIR` | 空 | 数据目录逃生口：并行调试时指定独立目录，不碰默认 `%ProgramData%\qsm` |
| `QSM_PROXY` | 空 | 唯一生效的代理变量（其余系统代理变量启动期被强制清空） |
| `QSM_LX_REPO_URL` | `https://github.com/pdone/lx-music-source` | 洛雪社区源仓库地址 |
| `QSM_LX_REPO_BRANCH` | 仓库默认分支 | 社区源仓库分支 |
| `QSM_LX_REPO_AUTO_SYNC` | 开 | 设 `0`/`false`/`no` 关闭启动期自动同步 |
| `MUSICDL_WORK_DIR` / `QSM_WORK_DIR` | 由 bootstrap 注入 | 服务自动导出给 musicdl，无需手设 |

NSSM 服务形态额外固化 `PYTHONIOENCODING=utf-8`、`PYTHONUTF8=1`（修 SYSTEM 账户下 stdout GBK 乱码）。

### 数据目录

Windows 默认 `%ProgramData%\qsm\`（SYSTEM 服务下 `Path.home()` 会解析到 System32，故不用 home）；其它平台 `~/.qsm/`：

| 路径 | 内容 |
| --- | --- |
| `downloads/` | 下载暂存根目录（按源分文件夹） |
| `cache/` | 播放缓存（`qsmcache_*`） |
| `config.json` | 用户配置（单对象全量读写） |
| `history.db` | 下载历史（SQLite，UPSERT 语义） |
| `speedtest.json` / `speedtest/` | 测速结果 / 测速专属临时目录 |
| `custom_sources/` | 自定义音源脚本（`_repo_*.js` 为社区同步） |
| `logs/server.log` | 轮转日志（5MB × 3） |

### config.json 主要键（DEFAULT_CONFIG）

`download_target`（搬运目标目录，空 = 不搬运）、`speedtest_region`（默认 domestic）、`cache_limit_mb`（500）、`cache_ttl_hours`（24）、`search_size_per_source`（5，1~50）、`search_result_mode`（source/url/song，默认 url）、`transcode_auto / target / acodec / abitrate / vcodec / vbitrate / fps / vres / force / gpu / dir / threads / audio_threads`（转码档案，默认 mp3@320、h264、跟随源、GPU auto、3 线程）。

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/qsm/deps.html)。

## 注意事项

- **无认证 + 仅回环是安全前提**：绝不要把端口暴露到局域网/公网；Host/Origin 防护只挡浏览器，不挡本机进程与外部转发
- **代理语义特殊**：启动期强制清空 `http_proxy` 等系统代理并置 `NO_PROXY=*`（否则不可达代理会让全部源静默失败）；需要代理只认 `QSM_PROXY`
- **musicdl 走 pip 发行包**（>=2.14.2），不再依赖本地 musicdl-src 源码
- **SYSTEM 服务下 `Path.home()` 不可用**：数据目录固定 `%ProgramData%\qsm`，默认下载目录必须由桌面端计算后下发，服务端不要自行推算
- **PyInstaller onefile 冷启动慢**：首次解压可达数秒，客户端就绪等待默认 20s、冒烟测试轮询上限 120s
- **下载条目必须原样回传**：`/api/download` 依赖 `source` + 各源内部标识字段，删改字段会导致解析失败
- **改接口契约要递增 `api_version`**：前端断言契约版本，仅结构不兼容时 +1；`version`/`musicdl_version` 只用于展示排查
