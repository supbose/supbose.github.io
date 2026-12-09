---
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

<ProjectHeader />

## 项目定位

NavPanel 是一款自托管的导航面板应用（FastAPI + SQLite）。你可以把它部署在自己的服务器上，用来分类管理常用网站链接。后端用 FastAPI + SQLite，前端由 Vite 构建为面板 / 后台 / 数据库三个独立页面，支持 Docker 一键部署。

## 背景与目标

灵感来自开源项目 Sun-Panel（其 1.3.0 之后版本已闭源），字段设计参考了它，但本项目是完全独立实现，不复用其代码。

目标是提供一个清爽、功能完整、可自建的导航入口：既能给自己用，也能以访客只读模式对外分享，并支持多用户与用户组共享。

## 主要功能

- 分组 + 卡片两级管理：分组增删改与排序，卡片增删改、排序与跨分组移动
- 一键抓取网站 favicon，缩放为 64×64 PNG 后本地缓存，带 SSRF 防护
- 卡片布局切换：图标居中 / 图标在左 / 纯文字；每行卡片数可选 2~6，移动端固定一行一张
- 卡片支持标题、地址、内网地址、描述、打开方式（新窗口 / 当前窗口 / 页内弹窗）、置顶与标签
- 访客只读模式：允许未登录用户浏览，访客不可见内网地址与「仅登录」的分组 / 卡片
- 多用户支持：每个账号独立面板，可设用户组共享；书签一键导入导出（Netscape HTML / OPML）
- 全局搜索过滤（/ 快捷聚焦）、明暗主题（跟随系统 / 浅色 / 深色）、移动端自适应
- 外观令牌（颜色 / 字号 / 圆角 / 透明度）数据库统一配置；数据库管理页支持换库、备份与回滚

## 适用场景

- 个人 / 团队自建常用网站导航页，替代浏览器书签栏
- 对客户或公众开放一个只读的链接索引（访客模式）
- 把浏览器书签从 HTML / OPML 一键迁移到自建面板
- 多账号共用一台服务器、各自独立面板并按用户组共享部分内容
- 希望统一配置外观与主题、并可持续备份数据的场景

## 核心特点

- 首屏单请求（/api/bootstrap 或 /api/public/panel）完成渲染，搜索防抖后只切换显隐、不重建 DOM
- 默认仅启用 SQLite，MySQL / PostgreSQL / Redis 可选按需启用
- 口令用 PBKDF2-HMAC-SHA256 存储；提供安全响应头与 CSP、SVG 栅格化防 XSS
- 启动自动迁移旧库（幂等），升级后无需手工改表
- 配色 / 字号 / 圆角 / 透明度等外观令牌存数据库，管理员统一配置、全站生效

## 使用前提

<div class="info-grid">
  <div class="info-item">
    <div class="label">运行环境</div>
    <div class="value">Python 3.11+；源码/systemd 模式端口 8000，Docker Compose 默认 10000</div>
  </div>
  <div class="info-item">
    <div class="label">前端构建</div>
    <div class="value">Node 环境执行 npm run build:html 生成前端产物；Docker 部署前也需先构建</div>
  </div>
  <div class="info-item">
    <div class="label">可选依赖</div>
    <div class="value">Redis / MySQL / PostgreSQL 按需启用，需另装对应驱动；默认不需要</div>
  </div>
  <div class="info-item">
    <div class="label">初始账号</div>
    <div class="value">首次安装设置管理员口令（如 NAVPANEL_ADMIN_PASSWORD），登录用 Bearer token</div>
  </div>
</div>

## 基本操作步骤

1. 安装部署：Docker 用 docker compose up -d --build；Linux 用一键安装脚本；或源码模式配 venv + pip install -r requirements.txt 后启动
2. 首次访问用管理员账号登录
3. 点「+ 新建分组」创建分组（如"开发工具"、"生活服务"）
4. 在分组下点「+ 新建卡片」，填写标题与地址；图标自动抓取，也可手动上传
5. 需要对访客开放时，进入「面板设置 → 访客」开启站点与账号两层访客开关
6. 用 / 快捷聚焦搜索，按需切换主题与布局；改动前端源码后需重新构建产物

## 配套工具（部署方）

