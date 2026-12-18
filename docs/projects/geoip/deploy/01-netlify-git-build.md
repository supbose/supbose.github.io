---
layout: DocLayout
sidebar: false
title: '云端 Git 构建'
tagline: 'netlify.toml 构建命令、deploy-specific Blobs、ignore 规则与首次接入'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Netlify Build / Netlify Blobs / Git'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

云端 Git 构建是 geoip 的推荐部署路线：把仓库接到 Netlify 支持的 Git（GitHub / GitLab），每次 push（含每周数据库更新的自动 push）都会触发 `netlify.toml` 的构建命令，把 `data/` 下的五库写成 **deploy-specific Blobs**，函数用 `getDeployStore` 读取。这条路线的价值在于「push 即带库」——不需要手工上传库，新部署的新实例自动读新库。

源仓库在 `https://cnb.cool/supbose/geoip`，而 cnb.cool 的仓库 Netlify 不能直接连接，因此 `.cnb.yml` 会把指定文件同步到公开仓库 `https://github.com/supbose/a-geoip-api`，Netlify 连接的是后者。数据库每周更新的 GitHub Actions workflow 也跑在这个公开仓库上。两条流水线分工明确：CNB 负责开发同步到 GitHub，GitHub 负责 Netlify 构建与定时更新。

另一条路线是[本地 CLI 部署](/projects/geoip/deploy/02-local-cli-deploy.html)，适合没有 Git 连接或临时验证。

## 核心特性

- **构建命令固定两步** — `node scripts/inject-version.mjs && node scripts/stage-blobs.mjs`，先注入页脚版本、再复制库到 `.netlify/blobs/deploy/geoip/`
- **deploy-specific store** — Netlify 构建结束后把该目录上传为 deploy store，随部署更新；函数优先读它
- **必须每次构建重新生成** — Netlify 每次构建前会清空 `.netlify/blobs/deploy`，仓库里提交的库文件不会被自动上传，所以 `stage-blobs` 不可省
- **ignore 规则精确** — 只改 `design/` 或 `README.md` 时跳过构建；`data/` 与 `public/` 变更必须构建，否则换库不上线
- **esbuild 打包** — `node_bundler = "esbuild"`，入口 import 的 `src/` 内联，函数包不含库
- **不配 memory** — 用平台默认 1GB；Free 计划显式写 memory 会返回 422

## 使用场景

- **首次上线**：把 GitHub 仓库接到 Netlify，push 一次触发完整构建
- **日常发布**：push 代码或库变更后，云端自动重建并带新库上线
- **每周换库**：GitHub Actions 更新 `data/` 并 push，触发同一次构建
- **只改文档**：改 `README.md` 或 `design/` 时构建被 ignore 跳过，省 credits

## 快速上手

### 前置条件

| 项 | 要求 | 说明 |
| --- | --- | --- |
| GitHub 仓库 | `github.com/supbose/a-geoip-api` 已建、公开 | 由 `.cnb.yml` 同步；Netlify 连接它 |
| Netlify 站点 | 已创建并连接该仓库 | 本项目站点名 `geoip-supbose` |
| 库文件 | `data/` 下五库齐备 | 缺全部会在 stage-blobs 阶段退出码 1 |
| Node 运行时 | 满足 `@netlify/blobs` 要求 | 本地自检建议 Node 22+ |

### 首次接入

1. 在 Netlify 新建站点，选择「Import from Git」，指向 `https://github.com/supbose/a-geoip-api`
2. 构建设置由 `netlify.toml` 提供，无需在界面手填：`publish = "public"`、`functions = "netlify/functions"`、build command 见下
3. 触发一次部署（首次 push 或手动 Deploy），观察构建日志里 `inject-version` 与 `stage-blobs` 两步

```bash
# 构建日志中的关键输出（stage-blobs）
[stage-blobs] GeoLite2-City.mmdb  xxx.xMB
[stage-blobs] GeoLite2-ASN.mmdb   xx.xMB
[stage-blobs] qqwry.ipdb          4x.xMB
[stage-blobs] ip2region_v4.xdb    xx.xMB
[stage-blobs] ip2region_v6.xdb    xx.xMB
[stage-blobs] 已写入 .netlify/blobs/deploy/geoip：xxx.xMB，用时 xxxms
```

4. 部署完成后访问 `https://<站点>/api/geoip/223.5.5.5` 与 `/api/geoip/healthz` 验证，见[接口上手](/projects/geoip/guide/01-getting-started.html)

### 构建命令拆解

