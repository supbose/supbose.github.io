---
layout: DocLayout
sidebar: false
title: '登录、账号与会话'
tagline: '从登录令牌到公开地址：改密、禁用与吊销如何让旧会话立即失效'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
stack: 'Python 3.11+ / FastAPI / JWT (HS256) / SQLAlchemy'
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

NavPanel 没有公开注册入口，账号由管理员在后台创建。所有写操作都要带登录令牌，访客只有只读路径；令牌默认 24 小时有效，公开地址与登录名彼此解耦，改密后所有旧会话当场作废。

令牌是 HS256 紧凑 JWT，默认 24 小时有效。服务端每次请求都校验令牌版本 `ver` 与账号启用状态，因此改密、禁用账号、吊销会话三种操作都会让旧令牌立即失效，不依赖额外黑名单——这也是 NavPanel 在无状态模式下仍能“立即踢下线”的原因。

能力边界分三层：未登录访客只在站点与账号两层开关都打开时只读浏览，普通用户管理自己的面板数据与个人设置，管理员额外拥有用户与站点级管理入口。

## 核心特性

- **无注册入口** — 账号只能由管理员在后台创建；登录页不提供注册，令牌到期后重新登录即可
- **紧凑 JWT 会话** — `POST /api/auth/login` 返回 `{"token": "<JWT>", "user": {...}}`，之后所有鉴权请求带 `Authorization: Bearer <token>`；默认有效期 24 小时，由 `NAVPANEL_TOKEN_TTL_HOURS` 控制
- **每请求校验令牌版本** — 令牌内容含用户 id、版本 `ver` 与 `jti`；服务端校验 `ver` 与账号启用状态，改密、禁用账号、吊销会话后旧令牌立即失效
- **PBKDF2 口令存储** — PBKDF2-HMAC-SHA256，26 万轮、随机盐、常量时间比较；新口令长度 8–128
- **失败限流按账号隔离** — 同一 `(IP, 用户名)` 15 分钟内失败 10 次锁定 15 分钟，命中返回 `429`；NAT / 代理后共用出口 IP 的多个账号互不连坐
- **一键吊销全部设备** — `POST /api/auth/sessions/revoke-all` 把 `token_version` 加一，所有已签发令牌（含当前浏览器）立即失效，并写入审计日志 `session.revoke_all`
- **公开地址与登录名解耦** — 每个账号有独立的 `/u/<slug>`，新建留空则随机生成 `u-xxxxxxxx`；改名后旧地址 302 跳转且永久保留
- **超级管理员保护** — id 最小的第一个管理员不能被删除、禁用或降级；任何管理员也不能禁用或降级自己
- **外观预览令牌** — `POST /api/auth/preview-token` 签发有效期 1 小时的只读令牌，供 `/preview` 在沙箱 iframe 里渲染面板外观

## 使用场景

- **个人多设备**：一个账号在几台设备登录，改密或「吊销全部设备」一次清掉所有旧会话
- **团队共享只读**：管理员建号并划入用户组，组员用宿主地址只读查看，不改动宿主数据
- **对外发布导航索引**：站点级 `public_mode` 与账号级 `allow_guest` 都打开后，匿名访客只读访问 `/u/<slug>`
- **安全审计**：定期查「审计日志」里的 `user.*`、`password.change`、`site.public_mode` 记录
- **后台调外观**：用预览令牌在沙箱里试排版，不污染真实面板数据

## 快速上手

### 登录与令牌

- 入口：首页 `/`。未登录显示登录卡片；已开启访客模式时，登录页下方还有「返回面板（访客浏览）」
- 请求：`POST /api/auth/login`，body `{"username": "...", "password": "..."}`
- 返回：`{"token": "<JWT>", "user": {...}}`
- 有效期：默认 24 小时，由 `NAVPANEL_TOKEN_TTL_HOURS` 控制

### 登出

`POST /api/auth/logout`：

- 启用 Redis 时，当前 `jti` 会被加入黑名单，令牌立刻失效
- 未启用 Redis 时服务端无状态，登出只清除浏览器本地令牌；在到期前，旧令牌理论上仍可用
- 需要“立即踢下线”请使用「会话管理 → 吊销全部设备」，或改密

### 初始口令与改密

