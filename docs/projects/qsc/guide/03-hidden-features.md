---
layout: DocLayout
sidebar: false
title: '设置与隐藏功能'
tagline: '截屏开关、配置查看页、备用下载源、应用外观与语言设置'
parent: '/projects/qsc/'
icon: /icons/qsc.png
stack: 'Kotlin + Jetpack Compose'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

青数身份验证器除了令牌、扫码、备份与升级这些主流程，还在「我的」设置页提供外观、语言、应用锁等常规设置，以及三个面向排障 / 部署核对的隐藏入口：截屏 / 录屏放行开关（`QSC_ALLOW_SCREENSHOT`，构建期注入）、「关于」长按 10 秒进入的配置查看页（`QSC_ENABLE_CONFIG_VIEWER`）、升级抽屉顶部图标长按 3 秒切换备用下载源（`QSC_ALT_DOWNLOAD_URLS`）。本篇面向使用者讲这些设置的入口、操作与安全边界；构建期注入方式见[配置注入与查看](/projects/qsc/reference/05-config-injection.html)。

## 核心特性

- **应用外观**：「我的 → 外观设置」可选六种主题色（青书青 / 靛蓝 / 天青 / 紫罗兰 / 玫红 / 墨绿）与深浅模式（跟随系统 / 浅色 / 深色）；MaterialKolor 从种子色生成整套 Material 3 明暗配色，主题偏好由 `ThemePrefs` 持久化，配置查看页可见 `ThemePrefs.mode` / `ThemePrefs.seed`。
- **语言切换**：「我的 → 语言」可选简体中文 / English / 跟随系统，经 `AppCompatDelegate.setApplicationLocales` 实现（API 26–32 自动持久化）；升级、错误文案等经 `withAppLocale()` 取当前 locale，避免切语言后仍显示旧文案。
- **截屏 / 录屏开关**：默认令牌页 `FLAG_SECURE`（截图黑屏、最近任务缩略图空白）；构建时注入 `QSC_ALLOW_SCREENSHOT=true` 则全应用解除防护，供演示 / 无障碍使用，配置查看页 `ALLOW_SCREENSHOT` 可见当前值。
- **配置查看页（隐藏）**：「我的 → 关于」长按 10 秒进入，只读展示构建期 BuildConfig 与运行时 Prefs 的键名 / 中文名 / 当前值，敏感字段掩码；默认关闭，需构建时注入 `QSC_ENABLE_CONFIG_VIEWER=true`。
- **备用下载源（隐藏）**：升级抽屉顶部「安全更新可用」图标长按 3 秒在「默认 → 备用0 → … → 默认」间循环切换并立即下载；仅 `QSC_ALT_DOWNLOAD_URLS` 非空时挂载手势，切换只改 downloadUrl，摘要 / 包名 / 签名校验链不变。
- **帮助与许可**：底部「帮助」页是高频问题速查；「我的 → 关于 → 查看第三方开源许可」列出全部第三方依赖及协议，本项目以 Apache-2.0 发布，见[开源协议与声明](/projects/qsc/license/PROJECT_NOTICE.html)。

## 使用场景

| 场景 | 入口 | 前置条件 |
| --- | --- | --- |
| 演示 / 录屏教程需要截屏 | 构建时 `-PQSC_ALLOW_SCREENSHOT=true` 的包 | 非生产包；令牌码会明文出现在截屏里 |
| 核对发版 APK 里实际配置了什么 | 「关于」长按 10 秒 → 配置查看页 | 该包构建时开启了 `QSC_ENABLE_CONFIG_VIEWER` |
| 主 CDN 下载失败，换备用源 | 升级抽屉顶部图标长按 3 秒 | key.yml 配置了 `QSC_ALT_DOWNLOAD_URLS`，且当前未在下载 |
| 切换深浅模式 / 主题色 | 「我的 → 外观设置」 | 无 |
| 切换应用语言 | 「我的 → 语言」 | 无 |

## 快速上手

### 配置查看页

