---
layout: DocLayout
sidebar: false
title: 'Nginx 与 HTTPS'
tagline: 'Nginx 终止 TLS 反代 127.0.0.1:8000：双层限流、真实 IP 透传、单边 HSTS 与证书自动续期'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

推荐拓扑是 **Nginx 终止 TLS → 127.0.0.1:8000（uvicorn）**。应用只监听回环地址，不直接面对公网，HTTPS、限流、上传体积都在 Nginx 这一层处理。

仓库自带示例配置 `deploy/nginx-navpanel.conf`，下文所有片段与数值都以它为准：`upstream` 指向 `127.0.0.1:8000` 并 `keepalive 16`，80 端口只留 ACME 校验与跳转，443 承担 TLS 与反代，登录与图标两个 `limit_req_zone` 分别限到 `10r/m` 与 `60r/m`。

证书链路由 certbot（webroot 方式）签发，续期脚本 `deploy/renew-cert.sh` 可装 systemd timer 每天两次带随机延迟执行。

## 核心特性

- **TLS 终止在边缘** — 443 server 只做 TLS 与 `proxy_pass`，`ssl_protocols TLSv1.2 TLSv1.3`，`server_tokens off`
- **会话复用** — `ssl_session_cache shared:navpanel_ssl:10m`、`ssl_session_timeout 1d`、`ssl_session_tickets off`
- **双层限流** — 登录 `10r/m`（burst 5）、图标抓取 `60r/m`（burst 20），`limit_req_status 429`；与应用内账号锁定互不替代
- **单边 HSTS** — Nginx 下发 `Strict-Transport-Security "max-age=31536000; includeSubDomains"`，应用侧 `NAVPANEL_HSTS_MAX_AGE` 保持 `0`
- **真实 IP 透传** — `Host` / `X-Real-IP` / `X-Forwarded-For` / `X-Forwarded-Proto` / `X-Forwarded-Host` 五个头 + 应用侧白名单
- **长连接复用** — `proxy_http_version 1.1` + `Connection ""` + `upstream keepalive 16`，减少后端握手
- **大文件直下** — `/api/database/download` 关闭 `proxy_buffering`，快照不落代理临时盘
- **上传体积 10m** — `client_max_body_size 10m` 覆盖背景图 8MB 上限，`client_body_timeout 30s`
- **证书续期脚本** — `deploy/renew-cert.sh` 支持 `--dry-run` 演练与 `--install-timer` 装 timer，续期成功自动 `systemctl reload nginx`

## 使用场景

- **公网发布**：单域名 + Let's Encrypt 免费证书，应用不暴露端口
- **内网 HTTPS**：换成内网 CA 或自签证书时，配置结构与限流区照搬
- **防刷与审计**：登录爆破、图标抓取分别限流，同时保证审计日志记录真实客户端 IP
- **混合内容排查**：HTTPS 页面引用 `http://` 外链图标/背景时定位到具体资源
- **证书到期兜底**：用 timer 自动续期，或 `--dry-run` 先验证 80 端口与 webroot 是否可达

## 快速上手

### 写入配置

`deploy/nginx-navpanel.conf` 的完整结构：

```nginx
# 限流区
limit_req_zone $binary_remote_addr zone=navpanel_login:10m rate=10r/m;
limit_req_zone $binary_remote_addr zone=navpanel_icon:10m  rate=60r/m;

upstream navpanel_backend {
    server 127.0.0.1:8000;
    keepalive 16;
}

# 80：ACME 校验 + 跳转 HTTPS
server {
    listen 80;
    server_name nav.example.com;

    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }
    location / {
        return 301 https://$host$request_uri;
    }
}

# 443：TLS + 反代
server {
    listen 443 ssl;
    server_name nav.example.com;

    ssl_certificate     /etc/letsencrypt/live/nav.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/nav.example.com/privkey.pem;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_session_cache   shared:navpanel_ssl:10m;
    ssl_session_timeout 1d;
    ssl_session_tickets off;

    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    server_tokens off;

    client_max_body_size 10m;
    client_body_timeout 30s;

    proxy_http_version 1.1;
    proxy_set_header Host              $host;
    proxy_set_header X-Real-IP         $remote_addr;
    proxy_set_header X-Forwarded-For   $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header X-Forwarded-Host  $host;
    proxy_set_header Connection        "";

    location / {
        proxy_pass http://navpanel_backend;
    }

    location = /api/auth/login {
        limit_req zone=navpanel_login burst=5 nodelay;
        limit_req_status 429;
        proxy_pass http://navpanel_backend;
    }

    location ^~ /api/icons {
        limit_req zone=navpanel_icon burst=20 nodelay;
        limit_req_status 429;
        proxy_pass http://navpanel_backend;
    }

    location ^~ /api/database/download {
        proxy_buffering off;
        proxy_pass http://navpanel_backend;
    }
}
```

### 首次签发证书

```bash
sudo mkdir -p /var/www/certbot
sudo certbot certonly --webroot -w /var/www/certbot \
  -d nav.example.com \
  --deploy-hook 'systemctl reload nginx'
```

签发前确认：

