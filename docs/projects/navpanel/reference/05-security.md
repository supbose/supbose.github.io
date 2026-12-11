---
layout: DocLayout
sidebar: false
title: '安全设计'
tagline: '认证、限流、SSRF、脱敏与响应头的可核对控制点清单'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

NavPanel 的安全设计由一组可逐项核对的控制点组成，覆盖认证、限流、抓取防护、上传内容、访客脱敏与安全响应头，每项都带默认值与其由来，并标明哪些需要部署侧补足。默认部署形态是“单机自托管 + 反向代理终止 TLS”，应用内部承担认证、限流、抓取防护、内容脱敏与响应头，TLS、网络边界与访问控制交给 Nginx 与主机加固。

控制点分布在 `app/security.py`（口令与令牌）、`app/login_guard.py`（登录限流）、`app/client_ip.py`（转发头认定）、`app/icons.py`（抓取校验与栅格化）、`app/site.py`（页脚与主题令牌清洗）与 `app/main.py` 的中间件；访客脱敏在路由层输出前统一处理。这些措施不构成“绝对安全”的承诺，按威胁模型来看仍有明确边界，见文末「已知边界」。

关键默认值：口令 PBKDF2-HMAC-SHA256 26 万轮、长度 8–128；令牌默认 24 小时；登录失败 15 分钟内 10 次锁定；图标抓取每 IP 每小时 30 次；内网图标抓取总开关关闭。

## 核心特性

- **口令与令牌** — PBKDF2-HMAC-SHA256，26 万轮 + 随机盐 + 常量时间比较；JWT Bearer 默认 24 小时；改密自增 `token_version`，旧令牌立即失效
- **无注册入口** — 账号只能由管理员创建；未配 `NAVPANEL_ADMIN_PASSWORD` 时随机生成口令，写 600 权限文件并打印一次日志，杜绝默认弱口令
- **转发头按需信任** — 默认只认直连 IP；`NAVPANEL_TRUST_PROXY_HEADERS=1` 时还要求直连 IP 命中 `NAVPANEL_TRUSTED_PROXY_IPS`（默认 `127.0.0.1,::1`）才读转发头
- **SSRF 多层校验** — 仅 http/https、逐 IP 判 `is_global`、重定向手动跟随最多 3 跳、逐跳复检，内网与 `169.254.169.254` 全拒
- **上传不落原样** — SVG 用 resvg 栅格化成 64×64 PNG 后落盘，不保存原始 SVG，从根上消除存储型 XSS；背景图直接拒收 SVG
- **访客输出前脱敏** — `lan_url` 永不输出，`login_required` 卡片整条过滤、分组整组过滤，公开面板固定输出默认面板
- **防账号枚举** — `/api/panels/{slug}` 所有失败路径统一 `404 {"detail":"面板不可用"}`，不区分原因
- **统一安全响应头** — `X-Content-Type-Options: nosniff`、`X-Frame-Options: DENY`、`Referrer-Policy: no-referrer`、收紧的 CSP；HSTS 默认不下发
- **高影响操作留痕** — 改密、开关访客、用户与用户组管理、数据库转换/回滚/导入等写 `audit_logs`，审计与业务同事务

## 认证与口令

| 项 | 实现 |
| --- | --- |
| 口令存储 | PBKDF2-HMAC-SHA256，26 万轮，随机盐，常量时间比较 |
| 口令长度 | 8–128 |
| 令牌 | JWT，`Authorization: Bearer`，默认 24 小时 |
| 令牌吊销 | `token_version` 自增；Redis 启用时额外维护 `jti` 黑名单 |
| 禁用账号 | 现有令牌立即失效，且不能登录 |
| 登出 | Redis 启用时立即吊销当前 `jti`；未启用时仅客户端丢弃 |
| 权限 | 管理员依赖 `is_admin`；超级管理员（id 最小管理员）不可删除/禁用/降级 |

没有公开注册入口；账号只能由管理员创建。默认管理员口令在未显式配置时随机生成，写入 600 权限文件并打印一次日志，避免“默认弱口令”。

### 预览令牌的只读约束

外观令牌预览需要一个不污染真实数据的会话，因此签发 1 小时、带 `preview` 标记的令牌。中间件对该令牌做了强制只读：

- 请求方法不是 `GET/HEAD/OPTIONS` 且路径以 `/api/` 开头 → 直接 `403`；
- 同时识别前端请求头 `X-Token-Preview: 1` 与服务端签名里的 `preview` 标记，**刻意去掉请求头也挡得住**；
- 预览页在 `sandbox` iframe 中运行，CSP 按实际来源生成白名单。

## 登录与抓取限流

| 限制 | 默认 | 实现 |
| --- | --- | --- |
| 登录失败 | 15 分钟内 10 次（按 IP + 用户名） | 进程内滑动窗口始终生效；Redis 可用时双写共享；任一边达阈值即锁定 |
| 图标抓取 | 每 IP 每小时 30 次 | Redis 启用时生效；按实际外站请求逐次扣配额 |
| Nginx 层 | 登录 10 次/分钟，图标 60 次/分钟，burst 5/20 | 见 `deploy/nginx-navpanel.conf` |

