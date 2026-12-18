---
layout: DocLayout
sidebar: false
title: '配置项'
tagline: '环境变量全表、netlify.toml 各段、函数路径配置与工具脚本参数'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Netlify Blobs / netlify.toml / Node.js 脚本'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 的配置分散在三个地方：一是运行时环境变量（控制 Blob store、库路径、缓存行为），二是 `netlify.toml`（控制构建命令、函数目录、发布目录与 esbuild 打包），三是各脚本读取的环境变量与命令行参数（数据库更新、自检、基准）。项目没有 `.env.example`，也没有集中式配置模块，所有变量都通过 `process.env` 在用到处直接读取，缺省值写在代码里。本页把这些散落的配置收拢成表，出处逐项标到文件。

配置项与部署路线强相关：云端 Git 构建路线用 deploy-specific store，本地 CLI 部署路线用站点级 store，本地自检/开发用目录源。`src/store.mjs` 的 `openStore()` 按这三层依次选择，理解它的选择顺序是排障的关键，详见[架构与请求链路](/projects/geoip/dev/01-architecture.html)与[部署运维](/projects/geoip/deploy/01-netlify-git-build.html)。

## 核心特性

- **三层存储选择** — `GEOIP_LOCAL_DIR` 优先走本地目录；否则 deploy store 优先、站点级 store 兜底（`fallbackStore`）
- **store 名可改** — `BLOB_STORE` 默认 `geoip`，改它可隔离不同环境的库
- **库子目录前缀** — `DB_PREFIX` 默认空，库放在 store 子目录时填前缀
- **构建期数据目录可改** — `GEOIP_DATA_DIR` 默认 `data/`，`scripts/stage-blobs.mjs` 与 `scripts/upload-site-blobs.mjs` 都读它
- **本地部署开关** — `GEOIP_SKIP_DEPLOY_STORE=1` 让 staging 脚本跳过 deploy store 写入并清理残留目录，专供 CLI 部署路线
- **esbuild 打包** — `netlify.toml` 的 `node_bundler = "esbuild"`，入口 import 的 `src/` 被内联，库不入函数包

## 配置

### 运行时环境变量

| 变量 | 默认值 | 出处 | 说明 |
| --- | --- | --- | --- |
| `BLOB_STORE` | `geoip` | `netlify/functions/geoip.mjs`（`getStore`）、`src/store.mjs`、`scripts/*.mjs` | Blob store 名；改它可隔离环境。函数与构建脚本必须一致，否则读不到库 |
| `DB_PREFIX` | 空 | `netlify/functions/geoip.mjs`（`ensure`） | 库在 store 子目录时填前缀，实际键名为 `<prefix>/<文件名>` |
| `GEOIP_LOCAL_DIR` | 空 | `src/store.mjs`（`openStore`） | 设为目录路径时直接读本地文件、不访问 Blobs，用于自检与离线开发 |
| `GEOIP_SKIP_DEPLOY_STORE` | 空 | `scripts/stage-blobs.mjs`、`scripts/deploy-local.mjs` | 设为 `1` 时跳过 deploy store staging 并清残留目录；`npm run deploy` 自动设置 |
| `NETLIFY_BASE_DIR` | `process.cwd()` | `scripts/stage-blobs.mjs`、`scripts/inject-version.mjs` | 构建期根目录，用于定位 `data/` 与 `public/index.html` |

### 测试与基准环境变量

| 变量 | 默认值 | 出处 | 说明 |
| --- | --- | --- | --- |
| `GEOIP_TESTDATA` | `<test>/data` | `test/verify.js` | MaxMind test-data 目录 |
| `GEOIP_SOURCE_DIR` | 同 `GEOIP_TESTDATA` | `test/verify.js` | 真实库目录（生产库自检时指 `data`） |
| `QQWRY_IPDB` | `<sourceDir>/qqwry.ipdb` | `test/verify.js` | 指定纯真库文件 |
| `GEOIP_CITY` | `<testdata>/GeoIP2-City-Test.mmdb` | `test/verify.js` | 指定 City 库文件 |
| `GEOIP_ASN` | `<testdata>/GeoLite2-ASN-Test.mmdb` | `test/verify.js` | 指定 ASN 库文件 |
| `GEOIP_IP2R_V4` / `GEOIP_IP2R_V6` | `<sourceDir>/ip2region_v{4,6}.xdb` | `test/verify.js` | 指定 ip2region v4/v6 文件 |
| `GEOIP_LOCAL_DIR` | 必填 | `bench/load.js` | 基准脚本必须显式设置库目录，否则退出码 2 |

### 更新与 CI 环境变量

| 变量 | 默认值 | 出处 | 说明 |
| --- | --- | --- | --- |
| `GITHUB_OUTPUT` | 空 | `scripts/update-databases.mjs` | Actions 输出文件；写入 `changed=true\|false` 与 `failed=<n>` |
| `ACCESS_TOKEN` | 无 | `.github/workflows/deploy.yml` | PAT，仅用于 workflow 内 git push（contents: write）；不用于拉取外部数据 |

### netlify.toml 配置