1. 域名 A/AAAA 已指向本机；
2. 80 端口可访问，且 `/.well-known/acme-challenge/` 指向 `/var/www/certbot`；
3. Nginx 配置已 `nginx -t` 通过并 reload。

### 续期

`deploy/renew-cert.sh` 处理 Let's Encrypt 续期：

```bash
sudo bash deploy/renew-cert.sh                  # 立即检查（到期前 30 天内才真正续）
sudo bash deploy/renew-cert.sh --dry-run        # 演练，不动现有证书
sudo bash deploy/renew-cert.sh --install-timer  # 装 systemd timer，每天两次随机延迟续期
```

`--install-timer` 会创建 `navpanel-cert-renew.service` / `.timer`，启用后每天两次带随机延迟执行。

### 反向代理检查

```bash
# 健康检查走 HTTPS
curl -fsS https://nav.example.com/api/health

# 安全头
curl -sI https://nav.example.com/ | grep -Ei 'strict-transport|content-security|x-frame|referrer|nosniff'

# 真实 IP 是否生效：登录失败几次后看审计/日志里的 IP 是否为你自己的地址
curl -s -X POST https://nav.example.com/api/auth/login \
  -H 'Content-Type: application/json' -d '{"username":"admin","password":"wrong"}'
```

如果审计里 IP 一直是 `127.0.0.1`，说明 `NAVPANEL_TRUST_PROXY_HEADERS` 没开或白名单没包含代理地址。

## 配置

### 应用侧环境变量

放在 `/opt/navpanel/.env`（systemd）或 compose 的 `environment`（Docker）：

```bash
NAVPANEL_TRUST_PROXY_HEADERS=1
NAVPANEL_TRUSTED_PROXY_IPS=127.0.0.1,::1
NAVPANEL_METRICS_TOKEN=<长随机串>
# HSTS 交给 Nginx，应用侧保持关闭
# NAVPANEL_HSTS_MAX_AGE=0
```

改完重启服务：

```bash
sudo systemctl restart navpanel
# 或 docker compose restart navpanel
```

### 真实 IP 与 HSTS 的取值

- 应用默认**不信任**转发头（`NAVPANEL_TRUST_PROXY_HEADERS=0`），只认直连 IP；反代部署必须开启并把代理直连 IP 加白名单，否则登录限流、图标限流、审计 IP 都会变成 `127.0.0.1`，所有人共用一个计数桶
- 只有应用确实只接受来自该代理的连接时才开启，否则客户端可以伪造 `X-Forwarded-For`
- HSTS 只配一边：示例在 Nginx 下发，应用侧 `NAVPANEL_HSTS_MAX_AGE` 保持 `0`，避免重复下发两条不同的 HSTS
- 没有反代、直接由应用终止 TLS 时，才设 `NAVPANEL_HSTS_MAX_AGE=31536000`，并确认 `X-Forwarded-Proto` 可信
- `includeSubDomains` 只有在**所有子域都支持 HTTPS** 时才安全

### 证书续期参数

| 项 | 默认 | 说明 |
| --- | --- | --- |
| `WEBROOT` | `/var/www/certbot` | webroot 校验目录 |
| `RELOAD_CMD` | `systemctl reload nginx` | 续期成功后执行 |
| `CERT_NAME` | 自动推断 | 证书名 |
| `LOG_FILE` | `/var/log/navpanel-cert-renew.log` | 续期日志 |

### 限流、体积与连接

- 登录：`10r/m`，burst 5；图标抓取：`60r/m`，burst 20——与应用内限流是两层独立防线，Nginx 挡高频，应用按业务规则锁定账号
- `client_max_body_size 10m` 覆盖背景图 8MB 上限；若还要经代理上传更大的数据库快照，按需调大
- `/api/database/download` 关闭 `proxy_buffering`，避免大文件先落代理临时盘
- `proxy_http_version 1.1` + `Connection ""` + `upstream keepalive 16` 复用后端连接，降低首屏延迟

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>502 Bad Gateway？</h4>
    <p>后端没起或端口不对。查 <code>systemctl status navpanel</code> 与 <code>curl 127.0.0.1:8000/api/health</code>。</p>
  </div>
  <div class="faq-item">
    <h4>上传报 413？</h4>
    <p><code>client_max_body_size</code> 太小，按需从 <code>10m</code> 调大。</p>
  </div>
  <div class="faq-item">
    <h4>登录一直 429？</h4>
    <p>Nginx 限流或应用锁定，先看响应头与审计日志。</p>
  </div>
  <div class="faq-item">
    <h4>HTTPS 能开但提示混合内容？</h4>
    <p>页面里引用了 <code>http://</code> 外链图标/背景，改用 https 或本地资源。</p>
  </div>
  <div class="faq-item">
    <h4>证书续期失败？</h4>
    <p>80 端口不可达、webroot 路径不对，用 <code>--dry-run</code> 看 ACME 输出。</p>
  </div>
  <div class="faq-item">
    <h4>页面被第三方 iframe 嵌入时被 CSP 拦下？</h4>
    <p>默认 <code>frame-ancestors 'none'</code>，不允许被第三方 iframe 嵌入；如需嵌入要改策略并评估风险。</p>
  </div>
</div>

更多启动类问题见 [故障排查](/projects/navpanel/dev/04-troubleshooting.html)。