首次启动时若没有设置 `NAVPANEL_ADMIN_PASSWORD`，会生成随机口令：

1. 写入 `<数据目录>/initial_admin_password.txt`（权限 600）
2. 同时打印到启动日志

改密入口：面板右上角「⚙ 面板设置 → 工具 → 修改密码」，或 `POST /api/auth/password`，body `{"old_password": "...", "new_password": "..."}`。规则：

- 新口令长度 8–128
- 口令用 PBKDF2-HMAC-SHA256（26 万轮、随机盐、常量时间比较）存储
- 改密后 `token_version` 自增，所有设备（含本机）的旧令牌立即失效，需要重新登录

管理员还可以在后台「用户管理」直接重置任意账号口令（`POST /api/users/{id}/password`），效果同样是旧令牌立即失效。不能通过该接口重置自己的口令——请走「修改密码」。

### 登录失败限流

- 阈值：同一 **(IP, 用户名)** 组合 15 分钟内失败 **10 次**，锁定 15 分钟
- 进程内滑动窗口始终生效；启用 Redis 时双写一份供多进程共享，任一边达到阈值就锁定
- 计数按账号隔离：NAT / 代理后多个账号共用出口 IP 时，一个账号输错不会连坐其他账号
- 登录成功后只清除该账号自身的失败计数
- 命中限流后接口返回 `429`；Nginx 配置里还有一层 `10 次/分钟` 的登录请求限流（见 [Nginx 与 HTTPS](/projects/navpanel/deploy/03-nginx-and-https.html)）

### 会话管理

入口：后台管理页「会话管理」（所有登录用户可见）。`GET /api/auth/sessions` 返回：

| 字段 | 含义 | 说明 |
| --- | --- | --- |
| `current.jti` | 当前令牌的唯一标识 | 登出即按此加入 Redis 黑名单 |
| `current.user_id` | 当前账号 id | 随令牌签发固定 |
| `current.token_version` | 当前令牌版本 | 改密或吊销后自增，旧令牌随之失效 |
| `current.expires_at` | 过期时间（UTC） | 由 `NAVPANEL_TOKEN_TTL_HOURS` 决定 |
| `current.redis_backed` | 是否由 Redis 支撑会话黑名单 | 未启用 Redis 时为否，登出只清本地 |
| `active_count` | 该账号活跃会话数 | 未启用 Redis 时为 0/不可精确统计 |

「吊销全部设备」调用 `POST /api/auth/sessions/revoke-all`，把 `token_version` 加一，所有已签发令牌（包括当前浏览器）立即失效，之后需要重新登录。该操作会写入审计日志 `session.revoke_all`。

活跃设备数依赖 Redis：Redis 里记录每个 `jti`，才能数出有多少个未过期的会话；纯 JWT 模式无法枚举已签发的令牌。

### 公开地址（`/u/<slug>`）

每个账号都有一个与登录名解耦的公开导航地址：

- 格式：`/u/<slug>`，slug 为 3–32 位小写字母、数字、下划线或连字符，首尾必须是字母或数字
- 新建账号时留空则随机生成 `u-xxxxxxxx`，**不会**用登录名，避免 URL 泄露账号
- 本人可在「⚙ 面板设置 → 访客 → 公开地址」修改；管理员可在「用户管理」修改任意账号的地址
- 改名后旧地址进入历史表，访问旧地址会 **302** 跳转到新地址；旧地址永久保留，防止被新账号冒用
- 访问同一个 slug 时：本人是 `owner`（可编辑），组内成员是 `readonly`（按组权限过滤），匿名访客仅在站点与账号开关都打开时只读可见，其余情况统一 `404`
- 保留字（如 `admin`、`api`、`static`、`database`、`u` 等）不能作为 slug

访客能看到什么、组员权限如何取交集，见 [访客、共享与用户管理](/projects/navpanel/guide/05-visitors-and-sharing.html)。

### 外观预览令牌与 `/preview` 页

管理后台的「外观令牌」模块需要一个不污染真实数据的预览环境：

- `POST /api/auth/preview-token` 签发一个**有效期 1 小时**、带 `preview` 标记的只读令牌
- `/preview` 页面加载 `preview.html` + `preview.js` + `style.css`，在沙箱 iframe 中渲染面板外观
- 该令牌只能读取预览所需数据，不能执行写操作

