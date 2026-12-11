---
layout: DocLayout
sidebar: false
title: 'systemd 与一键安装'
tagline: '发布包 install.sh 一行装成 systemd 服务：建用户装依赖写 .env，装定时备份，重跑即升级'
parent: '/projects/navpanel/'
icon: /icons/navpanel.svg
---

[← 返回 NavPanel](/projects/navpanel/)

## 介绍

生产机推荐用发布包里的 `install.sh`。它一次做完建系统用户、装 venv 与依赖、生成 `.env`、安装 systemd 单元、启动并自检；再执行同一条命令即升级。默认安装目录 `/opt/navpanel`、数据目录 `/var/lib/navpanel`、监听 `127.0.0.1:8000`（对外走反向代理）。

`install.sh` 有两条来源：仓库 `deploy/install.sh` 与发布包生成的 `install.sh` **不是同一个文件**——发布包版本在第 3、4 行注入了源码包地址与 SHA256，直接用仓库版部署会因“缺源码包地址”退出。手工使用仓库版须加 `--archive` 显式指定，或改用发布目录里那份。

不想用脚本时，`deploy/navpanel.service` 与手工步骤同样可用（见「快速上手 → 手工部署」），代价是要自己建用户、建 venv、构建前端。

## 核心特性

- **一行安装** — `curl -fsSL <install.sh 地址> | tr -d '\r' | sudo bash` 完成建用户、装依赖、写 `.env`、装 unit、启动自检
- **重跑即升级** — 同一条命令再执行：代码与依赖更新、服务重启，`.env` 与数据目录保留
- **完整性校验** — 默认拉同目录源码包并校验 SHA256，不匹配拒绝安装；换地址须同时给 `--sha256` 或显式 `--no-sha256`
- **依赖自探测** — 前置只要 root、`curl` 或 `wget`、Python 3.11+；venv、tar、useradd、systemctl 逐个探测，按发行版用 apt/dnf/yum/apk/zypper 补装
- **解释器按序挑选** — `python3.13 → 3.12 → 3.11 → python3` 取第一个达标的，也可用 `PYTHON_BIN` 显式指定
- **前端产物随包** — 直接用安装包里已压缩好的产物，服务器上不现场构建、不需要 Node
- **失败自动回滚** — 安装后自检，失败回滚代码、`.env` 与 unit 快照
- **定时备份** — 顺带装 `navpanel-backup.service` + `.timer`，每天 `03:17` 左右执行 `auto_backup.py --keep 14`
- **可卸载** — `deploy/uninstall.sh` 默认删服务与代码、保留数据，`--purge-data` 才连数据一起删

## 使用场景

- **生产机首次部署**：一台干净的 Linux，一条命令得到开机自启的 systemd 服务
- **原地升级**：重新执行发布包 `install.sh`，失败自动回滚，`.env` 与数据不动
- **非交互批量安装**：CI 或脚本环境用参数 + `ADMIN_PASSWORD` 环境变量，避开交互向导与 history 留痕
- **自定义目录/用户**：已有 systemd 管理规范时按手工步骤部署，再按需改 unit 路径
- **清理下线**：`uninstall.sh` 分三档——保留数据、删服务与代码、连数据删除

## 快速上手

前置：root 权限、`curl` 或 `wget`、Python 3.11+。

### 一行安装

```bash
curl -fsSL <install.sh 地址> | tr -d '\r' | sudo bash
```

- 默认安装目录 `/opt/navpanel`，数据目录 `/var/lib/navpanel`，监听 `127.0.0.1:8000`；
- 不传口令时随机生成，写入 600 权限的 `.env`，结束只提示位置；
- `tr -d '\r'` 防止脚本被 Windows 工具转成 CRLF 后 bash 报 `$'\r': command not found`；
- 再次执行同一条命令即升级：代码与依赖更新、服务重启，`.env` 与数据目录保留。

### 自定义端口与口令

