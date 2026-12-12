---
layout: DocLayout
sidebar: false
title: 'NavPanel 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

NavPanel 是一套 FastAPI + SQLite 的自托管导航面板：用分组和卡片整理常用网址，支持图标抓取、访客只读、用户组共享、书签与配置迁移、审计与数据库管理。前端由 Vite 构建为三个互相独立的页面（`/`、`/admin`、`/database`），运行时由 Python 进程一并托管。

本页是全部文档的索引，按「使用指南 / 参考手册 / 部署运维 / 开发维护」四类组织，共 23 篇。每篇都可以单独阅读，跨篇引用使用站内链接。

- 当前版本：`3.1.13`（以 `package.json` 为准，`/api/health` 返回同一版本号）
- 运行时要求：Python 3.11+；构建前端需要 Node.js 与 pnpm（或 npm）
- 默认端口：源码 / systemd 部署 `8000`，Docker compose 宿主端口 `10000`（容器内仍是 `8000`）

## 文档分类

### 使用指南

面向使用者与管理员，从安装到日常操作。

| 文档 | 内容 |
| --- | --- |
| [01 安装与首次启动](/projects/navpanel/guide/01-getting-started.html) | 三种部署方式、首次启动生成的文件、登录与冒烟验证 |
| [02 登录、账号与会话](/projects/navpanel/guide/02-login-and-accounts.html) | 登录/登出、初始口令、改密、登录锁定、会话吊销、公开地址 |
| [03 面板使用](/projects/navpanel/guide/03-panel-usage.html) | 分组与卡片、排序、搜索、标签/置顶、打开方式、键盘操作 |
| [04 面板设置](/projects/navpanel/guide/04-panel-settings.html) | 显示、访客、工具三个标签页；卡片布局与弹窗形态 |
| [05 访客、共享与用户管理](/projects/navpanel/guide/05-visitors-and-sharing.html) | 访客双层开关、`/u/<slug>` 共享、用户组权限、账号管理 |
| [06 书签与配置迁移](/projects/navpanel/guide/06-bookmarks-and-config.html) | 书签 HTML/OPML/JSON 导入导出、完整配置导入导出、去重规则 |
| [07 图标与背景图](/projects/navpanel/guide/07-icons-and-backgrounds.html) | 图标抓取、图标库维护、批量补全、背景图上传与引用关系 |
| [08 后台管理台](/projects/navpanel/guide/08-admin-console.html) | 总览、审计日志、外观令牌、站点信息、后台各处入口 |
| [09 数据库管理页](/projects/navpanel/guide/09-database-console.html) | 方言转换、数据导入、全库备份/验证/回滚、导出文件下载 |

### 参考手册

面向二次开发与排障，给接口、配置、数据与安全边界。

| 文档 | 内容 |
| --- | --- |
| [01 接口参考](/projects/navpanel/reference/01-api.html) | 全部 HTTP 接口：方法、路径、鉴权、请求体、典型响应与状态码 |
| [02 配置项](/projects/navpanel/reference/02-configuration.html) | 环境变量全表、`.env` 解析规则、数据目录、可选依赖 |
| [03 数据模型](/projects/navpanel/reference/03-data-model.html) | 表结构、索引、启动迁移、账号隔离与级联规则 |
| [04 脚本与命令](/projects/navpanel/reference/04-scripts.html) | npm scripts、`scripts/*.py` 的用法、参数与退出码 |
| [05 安全设计](/projects/navpanel/reference/05-security.html) | 口令与令牌、SSRF 防护、访客脱敏、安全响应头、部署加固 |
| [06 限制与错误](/projects/navpanel/reference/06-limits-and-errors.html) | 字段长度上限、文件大小上限、常见状态码与已知限制 |

### 部署运维

从本机试跑到生产上线，以及升级、备份、回滚。

| 文档 | 内容 |
| --- | --- |
| [01 Docker 部署](/projects/navpanel/deploy/01-docker.html) | 构建前置、compose 启停、数据卷、覆盖产物、端口冲突 |
| [02 systemd 与一键安装](/projects/navpanel/deploy/02-systemd-and-one-click.html) | `install.sh` 参数、交互向导、手工部署、卸载、定时备份 |
| [03 Nginx 与 HTTPS](/projects/navpanel/deploy/03-nginx-and-https.html) | 反向代理配置、限流、真实 IP、HSTS、证书续期 |
| [04 升级、备份与回滚](/projects/navpanel/deploy/04-upgrade-backup-rollback.html) | 备份清单、三种升级路径、迁移兼容、验证与回滚 |

