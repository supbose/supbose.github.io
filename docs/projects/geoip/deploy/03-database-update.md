---
layout: DocLayout
sidebar: false
title: '每周自动更新数据库'
tagline: 'GitHub Actions 定时、sha256 幂等、ACCESS_TOKEN 与 Netlify 计费边界'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'GitHub Actions / Node.js / sha256'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

`data/` 下的五库由 `.github/workflows/deploy.yml` 每周自动更新一次：北京时间每周一 00:00（UTC 周日 16:00，`cron: '0 16 * * 0'`）拉取上游最新版，按 sha256 / release digest 与本地比对，**只在内容真正变化时**覆盖 `data/` 并 commit + push；无变化则不产生空提交、不触发部署。push 到 GitHub main 后，若 Netlify 已连接该仓库，云端构建会自动执行 `stage-blobs` 把新库上线。

更新逻辑在 `scripts/update-databases.mjs`：release 源先用 GitHub API 返回的 `digest`（sha256）与本地比对，一致则免下载；其余情况下载到内存后按 sha256 比对，只有不同才原子写入。下载内容做 1MB 下限校验，避免把错误页或截断文件写进库。单个源失败仅告警，不影响其余源，也不会写坏本地文件。

## 核心特性

- **定时 + 手动** — `schedule` 每周一北京时间 00:00，另支持 Actions 页面手动触发（`workflow_dispatch`）
- **sha256 幂等** — release 源用 API digest 免下载，其余下载后比对，一致即跳过
- **原子替换** — 同目录临时文件 + rename，不跨盘、兼容 Windows，不会留下半截库
- **失败隔离** — 单源失败仅告警、不覆盖本地文件；`failed=<n>` 写入 GITHUB_OUTPUT
- **并发保护** — `concurrency.group = update-databases`、`cancel-in-progress: false`，定时与手动触发不重叠
- **每周而非每天** — Netlify Free 每月 300 credits、生产部署 15 credits/次；每天约 30 次 = 450 超额会导致站点暂停，每周约 4 次 = 60 留在额度内

## 使用场景

- **自动保持数据新鲜**：每周一上游发布后自动同步，无需人工干预
- **手动立即更新**：上游刚发布、不想等到周一，在 Actions 页面点「Run workflow」
- **验证库完整性**：更新后 workflow 有条件地跑 `stage-blobs` 校验；本地用 `npm run verify` 全量自检
- **观察更新结果**：看 workflow 日志的 `[db-update]` 输出与 `changed` / `failed`

## 快速上手

### 前置条件

| 项 | 要求 | 说明 |
| --- | --- | --- |
| GitHub 仓库 | `github.com/supbose/a-geoip-api` 已建、公开、启用 Actions | 由 `.cnb.yml` 同步 |
| ACCESS_TOKEN | 配在 Settings → Secrets and variables → Actions | classic PAT 勾 `repo`，或 fine-grained PAT 授予目标仓库 `Contents: write` |
| Netlify 连接 | 站点已连接该 GitHub 仓库 | push 触发云端构建 |
| Node 版本 | workflow 用 `actions/setup-node@v4`，`node-version: 20` | 更新脚本只用内置模块 |

### 配置 secret

1. 生成 PAT：classic 勾 `repo`，或 fine-grained 对 `supbose/a-geoip-api` 授予 `Contents: write`
2. 在 GitHub 仓库 `Settings → Secrets and variables → Actions` 新建名为 `ACCESS_TOKEN` 的 secret
3. 无需为拉取外部数据配 token：所有外部源匿名访问，带无效 token 反而鉴权失败

### 数据源与更新逻辑

| 库 | 源 | 类型 | 比对方式 |
| --- | --- | --- | --- |
| `GeoLite2-City.mmdb` | `P3TERX/GeoLite.mmdb` latest release | release | API `digest` 预比对，不一致再下载比对 sha256 |
| `GeoLite2-ASN.mmdb` | `P3TERX/GeoLite.mmdb` latest release | release | 同上 |
| `qqwry.ipdb` | `nmgliangwei/qqwry.ipdb` latest release | release | 同上 |
| `ip2region_v4.xdb` | `lionsoul2014/ip2region` master 分支 `data/` 原始文件 | raw | 下载后比对 sha256 |
| `ip2region_v6.xdb` | 同上 | raw | 同上 |

workflow 的 `permissions.contents: write` 仅声明写入意图；使用 PAT 时权限由 token 本身决定，该设置对 PAT 不生效。检出步骤把 checkout 的 `token` 参数设为 &#123;&#123; secrets.ACCESS_TOKEN &#125;&#125;（GitHub Actions 表达式），使后续 `git push` 被允许。