```bash
# 下载后交互输入口令（不回显、不进 history）
curl -fsSL <install.sh 地址> -o install.sh
sed -i 's/\r$//' install.sh
sudo bash install.sh --port 8080

# 自动化：用 env 显式把口令带过 sudo
read -rs -p '管理员口令: ' PW; echo
sudo env ADMIN_PASSWORD="$PW" bash install.sh --port 8080
```

`--admin-password` 与位置参数仍兼容，但口令会进 shell history，不推荐。

### 读取随机口令

```bash
grep '^NAVPANEL_ADMIN_PASSWORD=' /opt/navpanel/.env | cut -d= -f2-
```

该文件权限 600，仅 root 可读。

### 交互向导

```bash
sudo bash deploy/install-wizard.sh
# 或 sudo bash deploy/install.sh（无参数且在终端里会自动进向导）
```

菜单：安装/升级、卸载。安装流程可设置：

- 代码目录、数据目录、端口；
- 管理员账号与口令；
- pip 镜像源；
- 站点域名；
- 是否开启 Let's Encrypt HTTPS（写 Nginx 配置并 reload）。

非交互环境（CI、管道）不要用向导，直接用 `install.sh` 带参数。

### 手工部署（不使用 install.sh）

适合需要自定义目录、用户或已有 systemd 管理规范的场景。

```bash
# 1) 系统用户
sudo useradd -r -s /usr/sbin/nologin -d /opt/navpanel navpanel

# 2) 代码与依赖
sudo -u navpanel git clone <repo> /opt/navpanel
cd /opt/navpanel
sudo -u navpanel python3 -m venv .venv
sudo -u navpanel .venv/bin/pip install -c constraints.txt -r requirements.txt

# 3) 前端产物（需要 Node）
sudo -u navpanel npm install
sudo -u navpanel npm run build:html
sudo -u navpanel npm run build:html:check

# 4) 配置
sudo -u navpanel cp .env.example .env
sudo -u navpanel sed -i "s/^NAVPANEL_ADMIN_PASSWORD=.*/NAVPANEL_ADMIN_PASSWORD=$(openssl rand -base64 24 | tr -d '/+=')/" .env
sudo chmod 600 /opt/navpanel/.env

# 5) systemd
sudo cp deploy/navpanel.service /etc/systemd/system/navpanel.service
sudo systemctl daemon-reload
sudo systemctl enable --now navpanel
systemctl status navpanel --no-pager
curl -fsS http://127.0.0.1:8000/api/health
```

路径不同（例如装在 `/srv/navpanel`）时，要同步改 unit 里的三处路径与 `ReadWritePaths`。

### 每日定时备份

安装脚本会装 `/etc/systemd/system/navpanel-backup.service` 与 `/etc/systemd/system/navpanel-backup.timer`：

```bash
sudo systemctl enable --now navpanel-backup.timer
systemctl list-timers navpanel-backup.timer
```

- 每天 `03:17` 左右触发，`Persistent=true`（错过的班次开机补跑），`RandomizedDelaySec=5m`；
- 执行 `auto_backup.py --keep 14`，只清理 `snapshot` 类型，`pre-restore` 永久保留；
- 手工触发：`sudo systemctl start navpanel-backup.service`。

数据目录不在 `/var/lib/navpanel` 时，需要把 service 里的 `StateDirectory` / `ReadWritePaths` 改成实际目录。

### 卸载

```bash
sudo bash deploy/uninstall.sh                    # 交互确认，保留数据
sudo bash deploy/uninstall.sh --yes              # 不询问，删除服务与代码
sudo bash deploy/uninstall.sh --yes --purge-data # 连数据一起删（不可恢复）
```

默认：停服务 → 禁用并删除 systemd 单元 → 删除代码目录（含 `.venv` 与 `dist`）→ **保留数据目录**。删除系统用户需显式选项：

```bash
sudo bash deploy/uninstall.sh --yes --remove-user
```

## 配置

