---
layout: DocLayout
sidebar: false
title: '第三方依赖'
tagline: 'geoip 的第三方依赖清单（库 | 版本 | 协议 | 用途），版本取自 package-lock.json'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
---

本页汇总 geoip 的第三方依赖。项目只有一个 npm 构建单元，直接依赖仅 `@netlify/blobs` 一个，声明于 `package.json`，锁定版本取自 `package-lock.json`；协议列为 SPDX 标识。其余条目是 `@netlify/blobs` 的关键传递依赖，用于说明函数运行期实际会加载的组件；`netlify-cli`、`npx` 相关工具通过 `npx --yes` 临时拉取，不计入仓库依赖清单。

## 直接依赖

| 库 | 版本 | 协议 | 用途 |
|---|---|---|---|
| @netlify/blobs | 11.1.13（声明 `^11.1.13`） | MIT | Netlify Blob store 客户端：`getDeployStore` / `getStore` 读取 deploy-specific 与站点级 store，函数据此加载 IP 库 |

`package.json` 中 `engines.node >= 20`，但 `@netlify/blobs@11.1.13` 自身要求 Node `>=22.12.0`（见 lock 文件该条目的 `engines`）；实际部署以 Netlify 提供的 Node 运行时为准，`npm run verify` / `bench` 在本地执行时建议用 Node 22+，避免依赖包的能力缺失。

## 关键传递依赖

以下由 `@netlify/blobs@11.1.13` 引入，版本取自 `package-lock.json`。函数在 Netlify 构建时经 esbuild 打包，这些组件随 `@netlify/blobs` 一起进入函数 bundle；本地自检走 `GEOIP_LOCAL_DIR` 目录源时不会调用网络 store，相关运行时不一定被触发。

| 库 | 版本 | 协议 | 用途 |
|---|---|---|---|
| @netlify/dev-utils | 6.1.2 | MIT | Netlify 本地开发与凭证解析工具集，`@netlify/blobs` 的运行时依赖 |
| @netlify/otel | ^7.0.10（lock 内解析版本） | MIT | OpenTelemetry 观测与追踪支撑 |
| @netlify/runtime-utils | 3.1.0 | MIT | Netlify 运行时环境探测与通用工具 |

::: tip 为什么依赖这么少？
IP 库解析全部自研：`src/mmdb.js`（MaxMind DB）、`src/ipdb.js`（纯真 ipdb）、`src/ip2region.js`（xdb）、`src/ipaddr.js`（IP 字符串归一）、`src/memory-source.js`（内存随机访问）、`src/lookup.js`（多库合并）、`src/zh-en-map.js`（中英地名/运营商映射）均为项目源码，不引入第三方解析包。这样既控制了函数包体积，也避免了对上游解析库行为的依赖。
:::

## 许可风险说明

- `@netlify/blobs` 及其上述传递依赖均为 MIT，允许商用与再分发，只需保留版权与许可声明。
- 真正需要关注的是 `data/` 下的**数据库文件**，它们不属于 npm 依赖、也不受源码 MIT 覆盖：GeoLite2 为 GeoLite EULA（可版权元素受 CC BY-SA 4.0 管辖）、qqwry 为纯真 CC BY-SA 4.0 且仅限非商用、ip2region 免费 xdb 数据未单独声明开源协议。商用或大规模分发前须逐一核对上游条款，明细与官方出处见 `data/LICENSE.md`（仓库内）与[开源协议与声明](/projects/geoip/license/PROJECT_NOTICE.html)。