登录计数按账号隔离，避免 NAT 后一个账号输错把同 IP 的所有账号一起锁死。

## 客户端 IP 与反向代理

默认只认**直连 IP**，不信任可伪造的转发头：

- `NAVPANEL_TRUST_PROXY_HEADERS=0`（默认）时忽略 `X-Real-IP` / `X-Forwarded-For`；
- 设为 `1` 后，也只有当直连 IP 命中 `NAVPANEL_TRUSTED_PROXY_IPS`（默认 `127.0.0.1,::1`）才读取转发头。

这保证攻击者不能通过伪造 `X-Forwarded-For` 绕过登录限流或污染审计 IP。反代部署时务必同时配置这两项，否则所有请求会被算成代理的 IP。

## SSRF 防护

图标抓取只允许 http/https，并对目标做多层校验（`app/icons.py`）：

1. 解析域名，逐个 IP 判断 `is_global`；内网、回环、链路本地（含 `169.254.169.254`）全部拒绝；
2. 重定向**手动跟随**，每跳重新校验，最多 3 跳；
3. 响应体积限制：图标 512KB、页面 256KB；像素数上限 2048²；超时 8 秒；
4. 只允许常见图片格式与 SVG；SVG 先栅格化；
5. `NAVPANEL_ALLOW_PRIVATE_ICONS` 是唯一放行内网的总开关，默认关闭。

即便允许抓取内网，也不建议在公网暴露的实例上打开。相关变量见[配置项](/projects/navpanel/reference/02-configuration.html)。

## SVG 与上传内容