### 角色与账号字段

| 角色 | 范围 | 能力 |
| --- | --- | --- |
| 未登录访客 | 站点与账号两层开关都打开时 | 只读浏览默认面板或某个账号的公开地址 |
| 普通用户 | 自己的数据 | 管理自己的分组/卡片/图标/背景/设置；可查看自己的会话、书签与配置导入导出、图标库 |
| 管理员 | 全站 | 普通用户全部能力 + 用户管理、用户组共享、审计日志、站点设置、背景库管理、数据库管理页、图标库删除 |

账号相关字段：

- `is_admin`：是否管理员
- `is_active`：是否启用。禁用后当前令牌立即失效，且不能再登录
- `allow_guest`：是否允许访客看自己的面板（默认开启，但仍受站点总开关约束）

**超级管理员**指 id 最小的第一个管理员账号：不能被删除、禁用或降级；任何管理员也不能禁用或降级自己。这避免了“把所有管理员都关掉”导致系统无法管理。

## 配置

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `NAVPANEL_ADMIN_PASSWORD` | 空 | 留空则首次启动生成随机口令，写入 `<数据目录>/initial_admin_password.txt`（权限 600）并打印到日志 |
| `NAVPANEL_TOKEN_TTL_HOURS` | `24` | 令牌有效期（小时）；到期后重新登录 |
| `NAVPANEL_SECRET_KEY` | 空 | JWT 签名密钥；未设置时自动生成并保存为 `data/secret.key` |

与账号状态直接相关的数据文件：

| 路径 | 内容 | 说明 |
| --- | --- | --- |
| `<数据目录>/initial_admin_password.txt` | 随机初始口令 | 权限 600；设置 `NAVPANEL_ADMIN_PASSWORD` 后不再生成 |
| `data/secret.key` | JWT 签名密钥 | 丢失后所有在线会话失效，但数据不丢 |

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>忘了管理员口令，能重置自己吗？</h4>
    <p>不能通过用户管理接口重置自己的口令（<code>POST /api/users/{id}/password</code> 只用于管理员改他人）。自己的口令走「⚙ 面板设置 → 工具 → 修改密码」或 <code>POST /api/auth/password</code>。</p>
  </div>
  <div class="faq-item">
    <h4>没开 Redis，登出是不是等于没登出？</h4>
    <p>浏览器本地令牌已清除，但服务端无状态，到期前旧令牌理论上仍可用。要立即失效请用「吊销全部设备」或改密。</p>
  </div>
  <div class="faq-item">
    <h4>会话页的活跃设备数为什么是 0？</h4>
    <p>该数字依赖 Redis：只有 Redis 记录了每个 <code>jti</code>，才能统计未过期会话；纯 JWT 模式无法枚举已签发令牌。</p>
  </div>
  <div class="faq-item">
    <h4>公开地址打不开、一直 404？</h4>
    <p>匿名访客可见需要站点级 <code>public_mode</code> 与账号级 <code>allow_guest</code> 同时打开；本人访问是 <code>owner</code>、组内成员是 <code>readonly</code>，其余情况统一 <code>404</code>。也确认 slug 没有写错——改名后旧地址会 302 跳到新地址。</p>
  </div>
  <div class="faq-item">
    <h4>换机器后所有人都要重新登录？</h4>
    <p>说明 <code>data/secret.key</code>（或 <code>NAVPANEL_SECRET_KEY</code>）没跟着迁移。数据不会丢，但所有在线会话失效，需要重新登录。</p>
  </div>
</div>

账号安全建议：

1. 首次登录后立即改掉随机口令，并使用密码管理器生成的长口令
2. 生产环境启用 HTTPS，并把应用放在反向代理之后（见 [Nginx 与 HTTPS](/projects/navpanel/deploy/03-nginx-and-https.html)）
3. 按需开启 Redis：它能让登出立即生效、活跃会话数可统计、多进程共享登录限流
4. 定期查看「审计日志」里的 `user.*`、`password.change`、`site.public_mode` 记录
5. 备份 `data/secret.key`（或固定 `NAVPANEL_SECRET_KEY`）：换机时若密钥丢失，所有用户都需要重新登录；不会丢数据，但会影响在线会话