```bash
# netlify.toml 的 [build] command
node scripts/inject-version.mjs && node scripts/stage-blobs.mjs
```

- `inject-version.mjs`：读 `package.json.version`，替换 `public/index.html` 里 `<span data-app-version>` 的文本为 `v<version>`；用 `data-app-version` 属性定位、幂等（版本相同不写文件）
- `stage-blobs.mjs`：把 `GEOIP_DATA_DIR`（默认 `data/`）下五个库复制到 `.netlify/blobs/deploy/<BLOB_STORE>/`（默认 `geoip`）；先删旧目录再重建；`Country-without-asn.mmdb` 仅留档、不上传；缺全部库退出码 1，缺部分告警跳过

### ignore 规则

```text
test -n "$CACHED_COMMIT_REF" && git diff --quiet $CACHED_COMMIT_REF $COMMIT_REF -- . ':(exclude)design' ':(exclude)README.md' || exit 1
```

退出码 0 = 跳过构建，非 0 = 继续构建。含义：

| 改动 | 是否构建 | 原因 |
| --- | --- | --- |
| 只改 `design/`（UI 设计稿） | 跳过 | 设计稿不参与发布 |
| 只改 `README.md` | 跳过 | 文档不影响站点 |
| 改 `data/`（库） | 构建 | 需 stage-blobs 写入 deploy store |
| 改 `public/`（含 LICENSE.md） | 构建 | 站点内容直接决定对外页面 |
| 改 `src/` / `netlify/functions/` | 构建 | 函数代码变更 |
| 首次构建无 `$CACHED_COMMIT_REF` | 构建 | 取不到基线时照常构建 |

## 配置

| 配置项 | 值 | 出处 |
| --- | --- | --- |
| 函数目录 | `netlify/functions` | `netlify.toml [build] functions` |
| 发布目录 | `public` | `netlify.toml [build] publish` |
| 构建命令 | 两步脚本 | `netlify.toml [build] command` |
| 打包器 | `esbuild` | `netlify.toml [functions] node_bundler` |
| 函数内存 | 平台默认 1GB | 不显式配置 |
| Store 名 | `geoip`（`BLOB_STORE` 可改） | `stage-blobs.mjs` 与函数一致 |
| 目标 Git | `github.com/supbose/a-geoip-api` | `.cnb.yml` sync settings.target_url |

`.cnb.yml` 的同步 `include` 明确列出函数实际加载的五库与 `data/LICENSE.md`；留档的 `Country-without-asn.mmdb` 与 `.sha256sum` 不外发；`.workbuddy/`（工作日志与 skill）、设计稿、评估报告等私有目录也不外发。

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 换库后线上没变 | 是否 push 到 GitHub、`data/` 是否在 include 列表 | CNB 同步 include 必须含库文件，Netlify 连接的 GitHub 仓库才会收到变更 |
| 只改 README 后部署没更新 | ignore 规则是否命中 | 这是预期行为：只改文档不构建；要强制构建可改一个 `public/` 或 `src/` 文件 |
| stage-blobs 退出码 1 | `data/` 是否为空或路径错 | `GEOIP_DATA_DIR` 默认 `data/`，找不到目录或无库文件会退出 |
| 函数报模块找不到 | 是否把 `@netlify/blobs` 改成动态 import | `src/store.mjs` 必须静态 import，esbuild 才能打包 |

<div class="faq">
  <div class="faq-item">
    <h4>为什么仓库提交了库文件还要 stage-blobs？</h4>
    <p>Netlify 每次构建前会清空 <code>.netlify/blobs/deploy</code>，仓库里提交的文件不会被自动上传；必须在构建命令里把 <code>data/</code> 重新复制进去，Netlify 才会在构建结束后上传成 deploy Blobs。</p>
  </div>
  <div class="faq-item">
    <h4>deploy store 和站点级 store 有什么区别？</h4>
    <p>deploy store 随每次构建生成、是首选来源；站点级 store 跨部署保留，供本地 CLI 部署路线使用。函数 <code>openStore()</code> 先读 deploy store，取不到再回退站点级 store。</p>
  </div>
  <div class="faq-item">
    <h4>能在 Netlify 界面手填构建设置吗？</h4>
    <p>不需要也不能覆盖：<code>netlify.toml</code> 是权威配置。手填的构建命令若漏掉 stage-blobs，函数将读不到库、healthz 503。</p>
  </div>
</div>

更多见[本地 CLI 部署](/projects/geoip/deploy/02-local-cli-deploy.html)与[换库、版本与回滚](/projects/geoip/deploy/04-upgrade-rollback.html)。
