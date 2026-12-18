---
layout: DocLayout
sidebar: false
title: '换库、版本与回滚'
tagline: '覆盖库换源、版本注入、升级验证、回滚与发布门禁'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: 'Netlify Blobs / inject-version.mjs / git'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 的「升级」分三类：**换库**（更新 `data/` 下的 IP 数据库）、**改代码**（函数或解析器）、**改版本**（`package.json.version` 联动页脚）。它们走同一条部署链（push → 云端构建或直接 CLI 部署），但验证与回滚的着力点不同。本页把三类变更的操作、验证与回滚方法收在一起，并说明版本注入与发布门禁的关系。

值得注意的是版本有两个展示位：`package.json` 顶层 `version` 是真源，`scripts/inject-version.mjs` 在构建时把它注入 `public/index.html` 页脚的 `<span data-app-version>`；本地 `netlify dev` 不跑构建脚本，页脚保留 HTML 里的兜底值 `v1.0.11`。因此本地与线上页脚版本不同不一定是 bug，见[自带查询页](/projects/geoip/guide/03-web-page.html)。

## 核心特性

- **换库即覆盖同名文件** — 用新库覆盖 `data/` 下对应文件，重新部署，新实例读新库
- **幂等注入** — `inject-version.mjs` 用 `data-app-version` 定位，版本相同不写文件，不产生无谓 diff
- **原子替换** — 更新脚本用临时文件 + rename，不会有半截库
- **部署看 ignore 规则** — 只改文档不构建；换库、改 `public/` / `src/` 必构建
- **CDN 缓存需考虑** — 显式 IP 结果缓存 1 天，换库后同一 IP 可能仍命中旧缓存
- **回退 = 恢复旧库 + 重部署** — 库文件在 git 里，可 checkout 旧版本再部署

## 使用场景

- **上游发布新库**：覆盖 `data/` 同名文件或跑更新脚本，部署后验证节点数变化
- **修 bug 发版**：改 `src/` 或函数，bump `package.json.version`，部署验证
- **回滚坏库**：把 `data/` 恢复到上一个 commit，重新部署
- **只改文档**：改 `README.md` / `design/`，ignore 规则跳过构建，不影响线上

## 快速上手

### 换库

```bash
# 方式一：手工覆盖同名文件
cp /path/to/new/GeoLite2-City.mmdb data/GeoLite2-City.mmdb
# 覆盖其它库同理，保持文件名不变

# 方式二：跑更新脚本（匿名拉取上游最新）
node scripts/update-databases.mjs
```

然后部署：

```bash
# 云端路线：push 触发构建
git add data/ && git commit -m "chore(db): 更新 IP 库"
# 本地路线：先上传站点级 store，再部署
npm run upload:blobs && npm run deploy
```

换库后**不需要改代码**：函数名、键名保持不变，函数按文件名读 Blobs。`Country-without-asn.mmdb` 仅留档，不参与。

验证换库是否生效：

```bash
# 1) healthz 看节点/段数是否变化
curl -fsS "https://<站点>/api/geoip/healthz"

# 2) 自检生产库
GEOIP_SOURCE_DIR=data GEOIP_CITY=data/GeoLite2-City.mmdb GEOIP_ASN=data/GeoLite2-ASN.mmdb npm run verify

# 3) 查一个受影响的 IP，注意 CDN 缓存
curl -fsS "https://<站点>/api/geoip/223.5.5.5?cachebust=$(date +%s)"
```

::: tip CDN 缓存会影响换库验证
显式 IP 查询带 `netlify-cdn-cache-control: public, max-age=86400`，换库后同一 IP 可能仍命中 CDN 上的旧结果。验证时可换一个不常用的 IP、加不同查询串，或等缓存过期；查访问者自己永远 `no-store`，不受影响。
:::

### 改版本与注入

版本真源是 `package.json` 顶层 `version`。bump 后构建会自动注入页脚：

```bash
# package.json: "version": "1.0.16"
npm run version:inject         # 本地手动注入（可选，云端构建会自动做）
grep -o 'data-app-version[^<]*<[^<]*' public/index.html   # 验证注入结果
```

`inject-version.mjs` 的行为：