### install.sh 参数

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `--install-dir DIR` | `/opt/navpanel` | 代码目录 |
| `--data-dir DIR` | `/var/lib/navpanel` | 数据目录 |
| `--port PORT` | `8000` | 只监听 `127.0.0.1`，对外走反代 |
| `--admin-username NAME` | `admin` | 仅首次建库生效 |
| `--admin-password PWD` | 空 | 不推荐（进 history） |
| `--run-user USER` | `navpanel` | 运行用户 |
| `--pip-index URL` | 空 | pip 镜像源 |
| `--archive URL` | 打包注入 | 源码 tar.gz 地址；换地址须同时给 `--sha256` 或 `--no-sha256` |
| `--sha256 HEX` | 打包注入 | 校验源码包；不匹配拒绝安装 |
| `--no-sha256` | — | 显式跳过校验（仅自建镜像等另有完整性保障的场景） |
| `--wizard` | — | 进入交互式安装向导 |
| `--no-user` | — | 不创建系统用户 |
| `--no-systemd` | — | 不安装 systemd 单元 |
| `--no-deps` | — | 跳过 pip 安装 |
| `--no-auto-apt` / `--no-auto-deps` | — | 缺依赖只提示，不自动安装 |
| `--check-deps` | — | 只检查依赖并退出，不装包、不改系统 |
| `--no-start` | — | 装完不启动 |
| `--force` | — | 已存在 `.env` 也重建（会重新生成密钥与口令） |
| `-h, --help` | — | 帮助 |

行为要点：拉同目录源码包并默认校验 SHA256；建 venv、装依赖、生成 `.env`（随机密钥 + 随机或指定口令）；前端产物取自安装包，不现场构建。

### systemd 单元关键设定

`deploy/navpanel.service` 的关键设定：

- `User=navpanel`、`WorkingDirectory=/opt/navpanel`；
- `EnvironmentFile=/opt/navpanel/.env`，进程环境变量优先；
- `ExecStart=.venv/bin/python scripts/serve_html.py --host 127.0.0.1 --port 8000`；
- `StateDirectory=navpanel` 自动创建 `/var/lib/navpanel` 并授权；
- `ProtectSystem=strict` 等加固，只允许 `/var/lib/navpanel` 可写；
- `StartLimitIntervalSec=60` + `StartLimitBurst=5`：产物过期等硬错误不会无限重启刷日志。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>直接传仓库版 install.sh 到服务器，报“缺源码包地址”？</h4>
    <p>仓库版与发布包版本不是同一文件——发布包版第 3、4 行注入了源码包地址与 SHA256。改用发布目录里那份，或给仓库版加 <code>--archive</code> + <code>--sha256</code>。</p>
  </div>
  <div class="faq-item">
    <h4>执行报 <code>$'\r': command not found</code>？</h4>
    <p>脚本被 Windows 工具转成了 CRLF。用 <code>curl -fsSL ... | tr -d '\r' | sudo bash</code>，或下载后 <code>sed -i 's/\r$//' install.sh</code>。</p>
  </div>
  <div class="faq-item">
    <h4>提示 <code>需要 Python 3.11+</code>？</h4>
    <p>源里没有达标解释器。装 3.12 / 3.11，或用 <code>PYTHON_BIN</code> 指定解释器路径。</p>
  </div>
  <div class="faq-item">
    <h4>依赖装不上，或服务启动即 failed？</h4>
    <p>先 <code>sudo bash install.sh --check-deps</code> 看缺什么；或 <code>--no-auto-deps</code> 自行安装。服务 failed 看 <code>journalctl -u navpanel -n 100 --no-pager</code>，最常见原因是 <code>dist/html</code> 缺失或过期。</p>
  </div>
  <div class="faq-item">
    <h4>端口被占、升级失败怎么办？</h4>
    <p>端口用 <code>ss -lntp | grep ':8000'</code> 查占用者，换 <code>--port</code> 或停掉旧进程。升级失败时安装脚本会回滚到快照，查 <code>journalctl</code> 与 <code>/var/backups/navpanel</code>。</p>
  </div>
</div>

后续 HTTPS 与证书续期见 [Nginx 与 HTTPS](/projects/navpanel/deploy/03-nginx-and-https.html)，升级与回滚见 [升级、备份与回滚](/projects/navpanel/deploy/04-upgrade-backup-rollback.html)。