### 提交与部署链

```bash
# workflow 里 changed=true 时的提交步骤
git config user.name "github-actions[bot]"
git config user.email "github-actions[bot]@users.noreply.github.com"
git add data/
git diff --cached --quiet && exit 0   # 无实际变更跳过提交
git commit -m "chore(db): 每周自动更新 IP 数据库"
git push
```

- PAT 触发的 push 会触发 GitHub push 事件，但本 workflow 只监听 `schedule` / `workflow_dispatch`，**没有 push 触发器**，不会自我循环
- push 后 Netlify 云端构建触发 `netlify.toml` 的 `stage-blobs`，把新库上传为 deploy Blobs
- `changed != 'true'` 时 workflow 走「无更新提示」步骤，不提交、不部署

### 手动更新与验证

```bash
# 本地手动跑更新脚本（匿名拉取，无需 token）
node scripts/update-databases.mjs

# 用生产库做全量自检
GEOIP_SOURCE_DIR=data GEOIP_CITY=data/GeoLite2-City.mmdb GEOIP_ASN=data/GeoLite2-ASN.mmdb npm run verify
```

脚本输出示例：

```text
[db-update] GeoLite2-City.mmdb: 已是最新 · v2026xxxx
[db-update] qqwry.ipdb: 已更新 4x.xMB · v2026xxxx
[db-update] 完成：1 个库更新，0 个拉取失败
  更新：qqwry.ipdb 4x.xMB · v2026xxxx
```

## 配置

| 配置项 | 值 | 说明 |
| --- | --- | --- |
| cron | `0 16 * * 0` | UTC 周日 16:00 = 北京时间周一 00:00 |
| `workflow_dispatch` | 启用 | 支持手动触发 |
| `concurrency.group` | `update-databases` | 同一 workflow 只允许一个实例 |
| `cancel-in-progress` | `false` | 不取消正在运行的实例 |
| `timeout-minutes` | 20 | job 超时 |
| `permissions.contents` | `write` | 声明写入意图（PAT 下由 token 决定） |
| `GITHUB_OUTPUT` | Actions 自动提供 | 写入 `changed` / `failed` |
| `MIN_SIZE` | 1MB | 下载下限，低于视为失败 |
| 重试 | 3 次（间隔 2s/4s） | API 超时 30s、二进制 180s |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| workflow 不触发 | 仓库是否公开、Actions 是否启用、cron 时区 | GitHub Actions cron 按 UTC；北京时间周一 00:00 对应 UTC 周日 16:00 |
| push 被拒（403/128） | `ACCESS_TOKEN` 是否配置、权限是否够 | classic 需 `repo`，fine-grained 需目标仓库 `Contents: write`；`GITHUB_TOKEN` 在当前环境不可用 |
| 更新失败但本地库完好 | `[db-update]` 日志的失败源 | 单源失败仅告警、不写库；下次运行会重试 |
| 更新成功但线上没变 | Netlify 是否连接该 GitHub 仓库 | push 需触发云端构建才算上线；未连接时需手动部署 |
| 站点某月显示不可用 | Netlify 用量是否超 300 credits | 每天更新会超额；保持每周频率 |

<div class="faq">
  <div class="faq-item">
    <h4>为什么不用 GITHUB_TOKEN？</h4>
    <p>当前环境 <code>GITHUB_TOKEN</code> 不可用，workflow 改用 <code>ACCESS_TOKEN</code>（PAT）。PAT 的 push 会触发其他 on:push workflow，但本 workflow 自身没有 push 触发器，不会循环。</p>
  </div>
  <div class="faq-item">
    <h4>外部数据源要 token 吗？</h4>
    <p>一律匿名。<code>update-databases.mjs</code> 不接收也不使用 <code>ACCESS_TOKEN</code>；带无效 token 请求 GitHub 外部仓库会鉴权失败。PAT 只用于 workflow 内的 git push。</p>
  </div>
  <div class="faq-item">
    <h4>更新后为什么要跑 stage-blobs 校验？</h4>
    <p>确认五库文件齐备且可正常复制，避免把残缺状态提交上去。CI runner 生成的 <code>.netlify/blobs/deploy/</code> 是临时的、不入 git；真正上线依赖 push 后 Netlify 云端构建再跑一次。</p>
  </div>
</div>

更多见[换库、版本与回滚](/projects/geoip/deploy/04-upgrade-rollback.html)与[配置项](/projects/geoip/reference/02-configuration.html)。