1. 打开「我的 → 关于」。
2. 长按「关于」卡片 **10 秒**（普通点击无反应，入口完全隐藏）。
3. 进入后按六个分组浏览：应用信息 / 网络 / 升级 / 安全 / 运行时 / 备份。
4. 每条显示中文名、参数键名（如 `BASE_URL`、`ThemePrefs.seed`）与当前值；口令 / 令牌 / 盐 / 哈希字段名的值显示为掩码，`开启` / `关闭` 等布尔状态不掩码。
5. 备份仓库只显示「总数 / 启用数」，不展开仓库地址与令牌。

验证：本地构建 `./gradlew assembleDebug -PQSC_ENABLE_CONFIG_VIEWER=true` 安装后能进入；默认包长按无反应。

### 切换备用下载源

1. 在「我的 → 检查更新」发现新版本，弹出升级抽屉。
2. 长按抽屉顶部「安全更新可用」图标 3 秒。
3. 观察 toast：显示切到的地址（长时长）；立即用新地址开始下载。
4. 再次长按切到下一个备用源；循环回到「默认源」时用 `version.json` 原地址。

验证：下载中长按无效（toast 无切换、不触发第二次下载）——这是防单飞护栏冲突的设计。切换只改 downloadUrl，下载完成后摘要 / 包名 / 签名校验照常执行。

### 外观与语言

- 「我的 → 外观设置」选主题色与深浅模式，返回令牌页立即生效；配置查看页 `ThemePrefs.mode` / `ThemePrefs.seed` 同步变化。
- 「我的 → 语言」选 English，升级提示 / 错误信息文案随之切换；若某条仍为中文，属漏翻，向维护者反馈（发版 lint 守门会拦 MissingTranslation）。

## 配置

| 设置项 | 位置 | 默认值 | 说明 |
| --- | --- | --- | --- |
| 主题色 / 深浅 | 我的 → 外观设置 | 跟随系统 | `ThemePrefs` 持久化；MaterialKolor 动态生成配色 |
| 语言 | 我的 → 语言 | 跟随系统 | `AppCompatDelegate.setApplicationLocales` |
| 应用锁 | 我的 → 应用锁 | 关闭 | 双通道解锁；见[日常使用](/projects/qsc/guide/01-daily-use.html) |
| `QSC_ALLOW_SCREENSHOT` | 构建期 gradle.properties / `-P` | `false` | true 解除 FLAG_SECURE；生产勿开 |
| `QSC_ENABLE_CONFIG_VIEWER` | 构建期 / key.yml（白名单） | `false` | true 开启关于页长按 10 秒入口 |
| `QSC_ALT_DOWNLOAD_URLS` | 构建期 / key.yml（白名单） | 空 | 非空才挂载长按 3 秒切源手势 |

## 注意事项

::: danger 截屏开关是双刃剑
开启 `QSC_ALLOW_SCREENSHOT=true` 后令牌码可被系统截屏 / 录屏捕获，且会进入最近任务缩略图。仅限演示 / 联调 / 无障碍场景，生产包除非确有必要不要打开；该开关不影响升级包校验链，所有变体都可配。
:::

::: warning 隐藏入口不设界面提示
配置查看页与备用下载源都是「无提示」的隐藏入口：构建未开启时完全不存在（无按钮、无手势），不是「点了没反应」的 bug。核对当前包是否开启，请用开启配置查看页的包查看 `QSC_ENABLE_CONFIG_VIEWER` / `ALT_DOWNLOAD_URLS` 的值。
:::

| 现象 | 先检查 | 处理 |
| --- | --- | --- |
| 长按「关于」10 秒没反应 | 该包是否 `QSC_ENABLE_CONFIG_VIEWER=true` | 用开启该属性的构建包重新验证 |
| 长按升级图标没切源 | 是否未在下载中、`QSC_ALT_DOWNLOAD_URLS` 是否为空 | 下载中长按无效；空列表则入口不存在 |
| 切语言后某文案仍是旧语言 | 是否漏翻 / 是否用了非 Activity context | 补 `values-en/strings.xml`；文案读取用 `withAppLocale()` |
| 令牌页截图不是黑屏 | `QSC_ALLOW_SCREENSHOT` 是否被置 true | 生产包保持 false；离开令牌页其它页面本就可截 |

更多排障见[故障排查](/projects/qsc/dev/02-troubleshooting.html)，参数出处见[配置注入与查看](/projects/qsc/reference/05-config-injection.html)。
