---
layout: DocLayout
sidebar: false
title: 'qsc 文档中心'
tagline: '使用指南、参考手册、部署运维与开发维护的分类索引'
parent: '/projects/qsc/'
icon: /icons/qsc.png
---

[← 返回 qsc](/projects/qsc/)

## 介绍

青数身份验证器是本地优先的 Android 二次验证 App，单一 app 构建单元 + 三个自建 AAR 库（udb / qup / scan）。本页按四类组织全部 13 篇专题文档（另有协议页与依赖页）。

- 当前版本：`1.7.20`（`gradle.properties` 的 `QSC_VERSION_NAME`）
- 技术栈：Kotlin + Jetpack Compose，Room + SQLCipher 本地加密存储
- 三个 AAR：udb 1.1.18（云备份存储）、qup 1.1.26（在线升级）、scan 1.0.13（扫码）

## 文档分类

### 使用指南

| 文档 | 内容 |
| --- | --- |
| [01 日常使用](/projects/qsc/guide/01-daily-use.html) | 录入令牌、出码、应用锁、加密备份、纯本地模式 |
| [02 扫码登录确认](/projects/qsc/guide/02-scan-login.html) | PC 扫码登录确认、白名单校验、令牌录入扫码 |
| [03 设置与隐藏功能](/projects/qsc/guide/03-hidden-features.html) | 外观 / 语言、截屏开关、关于长按配置查看页、备用下载源 |

### 参考手册

| 文档 | 内容 |
| --- | --- |
| [01 构建配置](/projects/qsc/reference/01-build-config.html) | gradle.properties 主要开关、URL 校验、签名与升级安全开关 |
| [02 udb 云备份存储库](/projects/qsc/reference/02-udb.html) | 六种驱动、JSON 配置、写入队列与双向同步 |
| [03 qup 在线升级库](/projects/qsc/reference/03-qup.html) | 多地址故障转移、完整性校验、身份三重校验 |
| [04 scan 扫码库](/projects/qsc/reference/04-scan.html) | ScanView、单码自动 / 多码点选、图片批量识别 |
| [05 配置注入与查看](/projects/qsc/reference/05-config-injection.html) | 四条注入通道、36 项参数表、key.yml 白名单、应用内配置查看页 |

### 部署运维

| 文档 | 内容 |
| --- | --- |
| [01 构建与发布](/projects/qsc/deploy/01-build-and-release.html) | assemble 命令、AAR 维护、发布打包、ABI 策略 |
| [02 发版流水线与产物分发](/projects/qsc/deploy/02-release-pipeline.html) | CNB Tag 部署、version.json、GitHub update/ 同步、Actions 分发 |

### 开发维护

| 文档 | 内容 |
| --- | --- |
| [01 架构与模块](/projects/qsc/dev/01-architecture.html) | 功能分包、本地存储、网络闸门与三库协作 |
| [02 故障排查](/projects/qsc/dev/02-troubleshooting.html) | 备份、升级校验、许可清单、纯本地模式 |
| [03 测试、许可校验与质量护栏](/projects/qsc/dev/03-testing-and-quality.html) | Robolectric 单测、设备测试、许可三级校验、R8 与 i18n 守门 |

### 开源协议

许可协议、版权归属与使用边界；协议名与原文地址按真实 LICENSE 取证。

| 文档 | 内容 |
| --- | --- |
| [开源协议与声明](/projects/qsc/license/PROJECT_NOTICE.html) | 采用的许可协议、版权归属、使用与分发边界、协议原文链接 |

## 推荐阅读路径

- **使用者**：[01 日常使用](/projects/qsc/guide/01-daily-use.html) → [扫码登录确认](/projects/qsc/guide/02-scan-login.html) → [设置与隐藏功能](/projects/qsc/guide/03-hidden-features.html)。
- **集成 / 开发者**：[构建配置](/projects/qsc/reference/01-build-config.html) → [配置注入与查看](/projects/qsc/reference/05-config-injection.html) → [架构与模块](/projects/qsc/dev/01-architecture.html)，按需读三个 AAR 库参考。
- **发版 / 运维**：[构建与发布](/projects/qsc/deploy/01-build-and-release.html) → [发版流水线与产物分发](/projects/qsc/deploy/02-release-pipeline.html) → [测试与质量护栏](/projects/qsc/dev/03-testing-and-quality.html)。

## 文档约定

- **命令执行目录**：app 的 Gradle 构建在仓库根执行；`build_aars.py` 与三个 AAR 的源码各自在其独立仓库，命令与产物路径见[构建与发布](/projects/qsc/deploy/01-build-and-release.html)和各库参考篇。
- **源码路径写法**：`app/` 为本仓库主模块；`udb` / `qup` / `scan` 写作「独立仓库 + 本地 AAR 引入」，集成入口以 `app/libs/` 下的实际产物为准（架构篇已确认 `udb-release.aar` 与 `qup-release.aar`）；远端仓库路径不在本仓库内，不臆造。
- **构建开关**：`gradle.properties` 的 `QSC_VERSION_NAME` 与各 URL / 签名 / 升级开关见[构建配置](/projects/qsc/reference/01-build-config.html)；纯本地模式由 `NetworkGate` 按 `NetFeature` 拦截，相关字段以源码为准。
- **链接规则**：跨页一律写真实 `.html` 路径（`cleanUrls: false`）；同目录可用相对 `.md`，一篇内不混用两种风格。
- **版本真源**：`gradle.properties` 的 `QSC_VERSION_NAME`（当前 `1.7.20`）是构建真源，与 `package.json` 的 `version`（`1.7.42`，发版 Tag 系列）冲突时以它为准；三个 AAR 有各自版本（udb 1.1.18 / qup 1.1.26 / scan 1.0.13），不互相覆盖。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>文档与源码冲突时以谁为准？</h4>
    <p>以源码和 <code>gradle.properties</code> 为准。本文的版本、URL 校验规则、签名开关与令牌刷新链都从源码取证；若 App 行为与文档不符，先按源码核对并真机回归，再反馈差异。</p>
  </div>
  <div class="faq-item">
    <h4>为什么版本号与 package.json 不一致？</h4>
    <p>实际 APK 由 <code>gradle.properties</code> 的 <code>QSC_VERSION_NAME</code> 构建，它是构建真源；<code>versionCode</code> 由它派生（major×10000 + minor×100 + patch）。<code>package.json</code> 的 version 不参与 APK 命名，两者不一致时按 Gradle 值写文档。</p>
  </div>
  <div class="faq-item">
    <h4>三个 AAR 为什么放在参考手册而不是独立项目？</h4>
    <p>udb / qup / scan 虽各自独立成仓，但都只以本地 AAR 随 qsc 打包、不单独面向终端用户发版；按库写成参考篇便于集成时查参数，同时在主项目的架构篇说明协作与网络闸门边界。</p>
  </div>
  <div class="faq-item">
    <h4>为什么站内链接要写 .html？</h4>
    <p>站点 <code>cleanUrls: false</code>，Markdown 发布为同名 HTML；写 <code>.md</code> 会 404。构建器开了 <code>ignoreDeadLinks</code>，死链不会让构建失败，索引表里的链接需人工核对。</p>
  </div>
</div>
