---
layout: DocLayout
sidebar: false
title: '导航网站 (NavPanel)'
tagline: '自建导航面板，分组管理常用网站，支持访客只读访问和多用户'
tags: [Web, Linux, Docker]
icon: /icons/navpanel.svg
iconBg: 'linear-gradient(135deg, rgba(188,140,255,0.22), rgba(188,140,255,0.06))'
github: https://cnb.cool/supbose/python/siteWeb
download: ''
website: https://37oa4gewztgroq3sqgm.traesite.cn/
version: v0.0.1
platform: 'Linux / 自建服务器'
type: Web 应用
stack: 'Python FastAPI + TypeScript'
---

## 项目定位

NavPanel 是一款自托管的导航面板应用（FastAPI + SQLite）：部署在自己的服务器上，用「分组 + 卡片」两级结构管理常用网站链接，一键抓取 favicon，支持访客只读分享、多用户与用户组共享，Docker / 一键脚本 / 源码三种方式部署。

灵感来自开源项目 Sun-Panel（其 1.3.0 之后版本已闭源），字段设计参考了它，但本项目是完全独立实现，不复用其代码。

## 子项目导航

整个应用是一个单仓库、单进程部署，但按可独立构建单元拆成两个子项目，各自的依赖、构建与配置详见子页：

| 子项目 | 目录 | 说明 | 文档 |
|---|---|---|---|
| 后端服务 | `app/` | FastAPI + SQLAlchemy：REST API、鉴权、图标抓取（SSRF 防护）、数据库管理、前端静态托管 | [后端 (app/)](/projects/navpanel/backend.html) |
| 前端源码 | `frontend/` | 零框架 Vanilla TS + Less，Vite 构建为面板 / 后台 / 数据库三个独立页面 | [前端 (frontend/)](/projects/navpanel/frontend.html) |

## 整体使用流程

### 部署架构

```
浏览器 ──▶ Nginx / Caddy（可选反代 + TLS）
              │
              ▼
      uvicorn 单进程（app/main.py）
      ├─ /api/*        REST 接口（Bearer token 鉴权）
      ├─ /*            前端产物 dist/html 静态下发（三页 + 预览页）
      └─ data/         SQLite 库 + 图标缓存 + secret.key（Docker 用命名卷持久化）
```

后端与前端不是两个服务：`npm run build:html` 产出 `dist/html` 后，由后端进程一并托管，运行时只有 Python 一个进程、默认只有 SQLite 一个存储（MySQL / PostgreSQL / Redis 均为可选）。

### 部署方式速览

<div class="info-grid">
  <div class="info-item">
    <div class="label">方式一 · Docker（推荐）</div>
    <div class="value">先 `npm install && npm run build:html`，再 `docker compose up -d --build`；宿主端口默认 10000，数据在命名卷</div>
  </div>
  <div class="info-item">
    <div class="label">方式二 · Linux 一键脚本</div>
    <div class="value">`install.sh` 自动建用户、装依赖、生成 .env、装 systemd 单元与备份 timer；重复执行即升级，失败自动回滚</div>
  </div>
  <div class="info-item">
    <div class="label">方式三 · 源码运行</div>
    <div class="value">Python 3.11+ 建 venv，`pip install -c constraints.txt -r requirements.txt` 后 `python scripts/dev.py serve`（端口 8000）</div>
  </div>
  <div class="info-item">
    <div class="label">初始账号</div>
    <div class="value">未设 `NAVPANEL_ADMIN_PASSWORD` 时首次启动生成随机口令，写入 `data/initial_admin_password.txt`，登录后立即改密</div>
  </div>
</div>

### 首次使用

1. 部署完成后打开站点，用管理员账号登录
2. 点「+ 新建分组」创建分组（如"开发工具"、"生活服务"）
3. 在分组下点「+ 新建卡片」，填写标题与地址；图标可一键抓取，也可从后台图标库挑选或上传
4. 需要对访客开放时，进入「⚙ 面板设置 → 访客」开启站点与账号两层访客开关
5. 书签迁移走后台「书签导入」（Netscape HTML / OPML / Chrome-Edge Bookmarks 文件，先预览再确认导入）
6. 换库、备份、回滚在后台「数据库管理」页操作；细节见[后端子项目页](/projects/navpanel/backend.html)

## 注意事项

<div class="faq" style="margin-top: 16px;">
  <div class="faq-item">
    <h4>访客只读默认开启吗？</h4>
    <p>默认关闭，需站点与账号两层开关都打开才生效。公开面板不输出内网地址，且不支持 ?username= 枚举账号、不提供公开注册入口。</p>
  </div>
  <div class="faq-item">
    <h4>升级前要备份什么？</h4>
    <p>SQLite 开启 WAL，必须用 sqlite3 .backup 备份（直接复制 db 文件会丢 WAL 内容），并同时备份 secret.key 与背景图目录。数据库迁移在每次启动时自动执行、幂等补列，升级步骤详见<a href="/projects/navpanel/backend.html">后端页</a>。</p>
  </div>
  <div class="faq-item">
    <h4>改了前端没生效？</h4>
    <p>必须重新执行 `npm run build:html` 生成前端产物，否则线上仍是旧资源；CI 可加 `npm run build:html:check` 防止漏重建上线，详见<a href="/projects/navpanel/frontend.html">前端页</a>。</p>
  </div>
</div>
