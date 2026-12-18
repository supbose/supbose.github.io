---
layout: DocLayout
sidebar: false
title: '自带查询页'
tagline: '单文件查询页的界面构成、自动语言判定、中英切换与真实请求面板'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
stack: '原生 HTML + CSS + JavaScript（单文件，零外部依赖）'
---

[← 返回 geoip](/projects/geoip/)

## 介绍

项目随函数一起发布一个静态查询页 `public/index.html`，部署后访问站点根路径即可打开。它是一个**单文件、零外部依赖**的页面：所有样式内联在 `<style>`、所有逻辑内联在 `<script>`，不加载任何框架或 CDN 资源，窄屏自动折叠为单栏，遵循 `prefers-reduced-motion`。页面本身就是 `/api/geoip` 的最直观演示——首屏自动查访问者自己的 IP，并把这次真实请求的 URL 与响应 JSON 展示在右侧面板，而不是写死示例数据。

页面属于静态产物（`netlify.toml` 的 `publish = "public"`），与函数同源部署。构建时 `scripts/inject-version.mjs` 会把 `package.json` 的版本注入页脚 `<span data-app-version>`，所以页脚版本始终与本次构建一致；`netlify dev` 本地开发不跑构建脚本，页脚保留 HTML 里的兜底硬编码值 `v1.0.11`。页面的接口调用逻辑与服务端解耦，读懂本页能反过来理解接口各参数如何配合，详见[接口参考](/projects/geoip/reference/01-api.html)。

## 核心特性

- **单文件零依赖** — CSS、文案字典、渲染逻辑全在一个 `index.html`；不引外部 JS/CSS，首屏只有一个 HTML 请求
- **首屏自动查自己** — `loadSelf()` 请求 `/api/geoip`（不带 IP），用服务端拿到的连接 IP 显示「你的 IP」与归属地
- **按访问地自动定语言** — 首次结果回来后，若中文模式下 `data.countryCode !== 'CN'` 则自动切英文界面；用户手动点过中/EN 后不再自动介入，不写 localStorage
- **中/EN 手动切换** — 界面静态文案由 `T.zh` / `T.en` 两套字典驱动，切换时用同一 IP 重新请求接口（API 输出按 `lang` 参数返回，不受界面文案影响）
- **真实请求与响应面板** — 右侧面板用 `curl "<本次 URL>"` + 高亮后的 `{code:200,data:...}` 展示这次查询的真实结果，参数含 `db`、`type`，英文时追加 `lang=en`
- **耗时与阶段可见** — 查询按钮显示真实阶段（连接中/解析中）与 `performance.now()` 计的经过秒数，非假数据
- **过长 IPv6 折叠** — 顶部大字对超过 24 字符的 IPv6 折叠中段，完整地址保留在 `title` 与下方 curl 面板
- **加载状态栏** — `healthz` 拉取 `load.bytes` / `load.ms`，顶栏显示「五库已加载 · xxMB」；失败静默，不影响主功能
- **部署可观测** — 页脚含「Powered by Netlify」与 Netlify 部署状态徽章（外链图片，需联网显示）

## 使用场景

- **访客查看自己的 IP 归属地**：打开站点根路径，首屏即显示 IP、国家/省/市、运营商胶囊、大洲与国家码胶囊
- **查询其他 IP**：在输入框填 IPv4（如 `223.5.5.5`）或 IPv6（如 `2400:3200::1`）并提交，界面标题切为「查询结果」
- **切换地名语言**：点输入框右侧的中 / EN 按钮，界面文案与地名一起切换；境外访问会自动切到英文
- **查看接口真实调用**：看右侧 API 面板里的 curl 命令与响应 JSON，可直接复制到自己的程序里
- **确认服务状态**：看顶栏「五库已加载」胶囊与下方 `load` 统计；排障时用 `healthz` 接口，见[接口上手](/projects/geoip/guide/01-getting-started.html)

## 快速上手

### 前置条件

页面随服务部署，无需单独配置。本地想预览静态页可起 Netlify CLI：

```bash
# 项目根目录，启动本地开发（同时提供静态页与函数）
npm run dev
```

打开 CLI 输出的本地地址（默认 `http://localhost:8888`）。

### 查自己的 IP