| 段 / 键 | 值 | 说明 |
| --- | --- | --- |
| `[build] functions` | `netlify/functions` | 函数目录（默认值，显式写出） |
| `[build] publish` | `public` | 静态站根目录，发布 `index.html` 与 `LICENSE.md` |
| `[build] command` | `node scripts/inject-version.mjs && node scripts/stage-blobs.mjs` | 先注入版本、再把库复制到 deploy store；顺序固定 |
| `[build] ignore` | `test -n "$CACHED_COMMIT_REF" && git diff --quiet ... -- . ':(exclude)design' ':(exclude)README.md' \|\| exit 1` | 只改 `design/` / `README.md` 时跳过构建；`data/` 与 `public/` 变更必须构建；首次无基线照常构建 |
| `[functions] node_bundler` | `esbuild` | 打包入口与 import 图（`src/` 内联），无需 `included_files` |
| 函数内存 | 平台默认 1GB | 不显式配置 memory（Free 计划写会返回 422） |

**函数路径配置**（在 `netlify/functions/geoip.mjs` 导出的 `config`）：

```js
export const config = {
  path: ['/api/geoip', '/api/geoip/*'],
};
```

### npm scripts

| 脚本 | 命令 | 说明 |
| --- | --- | --- |
| `npm run dev` | `npx --yes netlify-cli@27 dev` | 本地起 Netlify CLI（静态页 + 函数） |
| `npm run verify` | `node test/verify.js` | 全量自检（需配库目录环境变量） |
| `npm run bench` | `node bench/load.js` | 冷启动基准（需 `GEOIP_LOCAL_DIR`） |
| `npm run version:inject` | `node scripts/inject-version.mjs` | 把版本注入 `public/index.html` 页脚 |
| `npm run deploy` | `node scripts/deploy-local.mjs` | 设 skip 开关后 `netlify deploy --prod` |
| `npm run upload:blobs` | `node scripts/upload-site-blobs.mjs` | 把五库上传到站点级 store |

`package.json` 声明 `"type": "module"`，所有脚本用 ESM；`"private": true`，不作为 npm 包发布。

## 使用场景

| 场景 | 需要设置的变量 | 验证方式 |
| --- | --- | --- |
| 云端默认部署 | 无（全用默认值） | 构建日志出现 stage-blobs 写入五库；`healthz` 返回 `ok:true` |
| 本地开发读目录 | `GEOIP_LOCAL_DIR=data` | `npm run dev` 后查 IP 有结果，函数日志无 Blobs 错误 |
| 本地 CLI 部署 | `BLOB_STORE`（可选） | `npm run upload:blobs` 后再 `npm run deploy`；读库优先 deploy store、回退站点级 store |
| 换库目录 | `GEOIP_DATA_DIR=<dir>` | `stage-blobs` 日志显示新目录、五库大小正常 |
| 库放子目录 | `DB_PREFIX=<prefix>` | 函数按 `<prefix>/<文件名>` 读取，`healthz` 显示节点数正常 |
| 每周更新 | `ACCESS_TOKEN`（Actions secret） | workflow 有变更时 push，`changed=true` |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 函数读不到库、healthz 503 | `BLOB_STORE` 在函数与构建脚本是否一致、`DB_PREFIX` 是否填对 | 两边 store 名不一致会各读各的；前缀错则键名对不上 |
| 只改文档却触发了构建 | `ignore` 规则是否命中 | 规则只排除 `design/` 与 `README.md`；`data/`、`public/`（含 LICENSE.md）变更必须构建 |
| Netlify 构建报 422 | 是否在 Free 计划显式配了 functions.memory | 本项目不配置 memory，用平台默认 1GB |
| 上传 Blobs 报 ExpiredToken | 是否走了 deploy store staging | CLI 不能写 deploy store；本地部署必须用 `GEOIP_SKIP_DEPLOY_STORE=1` 走站点级 store |

<div class="faq">
  <div class="faq-item">
    <h4>为什么 `@netlify/blobs` 用静态 import 而不是动态 import？</h4>
    <p><code>src/store.mjs</code> 顶部静态导入 <code>getDeployStore</code> / <code>getStore</code>，esbuild 才能把它们打进函数 bundle；动态 import 会被漏掉，运行时报模块找不到。</p>
  </div>
  <div class="faq-item">
    <h4>为什么要写 functions.excluded_files 吗？</h4>
    <p>不需要。当前 CLI/schema 要求它是对象（map）形式，写成数组会报错；本项目函数包只含 esbuild 打包的入口与 import 图，库走 Blobs，<code>design/</code> <code>test/</code> <code>bench/</code> <code>scripts/</code> 本就不进包、不上站。</p>
  </div>
  <div class="faq-item">
    <h4>环境变量改动需要重启吗？</h4>
    <p>线上函数环境变量改动需重新部署生效；本地 <code>netlify dev</code> 改环境变量后重启 CLI。库环境变量（<code>GEOIP_LOCAL_DIR</code> 等）在模块加载时读取，函数实例的模块级缓存只初始化一次。</p>
  </div>
</div>

更完整的构建流程见[云端 Git 构建](/projects/geoip/deploy/01-netlify-git-build.html)，更新脚本见[每周自动更新数据库](/projects/geoip/deploy/03-database-update.html)。
