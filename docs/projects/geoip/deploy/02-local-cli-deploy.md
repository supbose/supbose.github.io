---
layout: DocLayout
sidebar: false
title: '本地 CLI 部署'
tagline: '登录与 link、站点级 store 上传、GEOIP_SKIP_DEPLOY_STORE 的作用'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Netlify CLI / Netlify Blobs（站点级 store）'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

本地 CLI 部署是 geoip 的第二条路线，适用于不把仓库接到 Netlify Git、或需要在本地直接发版的场景。它与云端构建的核心区别在于**库怎么进 Blobs**：Netlify CLI 能写站点级 store（`getStore`），但不能写 deploy-specific store（`getDeployStore`），构建阶段的 blobs upload 会报 `ExpiredToken`。因此本地路线把库一次性上传到站点级 store，并让函数在读 deploy store 取不到时回退到站点级 store。

实现上，`npm run deploy` 调用的 `scripts/deploy-local.mjs` 会先设 `GEOIP_SKIP_DEPLOY_STORE=1`，再执行 `netlify deploy --prod`；该开关让 `stage-blobs.mjs` 跳过 deploy store 的 staging 并清掉残留目录，避免 CLI 再去传一遍导致报错。库本身由 `npm run upload:blobs`（`scripts/upload-site-blobs.mjs`）通过 `netlify blobs:set` 写入站点级 store。

如果仓库已接入 Netlify Git，优先用[云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html)，push 即带库、维护成本更低。

## 核心特性

- **站点级 store 跨部署保留** — 库上传一次即可，后续部署沿用；换库后重跑 `upload:blobs`
- **skip 开关隔离 staging** — `GEOIP_SKIP_DEPLOY_STORE=1` 让 stage-blobs 跳过并清理残留，专供 CLI 路线
- **两层 store 回退** — 函数 `openStore()` 构造 `fallbackStore(deploy, site)`，先读 deploy、取不到读站点级
- **CLI 通过 npx 拉取** — 脚本用 `npx --yes netlify-cli@27`，版本固定，不写进仓库依赖
- **Windows 兼容** — `upload-site-blobs.mjs` 按 `process.platform === 'win32'` 选 `npx.cmd`

## 使用场景

- **本地直接发版**：不连 Git，从开发机执行 `npm run deploy`
- **临时验证**：本地改了库或函数，先部署到预览/生产看效果
- **CI 之外发版**：没有 Netlify Git 连接时也能更新线上的库与函数

## 快速上手

### 前置条件

| 项 | 要求 | 说明 |
| --- | --- | --- |
| Netlify 账号 | 已登录 CLI | `npx netlify login` |
| 关联站点 | 已 link 到本地 | `npx netlify link`，siteId 写入 `.netlify/state.json` |
| 依赖 | `npm install` 完成 | 只需 `@netlify/blobs`；CLI 由 npx 临时拉取 |
| 库文件 | `data/` 下五库齐备 | 缺文件在上传时告警跳过 |

### 登录与关联

```bash
npm install
npx netlify login
npx netlify link              # 关联已有站点，siteId 落在 .netlify/state.json
```

### 上传库到站点级 store

```bash
npm run upload:blobs          # 五库 → 站点级 store（换库后重跑一次）
```

脚本对每个库执行 `npx --yes netlify-cli@27 blobs:set <store> <key> --input <file>`：

```text
[upload-site-blobs] GeoLite2-City.mmdb  xxx.xMB
[upload-site-blobs] GeoLite2-ASN.mmdb   xx.xMB
[upload-site-blobs] qqwry.ipdb          4x.xMB
[upload-site-blobs] ip2region_v4.xdb    xx.xMB
[upload-site-blobs] ip2region_v6.xdb    xx.xMB
[upload-site-blobs] 完成：store=geoip
```

store 名取 `BLOB_STORE`（默认 `geoip`）；可用 `--force` 强制覆盖同名键（脚本默认全部覆盖）。

### 部署

```bash
npm run deploy                # = netlify deploy --prod，自动设 skip 开关
```

`deploy-local.mjs` 做的事：