1. 打开站点根路径，页面立即发起 `GET /api/geoip`（经 `withLang()`，中文模式不加 `lang`）
2. 「你的 IP」下方大字显示地址，`loc` 行显示「国家 · 省 · 市 · 区县」拼接的归属地
3. `kv` 六宫格显示国家、国家码、省份、城市、运营商（金色）、大洲；缺值显示 `—`
4. `chips` 胶囊显示运营商（金色）、国家码、大洲、数据源（如「数据源 qqwry」）
5. 若 `geoCenter` 有值，下方显示「坐标 …（GeoLite2 City）」；纯真默认模式没有坐标

验证：右侧 API 面板出现的 curl URL 应形如 `https://<站点>/api/geoip?db=qqwry&type=ip4`（`type` 由返回的 IP 是否含冒号判定），下方 JSON 与左屏内容一致。

### 查其他 IP 与切语言

```text
输入框填 223.5.5.5 → 点「查询」→ 标题变「查询结果」，展示杭州/浙江
点 EN → 界面切英文，并用同一 IP 重新请求 lang=en → 显示 Hangzhou/Zhejiang
```

切换语言时 `applyLang()` 先同步静态文案、`placeholder`、`aria` 标签、`document.title`，再对新语言重查；由于后端按 `lang` 参数返回英/中文地名，前端不做翻译。

### 自动语言判定的边界

- 只在首次结果回来后判定一次（`autoChecked`），避免反复覆盖用户选择
- 判定条件：中文模式且 `data.countryCode !== 'CN'` → 切英文；中国大陆访问保持中文
- 不写 localStorage：每次加载页面重新判定；手动点过按钮后本次页面会话不再自动切换

## 配置

页面本身没有后端配置项，全部行为由接口参数与部署环境决定：

| 项 | 默认值 | 说明 |
| --- | --- | --- |
| 接口前缀 | 同源 `/api/geoip` | 页面用 `location.origin` 拼接，随部署域名自动适配 |
| 地名语言 | `zh` | 界面语言与 `lang` 参数同步；中文模式不加 `lang`，英文模式追加 `lang=en` |
| 缓存策略 | 查自己 `no-store` | 页面 `fetch` 统一带 `cache:'no-store'`，避免浏览器缓存住自己的 IP |
| 页脚版本 | HTML 内 `v1.0.11` 兜底 | 构建时由 `inject-version.mjs` 覆写为 `package.json` 的版本 |
| 部署徽章 | 固定外链 | 指向 `api.netlify.com/api/v1/badges/<id>/deploy-status`，本地预览需联网 |

## 注意事项

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 打开页面一直在「识别中…」 | 接口是否可访问、函数是否报 503 | 看浏览器 DevTools 的 `/api/geoip` 请求；`fail()` 会把错误信息显示在位置行 |
| 顶栏一直「五库已加载」兜底文案 | `healthz` 是否被缓存或失败 | `loadStats()` 失败静默，`dbsLoadedFallback` 是兜底文案；真实统计以 `healthz` 接口为准 |
| 部署徽章不显示 | 是否联网、图片域名是否被拦截 | 徽章是 `api.netlify.com` 外链图片，离线或被拦截时不显示，不影响功能 |
| 页脚版本显示 v1.0.11 | 是否走了构建 | `netlify dev` 不跑注入脚本，HTML 保留兜底值；云端构建会注入真实版本 |

<div class="faq">
  <div class="faq-item">
    <h4>页面会把我的 IP 存起来吗？</h4>
    <p>不会。页面没有 localStorage 持久化（自动语言判定也不写），查询走 <code>no-store</code>，服务端对查访问者自己的响应也带 <code>private, no-store</code>，不经 CDN 缓存。</p>
  </div>
  <div class="faq-item">
    <h4>为什么境外访问自动变英文？</h4>
    <p>首次结果若 <code>countryCode !== 'CN'</code> 就切英文界面并重新查询，属于按访问地的自动判定；手动点过中/EN 后本次会话不再自动切换。</p>
  </div>
  <div class="faq-item">
    <h4>右侧 curl 里的参数是怎么来的？</h4>
    <p>由这次真实返回的 <code>data.db</code> 与 IP 地址族拼出（<code>db=</code> 与 <code>type=ip4/ip6</code>），英文模式再追加 <code>lang=en</code>；它就是本次请求的等价命令，可直接复用。</p>
  </div>
</div>

更多场景见[查询场景](/projects/geoip/guide/02-query-scenarios.html)与[架构与请求链路](/projects/geoip/dev/01-architecture.html)。