- **SVG 图标**：可以上传/抓取，但服务端用 resvg 栅格化为 64×64 PNG 后才落盘，**不保存原始 SVG**。原因是 SVG 可内嵌脚本，同源托管会变成存储型 XSS。
- **背景图**：不接受 SVG，因为原样保存；位图上限 8MB。
- **页脚 HTML**：只允许 `a`/`b`/`strong`/`i`/`em`/`span`/`br`/`small`，`a` 只允许 `href`/`title`/`target`，协议限 `http`/`https`/`mailto`/`tel`，其余剔除。
- **主题令牌**：只接受 `--` 开头的合法 CSS 变量名，每套 ≤100 项，值 ≤100 字符且不含 `<>{};\`；通过 `style.setProperty` 写入，不参与 CSS 文本拼接。

## 访客数据脱敏

公开视图（`/api/public/panel`）与匿名 `/u/<slug>` 在输出前做统一处理：

- `lan_url` **永不输出**；
- `url` 若是私网地址或非常规协议 → 置空；
- `login_required=true` 的卡片**整条过滤**（连标题都不出现）；
- `login_required=true` 的分组整组过滤，组内卡片不会变成“未分组”；
- 地址校验两档：简化（字符串拦截内网 IP/localhost）与严格（DNS 解析后所有 IP 必须公网）；
- 公开面板固定输出默认面板，不支持 `?username=` 枚举；
- 访客没有写路径，写接口一律要求 token。

组员视图在宿主数据的**深拷贝**上过滤，不污染宿主缓存；同一宿主命中多个组时权限取交集。

## 账号枚举防护

- `/u/{slug}` 的 HTML 对所有请求一视同仁，权限完全由数据接口决定；
- `/api/panels/{slug}` 所有失败路径统一 `404 {"detail":"面板不可用"}`，不区分“不存在/无权限/已禁用”；
- 删除账号后的旧 slug 进历史表并标记 `orphaned`，不再指向任何账号。

## 安全响应头

所有响应统一下发：

| 头 | 值 |
| --- | --- |
| `X-Content-Type-Options` | `nosniff` |
| `X-Frame-Options` | `DENY`；`/?tokenPreview=1` 放宽为 `SAMEORIGIN`；`/preview` 不下发该头（由 CSP `frame-ancestors` 约束） |
| `Content-Security-Policy` | `default-src 'self'`；脚本仅同源；样式允许内联；图片允许 `self`/`data:`/`blob:`/http(s)；`object-src 'none'`；`frame-ancestors 'none'` |
| `Referrer-Policy` | `no-referrer` |
| `Cache-Control` | `/api/*` 一律 `no-store` |
| `Strict-Transport-Security` | 默认不下发；显式配置 `NAVPANEL_HSTS_MAX_AGE` 且请求为 HTTPS 时下发 |

HSTS 默认关闭的原因：本地 HTTP 试跑若被浏览器记住 HSTS，会导致后续无法访问；反代已配 HSTS 时也不应重复下发。反代终止 TLS 时必须开启 `NAVPANEL_TRUST_PROXY_HEADERS` 并配置可信 IP，应用才认 `X-Forwarded-Proto: https`。

不做 CORS 放开：接口只服务同源前端，避免把带 token 的接口暴露给任意站点。

## 路径与文件名约束

- 数据库导出的 SQLite 必须落在 `NAVPANEL_DATA_DIR` 内；
- 快照/导出/导入下载只接受对应目录内的**裸文件名**，挡路径穿越与伪装后缀；
- 上传的 SQLite 落在 `imports/`，按文件名读取；
- 静态资源白名单式注册，不把根路径整体挂载，避免吞掉 `/api/*`、`/u/*`。

## 密钥与文件权限

| 文件 | 权限 | 说明 |
| --- | --- | --- |
| `<数据目录>/secret.key` | 自动生成 | JWT 签名密钥；丢失只会让所有人重新登录 |
| `<数据目录>/initial_admin_password.txt` | 600 | 随机初始口令；建议登录后删除或改密 |
| `.env` | 建议 600 | 含管理员口令与密钥；不要提交到仓库 |
| `<数据目录>/navpanel.db` | 运行用户可写 | 含口令哈希与业务数据 |
| `data/backups/*.db` | 运行用户可读 | 全库快照，按敏感数据保管 |

仓库的 `.gitignore` 已排除 `data/`、`.env`、`.env.*`（保留 `.env.example`）。

## 部署加固

### systemd（一键安装）

- 独立系统用户 `navpanel`，无登录 shell；
- `ProtectSystem=strict`、`ProtectHome=true`、`PrivateTmp=true`、`NoNewPrivileges=true`；
- 仅 `ReadWritePaths=/var/lib/navpanel` 可写；
- 只监听 `127.0.0.1:8000`，对外由 Nginx 终止 TLS。

### Docker

- 容器内以 uid/gid `10001` 的非 root 用户运行；
- 数据在命名卷；bind mount 时要先 `chown -R 10001:10001 data`；
- 健康检查 `GET /api/health`。

### 网络

- 不要把 8000 直接暴露到公网；用反向代理 + HTTPS；
- 监控接口 `NAVPANEL_METRICS_TOKEN` 用长随机串，或只允许监控网段访问；
- 定期更新依赖与镜像基础层。

## 审计与可观测性

- 高影响操作写 `audit_logs`：改密、吊销会话、用户/用户组管理、站点访客开关、书签/配置导入导出、背景删除、数据库转换/回滚/导入；
- 审计与业务提交在同一事务，失败不留“成功记录”；恢复类操作在恢复后另起会话写入；
- `/api/metrics` 暴露请求量、耗时直方图、Redis 降级次数、运行时长、构建信息；label 使用路由模板，不带卡片 id/文件名/用户名；
- 日志默认走 stdout，由 journald/容器驱动轮转；需要文件时按大小轮转。

## 已知边界

- JWT 无状态：未启用 Redis 时，登出无法让旧令牌在服务端立即失效，只能等过期或改密/吊销全部设备；
- `iframe` 打开方式受目标站点 `X-Frame-Options`/CSP 限制，这不是本项目的安全缺陷，而是浏览器策略；
- 图标抓取是“服务端替用户访问外站”，严格模式仍无法完全消除 DNS rebinding 的时间窗，公网高安全场景可关闭抓取或仅用图标库；
- 页脚允许受限 HTML，虽然做了白名单清洗，仍建议只由管理员维护；
- 备份文件含全库数据，必须按敏感数据管理。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么 HSTS 默认关闭？</h4>
    <p>本地用 HTTP 试跑时，一旦浏览器记住 HSTS，后续再访问会被强制跳 HTTPS 而打不开；反代若已配 HSTS 也不应重复下发。要启用就设 <code>NAVPANEL_HSTS_MAX_AGE</code>（如 <code>31536000</code>），且只在 HTTPS 响应上下发。</p>
  </div>
  <div class="faq-item">
    <h4>反代之后所有请求都算成同一个 IP，限流还准吗？</h4>
    <p>需要在反代层和 <code>.env</code> 同时配好：应用侧设 <code>NAVPANEL_TRUST_PROXY_HEADERS=1</code>，并把反代直连 IP 写进 <code>NAVPANEL_TRUSTED_PROXY_IPS</code>。只开前者而不配白名单，应用仍按直连 IP 计算。</p>
  </div>
  <div class="faq-item">
    <h4>预览页为什么改不了数据？</h4>
    <p>预览令牌带 <code>preview</code> 标记，中间件对 <code>/api/</code> 下的非 <code>GET/HEAD/OPTIONS</code> 请求直接回 <code>403</code>，且同时校验签名标记与 <code>X-Token-Preview</code> 头，刻意去掉请求头也绕不过。设计目的就是不污染真实数据。</p>
  </div>
  <div class="faq-item">
    <h4>把 <code>NAVPANEL_ALLOW_PRIVATE_ICONS</code> 打开会不会更方便？</h4>
    <p>它是 SSRF 防护的唯一总开关，默认关闭。打开后服务端会替访问者请求任意内网地址，云元数据 <code>169.254.169.254</code> 也在可达范围内，公网暴露的实例不要开。</p>
  </div>
  <div class="faq-item">
    <h4>备份文件要怎么保管？</h4>
    <p><code>data/backups/*.db</code> 是全库快照，含口令哈希与全部业务数据，按敏感数据处理：限制目录权限、随 <code>secret.key</code> 一起备份并加密存放，不要放进可公开访问的目录。</p>
  </div>
</div>