- **一键安装 / 升级**：`sudo bash deploy/install.sh`（终端无参执行自动进入交互向导：安装位置、管理员账号口令、pip 镜像源、域名 + Let's Encrypt HTTPS）。重复执行即升级，`.env` 与数据目录不动；加 `--force` 才重建 `.env`。覆盖代码前自动快照到 `/var/backups/navpanel/upgrade-*`（保留 3 份），任一步失败自动回滚并重启服务
- **卸载**：`deploy/uninstall.sh` 停服务、删 systemd 单元与代码目录；数据默认保留，`--purge-data` 才删除
- **常用开关**：`--port` / `--data-dir` / `--no-user` / `--no-systemd` / `--no-deps`（离线预装）/ `--no-start` / `--pip-index`
- **自动备份**：装服务时同步安装 `-backup.service` + `-backup.timer`，每天 03:17 ± 5 分钟全库快照到数据目录 `backups/`，保留 14 份（`pre-restore-*` 安全副本永不自动删）；手动执行 `python scripts/auto_backup.py --keep 14`
- **生产启动**：`python scripts/serve_html.py --host 0.0.0.0 --port 8000`，启动前校验 `dist/html` 与 `frontend/` 同步，过期直接退出码 1；参数含 `--web-dir` / `--source` / `--no-check` / `--reload`
- **数据导入**：`python scripts/import_navpanel.py <JSON>`，按分组结构导入站点数据，`--dry-run` 只读预览
- **前端构建**：`npm run build:html`（Vite，产物 11 个固定文件名）；CI 里加 `npm run build:html:check` 防止漏重建上线旧资源
- **容器部署**：仓库自带 `Dockerfile` + `docker-compose.yml`，宿主机端口由 `NAVPANEL_PORT` 控制
- **配置**：全部走环境变量 / `.env`（`NAVPANEL_*` 系列：管理员、`SECRET_KEY`、数据库、Redis、访客模式、反代信任、HSTS、日志轮转等）

### 示例与模板

```bash
# 一键安装 / 升级（可重复执行）
sudo bash deploy/install.sh --port 8080 --data-dir /data/navpanel

# 生产启动（自带产物同步校验）
python scripts/serve_html.py --host 0.0.0.0 --port 8000

# 数据导入：先预览再写库
python scripts/import_navpanel.py ./export --dry-run
python scripts/import_navpanel.py ./export

# 手动跑一次备份
sudo -u navpanel /opt/navpanel/.venv/bin/python /opt/navpanel/scripts/auto_backup.py --keep 14
```

`.env` 关键项模板（完整清单见仓库 `.env.example`，全部有默认值）：

```ini
NAVPANEL_ADMIN_USERNAME=admin
NAVPANEL_ADMIN_PASSWORD=            # 留空自动生成，写入 data/initial_admin_password.txt
NAVPANEL_SECRET_KEY=                # 生产建议固定写死，避免换目录后 token 全失效
NAVPANEL_DATA_DIR=./data
# NAVPANEL_DATABASE_URL=postgresql+psycopg://user:pass@127.0.0.1:5432/navpanel
# NAVPANEL_REDIS_URL=redis://127.0.0.1:6379/0
NAVPANEL_ALLOW_PRIVATE_ICONS=0      # SSRF 总开关，保持 0
# NAVPANEL_TRUST_PROXY_HEADERS=1    # 仅反代后开启
# NAVPANEL_TRUSTED_PROXY_IPS=127.0.0.1,::1
```

导入 JSON 模板（一个文件对应一个分组，同组内 URL 相同的卡片自动跳过）：

```json
{
  "group": "常用",
  "items": [
    { "title": "GitHub", "url": "https://github.com", "description": "", "icon": "https://.../icon.svg" }
  ]
}
```

## 典型应用示例

场景一：管理员建分组、加卡片并一键抓取 favicon → 在「面板设置 → 访客」开启访客访问，得到只读分享面板 → 公开面板不会输出卡片的内网地址，也不会展示标记「仅登录」的分组与卡片。

场景二：用「书签导入」把 Chrome 导出的 HTML 批量导入；随后在数据库管理页把数据从 SQLite 平滑迁移到 MySQL。

## 注意事项

<div class="deploy-option">
  <div class="deploy-label">部署方式速览</div>

```bash
# 方式一：Docker 一键起（推荐）
docker compose up -d --build      # 数据持久化在命名卷，端口 10000
# 方式二：Linux 脚本安装
curl -fsSL 安装脚本 | sudo bash   # 自动创建 systemd 服务并生成管理员密码
# 方式三：源码运行
pip install -r requirements.txt && python scripts/start.py
```

</div>

<div class="faq" style="margin-top: 16px;">
  <div class="faq-item">
    <h4>访客只读默认开启吗？</h4>
    <p>默认关闭，需站点与账号两层开关都打开才生效。公开面板不输出内网地址，且不支持 ?username= 枚举账号、不提供公开注册入口。</p>
  </div>
  <div class="faq-item">
    <h4>升级前要备份什么？</h4>
    <p>SQLite 开启 WAL，必须用 sqlite3 .backup 备份（直接复制 db 文件会丢 WAL 内容），并同时备份 secret.key 与背景图目录。旧备份若缺新列（如 groups.login_required）不能直接导入新版本。</p>
  </div>
  <div class="faq-item">
    <h4>改了前端没生效？</h4>
    <p>必须重新执行 npm run build:html 生成前端产物，否则线上仍是旧资源。上线流程与细节见仓库内的 navpanel-deploy.md。</p>
  </div>
</div>