```js
process.env.GEOIP_SKIP_DEPLOY_STORE = '1';
execSync('npx --yes netlify-cli@27 deploy --prod', { stdio: 'inherit', env: process.env });
```

部署时 Netlify 仍执行 `netlify.toml` 的 build command，但 `stage-blobs.mjs` 看到 skip 开关后清掉 `.netlify/blobs/deploy/geoip` 并退出 0，函数运行时从站点级 store 读库。

### 本地开发（不部署）

```bash
npm run dev                   # npx --yes netlify-cli@27 dev
```

`netlify dev` 不跑构建脚本；函数通过 `GEOIP_LOCAL_DIR=data` 直接读目录（开发时设置该环境变量），无需 Blobs。自带查询页与接口在本地地址（默认 `http://localhost:8888`）可用，见[自带查询页](/projects/geoip/guide/03-web-page.html)。

```bash
# 本地自检：直接读目录，模拟全量库
GEOIP_SOURCE_DIR=data GEOIP_CITY=data/GeoLite2-City.mmdb GEOIP_ASN=data/GeoLite2-ASN.mmdb npm run verify
```

## 配置

| 变量 / 参数 | 默认值 | 说明 |
| --- | --- | --- |
| `BLOB_STORE` | `geoip` | 站点级 store 名，与函数读库名必须一致 |
| `GEOIP_DATA_DIR` | `data/` | 上传脚本的数据目录 |
| `GEOIP_SKIP_DEPLOY_STORE` | 空 | `npm run deploy` 自动设 `1`；手动 staging 时不要设 |
| `GEOIP_LOCAL_DIR` | 空 | 本地 dev / 自检直读目录，绕过 Blobs |
| `--force` | 无 | `upload-site-blobs.mjs` 的可选参数，强制覆盖同名键 |

各路线读库顺序对比：

| 路线 | deploy store | 站点级 store | 本地目录 |
| --- | --- | --- | --- |
| 云端 Git 构建 | 有（首选） | 可配兜底 | 无 |
| 本地 CLI 部署 | 跳过（skip=1） | 有（实际来源） | 无 |
| 本地 dev / 自检 | 无 | 无 | `GEOIP_LOCAL_DIR`（实际来源） |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| blobs upload 报 `ExpiredToken` | 是否在跑 deploy-specific staging | 这是 CLI 路线的已知限制；用 skip 开关走站点级 store |
| 部署后查不到库 | `upload:blobs` 是否执行过、store 名是否一致 | 本地路线库来自站点级 store，未上传或名字错都会读空 |
| 换库后线上没变 | 是否重跑 `upload:blobs` | 站点级 store 跨部署保留，库不会随 deploy 自动更新 |
| Windows 上报 npx 找不到 | CLI 名是否为 `npx.cmd` | 脚本已按平台选择，勿改成固定 `npx` |

<div class="faq">
  <div class="faq-item">
    <h4>既然有站点级 store，还需要云端 Git 构建吗？</h4>
    <p>两条路线都可工作。云端构建维护更省（push 即带库、自动更新 workflow 直接触发）；本地 CLI 适合无 Git 连接或临时发版。函数始终先读 deploy store、再回退站点级，两者可共存。</p>
  </div>
  <div class="faq-item">
    <h4>skip 开关会清掉什么？</h4>
    <p><code>stage-blobs.mjs</code> 看到 <code>GEOIP_SKIP_DEPLOY_STORE=1</code> 会用 <code>fs.rmSync</code> 删掉 <code>.netlify/blobs/deploy/geoip</code>（含上次残留），再打印跳过信息并退出 0，避免 CLI 误传 deploy store。</p>
  </div>
  <div class="faq-item">
    <h4>本地 dev 要不要配 BLOB_STORE？</h4>
    <p>不需要。设了 <code>GEOIP_LOCAL_DIR</code> 后 <code>openStore()</code> 直接返回本地目录适配器，不走 Blobs，store 名不参与。</p>
  </div>
</div>

更多见[云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html)与[配置项](/projects/geoip/reference/02-configuration.html)。
