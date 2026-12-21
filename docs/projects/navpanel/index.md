---
layout: DocLayout
sidebar: false
title: '导航网站 (NavPanel)'
tagline: '自建导航面板，分组管理常用网站，支持访客只读访问和多用户'
tags: [Web, Linux, Docker]
icon: /icons/navpanel.svg
headerIcon: /icons/navpanel-header.png
headerIconLarge: true
headerIconSize: 80
iconBg: transparent
github: https://cnb.cool/supbose/python/siteWeb
download: ''
website: https://37oa4gewztgroq3sqgm.traesite.cn/
version: v3.1.13
platform: 'Linux / 自建服务器'
type: Web 应用
stack: 'Python FastAPI + TypeScript'
---

## 项目定位

NavPanel 是一款自托管的导航面板（FastAPI + SQLite）：部署在自己的服务器上，用「分组 + 卡片」两级结构整理常用网站，一键抓取 favicon，支持访客只读、多账号与用户组共享，以及书签、配置、数据库三个层面的迁移与备份。

前端由 Vite 构建为三个互相独立的页面——面板页 `/`、后台管理页 `/admin`、数据库管理页 `/database`，运行时不编译，后端直接托管 `dist/html` 产物。字段设计参考开源项目 Sun-Panel（其 1.3.0 之后版本已闭源），本项目为完全独立实现，不复用其代码。

## 文档导航

整套文档按使用场景拆成四类专题，另设文档中心做总索引、开源协议说明许可边界。每一篇都可以单独阅读，跨篇引用使用站内链接。

| 分类 | 覆盖内容 | 入口 |
| --- | --- | --- |
| 文档中心 | 全部文档的分类索引、推荐阅读路径与文档约定 | [NavPanel 文档中心](/projects/navpanel/README.html) |
| 使用指南 | 安装启动、登录账号、面板与设置、访客共享、书签配置、图标背景、后台与数据库页 | [01 安装与首次启动](/projects/navpanel/guide/01-getting-started.html) |
| 参考手册 | HTTP 接口、环境变量、数据模型、脚本命令、安全设计、限制与错误 | [01 接口参考](/projects/navpanel/reference/01-api.html) |
| 部署运维 | Docker、systemd 一键安装、Nginx 与 HTTPS、升级备份回滚 | [01 Docker 部署](/projects/navpanel/deploy/01-docker.html) |
| 开发维护 | 架构与请求链路、前端开发、测试与 CI、故障排查 | [01 架构与请求链路](/projects/navpanel/dev/01-architecture.html) |
| 开源协议 | 许可协议、版权归属与使用边界 | [开源协议与声明](/projects/navpanel/license/PROJECT_NOTICE.html) |

## 整体架构

```text
浏览器
  └─▶ Nginx / Caddy（可选反代 + TLS + 限流）
        └─▶ uvicorn 单进程（app/main.py，默认 127.0.0.1:8000）
              ├─ /api/*      REST 接口（Bearer JWT；可选 Redis 缓存与令牌吊销）
              ├─ /           前端产物 dist/html（面板 / 后台 / 数据库 / 预览四页）
              └─ data/       SQLite + 图标缓存 + 背景图 + 备份（Docker 用命名卷）
```

后端与前端不是两个服务：`npm run build:html` 产出 `dist/html` 后由 Python 进程一并托管。默认零外部依赖——SQLite 存储、无状态 JWT；Redis、MySQL、PostgreSQL 均为可选，配置后才启用。

## 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · Docker（推荐）</div>
    <div class="value">先 <code>npm install &amp;&amp; npm run build:html</code>，再 <code>docker compose up -d --build</code>；宿主端口默认 10000，数据在命名卷 navpanel-data</div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · Linux 一键脚本</div>
    <div class="value"><code>install.sh</code> 自动建用户、装依赖、生成 .env、装 systemd 单元与备份 timer；重复执行即升级，失败自动回滚</div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · 源码运行</div>
    <div class="value">Python 3.11+ 建 venv，装 <code>requirements.txt</code> 后 <code>python scripts/dev.py serve</code>（默认端口 8000）</div>
  </div>
  <div class="info-item">
    <div class="label">初始账号</div>
    <div class="value">未设 <code>NAVPANEL_ADMIN_PASSWORD</code> 时首次启动生成随机口令，写入 <code>data/initial_admin_password.txt</code>，登录后立即改密</div>
  </div>
</div>

### 首次使用

1. 部署完成后打开站点，用管理员账号登录；首次登录先改掉初始口令
2. 点「＋ 分组」创建分组，再在分组下「＋ 卡片」填标题与地址；图标可自动抓取，也可从图标库挑选
3. 需要对外只读时，在「⚙ 面板设置 → 访客」打开站点总开关，并确认账号级开关开启
4. 旧书签走后台「书签导入」：先预览格式与条目数，再确认导入；同名分组复用、同链接跳过
5. 换库、备份与回滚在后台「数据库管理」页完成；具体限制见[数据库管理页](/projects/navpanel/guide/09-database-console.html)

::: tip 先跑起来，还是直接用顺手？
只想先跑起来：读[安装与首次启动](/projects/navpanel/guide/01-getting-started.html)；要把面板用顺手：读[面板使用](/projects/navpanel/guide/03-panel-usage.html)与[面板设置](/projects/navpanel/guide/04-panel-settings.html)。
:::

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>升级时前端产物要不要一起更新？</h4>
    <p>要。镜像与发布包只搬运 <code>dist/html</code>，不在其中编译前端；升级前先 <code>npm run build:html</code> 并跑 <code>build:html:check</code>，否则可能带着旧前端上线。</p>
  </div>
  <div class="faq-item">
    <h4>访客开关有两层，容易漏开哪一层？</h4>
    <p>站点级 <code>public_mode</code> 是总闸，账号级 <code>allow_guest</code> 是个人闸，两者同时打开访客才可见；若设置了 <code>NAVPANEL_PUBLIC_MODE=0/1</code>，环境变量会强制覆盖并把设置面板开关置灰。</p>
  </div>
  <div class="faq-item">
    <h4>备份直接复制 navpanel.db 可以吗？</h4>
    <p>不建议。SQLite 运行在 WAL 模式，还有 <code>.db-wal</code> / <code>.db-shm</code> 未合并内容，直接复制会得到不一致快照；用数据库管理页「立即备份」或 <code>sqlite3 ... ".backup"</code>。</p>
  </div>
</div>