### 开发维护

架构、前端构建、测试门禁与故障排查。

| 文档 | 内容 |
| --- | --- |
| [01 架构与请求链路](/projects/navpanel/dev/01-architecture.html) | 目录职责、页面渲染、静态资源版本化、缓存层 |
| [02 前端开发](/projects/navpanel/dev/02-frontend.html) | Vite 三入口构建、固定产物清单、类型检查、样式令牌 |
| [03 测试与 CI](/projects/navpanel/dev/03-testing-and-ci.html) | pytest、冒烟测试、前端测试、CI 阶段与发布门禁 |
| [04 故障排查](/projects/navpanel/dev/04-troubleshooting.html) | 端口、白屏、429、迁移失败、Redis 降级等问题的处理顺序 |

### 开源协议

许可协议、版权归属与使用边界；协议名与原文地址按真实 LICENSE 取证。

| 文档 | 内容 |
| --- | --- |
| [开源协议与声明](/projects/navpanel/license/PROJECT_NOTICE.html) | 采用的许可协议、版权归属、使用与分发边界、协议原文链接 |

## 推荐阅读路径

- **第一次部署**：[安装与首次启动](/projects/navpanel/guide/01-getting-started.html) → [systemd 与一键安装](/projects/navpanel/deploy/02-systemd-and-one-click.html)（或 [Docker 部署](/projects/navpanel/deploy/01-docker.html)）→ [Nginx 与 HTTPS](/projects/navpanel/deploy/03-nginx-and-https.html)
- **把面板用顺手**：[面板使用](/projects/navpanel/guide/03-panel-usage.html) → [面板设置](/projects/navpanel/guide/04-panel-settings.html) → [图标与背景图](/projects/navpanel/guide/07-icons-and-backgrounds.html)
- **给团队共用**：[访客、共享与用户管理](/projects/navpanel/guide/05-visitors-and-sharing.html) → [登录、账号与会话](/projects/navpanel/guide/02-login-and-accounts.html) → [后台管理台](/projects/navpanel/guide/08-admin-console.html)
- **迁移旧数据**：[书签与配置迁移](/projects/navpanel/guide/06-bookmarks-and-config.html) → [数据库管理页](/projects/navpanel/guide/09-database-console.html) → [升级、备份与回滚](/projects/navpanel/deploy/04-upgrade-backup-rollback.html)
- **改代码**：[架构与请求链路](/projects/navpanel/dev/01-architecture.html) → [前端开发](/projects/navpanel/dev/02-frontend.html) → [测试与 CI](/projects/navpanel/dev/03-testing-and-ci.html)

## 文档约定

- 示例命令默认在**项目根目录**执行；涉及生产机时在注释里写明目录，如 `/opt/navpanel`。
- 源码路径统一写成相对仓库根目录的形式（`app/main.py`、`frontend/src/app.ts`），便于直接定位。
- 端口约定：源码 / systemd 为 `http://127.0.0.1:8000`，Docker 默认映射 `http://127.0.0.1:10000`。
- 环境变量统一以 `NAVPANEL_` 开头，完整清单见[配置项](/projects/navpanel/reference/02-configuration.html)。
- 界面设置“保存后立即生效”指无需重启；涉及 `.env` 或 `NAVPANEL_*` 环境变量的改动需要重启。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>文档与源码不一致时以哪个为准？</h4>
    <p>以源码为准。本套文档写的是当前 `3.1.13` 的实现，接口、环境变量与脚本参数分别对应 <code>app/api/</code>、<code>app/config.py</code>、<code>scripts/</code>；发现偏差优先核对源码。</p>
  </div>
  <div class="faq-item">
    <h4>为什么要强调 <code>.html</code> 链接？</h4>
    <p>本站 VitePress 关闭了 cleanUrls，页面按真实文件路径生成；站内链接必须写成 <code>/projects/navpanel/guide/01-getting-started.html</code> 这种形式，否则会 404。</p>
  </div>
  <div class="faq-item">
    <h4>旧版 backend / frontend 页去哪了？</h4>
    <p>已由本套文档的后端、前端与部署章节替代：架构与接口分别在参考手册、开发维护中，部署与运行在部署运维中；旧页内容不再单独维护。</p>
  </div>
</div>