- 用正则定位 `<span ... data-app-version ...>...</span>`，只改其文本，不动页面其他版本号
- 幂等：版本相同不写文件、不改 mtime
- 缺 `data-app-version` 标记或缺 `version` 字段会报错退出码 1

### 改代码发版

```bash
# 1) 本地自检
GEOIP_SOURCE_DIR=data GEOIP_CITY=data/GeoLite2-City.mmdb GEOIP_ASN=data/GeoLite2-ASN.mmdb npm run verify

# 2) 冷启动基准（确认加载耗时与内存增量没有劣化）
GEOIP_LOCAL_DIR=data npm run bench

# 3) bump 版本
#    编辑 package.json 的 version

# 4) 部署（云端 push 或本地 CLI）
git add . && git commit -m "feat: ..." && git push   # 云端路线
```

发布门禁以自检与基准为准：44 项自检应全通过；基准关注首次请求耗时、RSS/堆增量与 500 次热查询平均耗时，详见[测试与基准](/projects/geoip/dev/03-testing-and-bench.html)。

### 回滚

```bash
# 1) 找到上一个正常版本的 commit（库在 data/，代码在 src/、netlify/functions/）
git log --oneline -10

# 2) 恢复库文件（示例：恢复某个库到上一版）
git checkout <good-commit> -- data/qqwry.ipdb

# 3) 或整体回退代码 + 库（谨慎，会覆盖本地改动）
git revert <bad-commit>

# 4) 重新部署
git push                       # 云端路线
# 或 npm run upload:blobs && npm run deploy   # 本地路线
```

回滚验证：

```bash
curl -fsS "https://<站点>/api/geoip/healthz"          # 库正常加载
curl -fsS "https://<站点>/api/geoip/223.5.5.5"        # 结果恢复
grep -o 'v[0-9.]*</span>' public/index.html           # 页脚版本回退（构建注入）
```

## 配置

| 项 | 真源 | 联动位置 | 说明 |
| --- | --- | --- | --- |
| 版本号 | `package.json` 顶层 `version` | 页脚 `data-app-version`、CHANGELOG、`projects.js` | 构建时注入页脚；本地 dev 保留兜底 `v1.0.11` |
| 库文件 | `data/` 五库 | Blobs（deploy store / 站点级 store） | 覆盖同名文件换库，函数名不变 |
| 部署命令 | `netlify.toml [build] command` | 云端构建 | 两步脚本，顺序固定 |
| 站点登记版本 | `theme/data/projects.js` 的 `version` | 文档站 | 与 `package.json` 对齐，写 `v` 前缀 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 页脚版本没更新 | 是否跑过构建、`inject-version.mjs` 是否执行 | `netlify dev` 不跑构建脚本，页脚保留 `v1.0.11`；云端构建会注入 |
| 换库后结果没变 | CDN 缓存、是否 push 到 GitHub、是否重跑 upload:blobs | 三条路线各有更新条件，逐一排查 |
| 回滚后函数仍报旧行为 | 函数实例是否还是旧进程 | Netlify 新部署会起新实例；确认部署成功再验证 |
| 只改 README 但想发版 | ignore 规则会跳过构建 | 确保有 `data/`、`public/` 或 `src/` 变更才触发构建 |

<div class="faq">
  <div class="faq-item">
    <h4>换库需要 bump 版本吗？</h4>
    <p>不强制。库与代码独立：只换库可以直接覆盖并部署，页脚版本不变；但为便于追踪，CHANGELOG 通常仍会记录一次版本变更（本项目实际做法是每次变更 bump 版本）。</p>
  </div>
  <div class="faq-item">
    <h4>回滚要不要动 Blobs？</h4>
    <p>云端路线回滚库后 push，构建会用旧库重新写 deploy store；本地路线需重跑 <code>upload:blobs</code> 覆盖站点级 store，否则函数仍读新库。</p>
  </div>
  <div class="faq-item">
    <h4>为什么版本注入不直接写死在 HTML 里？</h4>
    <p>此前硬编码在 HTML 里容易与 <code>package.json</code> 脱节，改为构建期注入确保发布页版本与包版本一致；本地开发无构建时用 HTML 里的兜底值显示。</p>
  </div>
</div>

更多见[每周自动更新数据库](/projects/geoip/deploy/03-database-update.html)与[故障排查](/projects/geoip/dev/04-troubleshooting.html)。
