---
layout: DocLayout
sidebar: false
title: '配置注入与查看'
tagline: '四条配置通道、36 项参数表、Key.yml 白名单与应用内配置查看页'
parent: '/projects/qsc/'
icon: /icons/qsc.png
stack: 'Kotlin + Gradle + scripts/package_release.py'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 的配置分散在 `gradle.properties`（构建期）、`scripts/package_release.py`（发版期）、密钥仓库 `key.yml`（CI 注入）与用户运行时设置（SharedPreferences）四处。同一个属性名在不同通道写法不同，写错通道即「配了不生效」。本篇按源码 `docs/参数配置参考.md` 与 `app/build.gradle.kts` 完整归纳四条注入通道、全部 36 项构建 / 发版参数、库侧 API 参数，以及应用内「关于 → 长按 10 秒」配置查看页展示的字段与掩码规则。基础构建开关见[构建配置](/projects/qsc/reference/01-build-config.html)，排障见[故障排查](/projects/qsc/dev/02-troubleshooting.html)。

## 核心特性

- **四条独立通道**：① Gradle 属性（`strProp` 读 `findProperty`，`-P` / `ORG_GRADLE_PROJECT_*` / properties 文件）；② 脚本转发（`package_release.py` 读**裸**环境变量转 `-P`，仅白名单 11 项）；③ shell 直读（`.cnb.yml` 读 `RELEASE_KEYSTORE_B64` / `GITHUB_TOKEN` 等密钥）；④ 脚本直写 JSON（`QSC_IS_FORCE_UPDATE` / `QSC_AUTO_UPDATE` 写进 `version.json`）。
- **Gradle 属性优先级**：`-P` > `ORG_GRADLE_PROJECT_*` > `~/.gradle/gradle.properties` > 项目 `gradle.properties`；裸 `QSC_*` 环境变量 Gradle **读不到**。
- **URL 构建期护栏**：`requireUrlShape` 校验 `^https?://\S+$`，坏地址（如 `https//` 缺冒号）直接构建失败——这是 1.7.22–1.7.24 启动闪退事故的根因修补。
- **配置查看页**：`QSC_ENABLE_CONFIG_VIEWER=true` 时，「我的 → 关于」长按 10 秒进入 `ConfigViewerScreen`，只读展示 BuildConfig 与运行时 Prefs 的键名 / 中文名 / 当前值，敏感字段掩码、布尔开关不误伤。
- **库侧参数隔离**：qup `UpdateConfig` 17 项、scan `ScanOptions` 5 项只经 Kotlin 构造传入、改则重出 AAR，不进 BuildConfig，配置查看页也看不到。
- **新增参数的六步清单**：读属性 → `buildConfigField` → properties 模板 → 选注入通道 → 更新参数表 → 若为库参数则改宿主构造并重出 AAR。

## 使用场景

| 场景 | 入口 / 方式 | 结果 |
| --- | --- | --- |
| 本地联调临时改地址 | `./gradlew assembleDebug -PQSC_BASE_URL=https://test.example.com/api/v1/` | 命令行 `-P` 优先级最高，覆盖 properties |
| 私有化部署从 CI 覆盖非白名单项 | `key.yml` 写 `ORG_GRADLE_PROJECT_QSC_DOWNLOAD_THREADS: 5` | Gradle 原生前缀映射为属性 |
| 发版注入后端地址（白名单项） | `key.yml` 写裸名 `QSC_BASE_URL: https://v.qingshu.ltd/` | `package_release.py` 转为 `-P` 并打印日志 |
| 配置某版本强制升级 | `key.yml` 写 `QSC_IS_FORCE_UPDATE: true` 或发版加 `--force` | 直接写进 `version.json.isForceUpdate` |
| 核对 APK 里实际生效的参数 | 「关于」长按 10 秒打开配置查看页 | 只读展示最终生效值与键名，便于对照参数表 |
| 新增一个构建参数 | 按「新增参数的操作清单」六步 | 全链路同步，不漏文档与 AAR |

## 快速上手

### 配置查看页操作

```text
我的 → 关于 → 长按「关于」卡片 10 秒
   │  仅 QSC_ENABLE_CONFIG_VIEWER=true 的构建才有此入口
   ▼
配置查看页（ConfigViewerScreen）
   ├─ 应用信息：VERSION_NAME / VERSION_CODE / APPLICATION_ID / BUILD_TYPE / DEBUG / QSC_ENABLE_CONFIG_VIEWER
   ├─ 网络：BASE_URL / REQUIRE_HTTPS / GITHUB_API_URL / GITEE_API_URL
   ├─ 升级：UPDATE_SERVER_URLS / OFFICIAL_SITE_URL / CDN_BASE_URL(+FALLBACK) / 检查间隔 / 强制 / 后台检查 / WiFi / 线程数 / 续传 / ALT_DOWNLOAD_URLS
   ├─ 安全：UPDATE_REQUIRE_CHECKSUM / UPDATE_VERIFY_APK_IDENTITY / UPDATE_VERIFY_APK_SIGNATURE / ALLOW_SCREENSHOT
   ├─ 运行时：ThemePrefs.mode/seed、app.locale、LocalOnlyPrefs、AppLockPrefs、AppLock.systemAuthAvailable
   └─ 备份：BackupPrefs.all().size / BackupPrefs.enabled（只显示数量，不展开仓库内容）
```

验证方式：本地构建 `./gradlew assembleDebug -PQSC_ENABLE_CONFIG_VIEWER=true`，安装后长按「关于」卡片 10 秒，应进入配置查看页；未注入该属性时长按无反应（入口完全不存在，与普通点击一致）。

### 命令行覆盖示例

```bash
cd "D:/WorkspaceProject/cnb/qingshu.work/Android/qsc"
./gradlew assembleDebug -PQSC_DOWNLOAD_THREADS=5 -PQSC_BASE_URL=https://test.example.com/api/v1/
```

验证：`assembleDebug` 成功，安装后配置查看页的 `BASE_URL` / `DOWNLOAD_THREADS` 显示新值（配置查看页展示的是编译期固化值，必须重新构建才会变）。

## 配置：完整参数表

标记：**[P]** = `package_release.py` 转发白名单（裸环境变量即可）；**[J]** = 脚本直写 `version.json`；其余从 `key.yml` 覆盖须用 `ORG_GRADLE_PROJECT_` 前缀或写本地 `gradle.properties`。

### 网络与服务地址（1–12）

| 参数 | 类型 | 默认值 | 通道 | 作用 |
| --- | --- | --- | --- | --- |
| `QSC_BASE_URL` | String | `http://192.168.1.8:61101/api/v1/` | [P] / ① | 后端 API 基地址 |
| `QSC_REQUIRE_HTTPS` | Boolean | `false` | [P] / ① | true=release 强制 https + 禁明文，切换 Manifest 占位符 |
| `QSC_UPDATE_SERVER_URLS` | String[] | qsc.us.ci / GitHub Pages / CDN 三地址 | [P] / ① | 版本检查有序地址，逗号分隔故障转移 |
| `QSC_UPDATE_SERVER_URL` | String | 空 | 仅 ① | 旧版单地址，仅 URLS 未设时生效 |
| `QSC_UPDATE_SERVER_URL_FALLBACK` | String | GitHub Pages 地址 | [P] / ① | 上述地址全空时的最终兜底 |
| `QSC_OFFICIAL_SITE_URL` | String | `https://supbose.github.io/qsc/` | [P] / ① | 官方下载页入口 |
| `QSC_OFFICIAL_SITE_URL_FALLBACK` | String | 同上 | [P] / ① | 上面未设时的兜底入口 |
| `QSC_CDN_BASE_URL` | String | `https://qsc.cdn.qcsm.ltd/down/` | [P] / ① | APK 下载基地址，支持逗号分隔多地址 |
| `QSC_CDN_BASE_URL_FALLBACK` | String | 空（不启用） | [P] / ① | 主 CDN 全失败后的最后一跳 |
| `QSC_ALT_DOWNLOAD_URLS` | String[] | 空（隐藏入口关闭） | [P] / ① | 升级抽屉顶部图标长按 3 秒切换备用下载源 |
| `QSC_GITHUB_API_URL` | String | `https://api.github.com` | 仅 ① | 云备份 GitHub 令牌预检基地址 |
| `QSC_GITEE_API_URL` | String | `https://gitee.com/api/v5` | 仅 ① | 云备份 Gitee 令牌预检基地址 |

`QSC_ALT_DOWNLOAD_URLS` 两种形态可混写：含 `://` 且**不以 `/` 结尾** = 完整文件 URL 原样用（支持网盘无后缀直链）；裸域名或以 `/` 结尾 = CDN 基地址，运行期拼 `version.json` 的文件名并补 https。发版时 `package_release.py` 会把 `.apk` 结尾项转成以 `/` 结尾的基地址（去文件名 / query / fragment），因此 `key.yml` 可固定填占位名（如 `app-qsc.apk`），切勿写死版本号——ALT 会编译进 APK，写死会导致升级切源后下载到同版本。

### 版本与升级行为（13–20）

| 参数 | 类型 | 默认值 | 通道 | 作用 |
| --- | --- | --- | --- | --- |
| `QSC_VERSION_NAME` | String | 构建脚本 `1.0.4`；发版由 Tag 写回 | ①（脚本写回） | 版本名，构建真源 |
| `QSC_VERSION_CODE` | Int | 版本名派生 `major*10000+minor*100+patch` | ① | 仅跳号时手填 |
| `QSC_UPDATE_CHECK_INTERVAL_HOURS` | Int | `24` | 仅 ① | 后台版本检查周期（小时） |
| `QSC_UPDATE_ENABLE_FORCE` | Boolean | `true` | [P] / ① | 宿主开关：是否响应强制升级标记（只能关不能开） |
| `QSC_UPDATE_ENABLE_BACKGROUND_CHECK` | Boolean | `true` | 仅 ① | 是否调度后台周期检查 |
| `QSC_UPDATE_WIFI_ONLY_DOWNLOAD` | Boolean | `true` | 仅 ① | 是否仅 WiFi 自动下载 |
| `QSC_DOWNLOAD_THREADS` | Int | `3`（clamp `[1,8]`） | **仅 ①，必须前缀** | APK 分段下载线程数；>1 先探测 Range，206 才分段 |
| `QSC_DOWNLOAD_ENABLE_RESUME` | Boolean | `true` | **仅 ①，必须前缀** | 断点续传；仅线程数=1 时生效，需 ETag + sha256 |

「提示更新 / 强制更新」是两层控制：服务端 `version.json.isForceUpdate` / `autoUpdate` 由发版 `--force` / `--auto-update` > key.yml `QSC_IS_FORCE_UPDATE` / `QSC_AUTO_UPDATE` > `release_config.json` 决定；宿主 `QSC_UPDATE_ENABLE_FORCE` 默认 true，只能关掉强制、不能打开。裁决逻辑 `resolveUpdateAction`：强制 + 宿主开 → `FORCE_DOWNLOAD`（自动下载、无忽略入口）；宿主关 → `NOTIFY`；非强制由 `autoUpdate` 决定 `DIALOG` / `NOTIFY`。手动点「检查更新」一律弹窗，不受 `autoUpdate` 影响。

### 安全校验、签名与隐藏开关（21–29）

| 参数 | 类型 | 默认值 | 通道 | 作用 |
| --- | --- | --- | --- | --- |
| `QSC_DEBUG_UPDATE_REQUIRE_CHECKSUM` | Boolean | `true` | 仅 ① | debug 校验 APK 摘要；release / minifiedDebug 硬锁 true |
| `QSC_DEBUG_UPDATE_VERIFY_IDENTITY` | Boolean | `true` | 仅 ① | debug 校验包名；release / minifiedDebug 硬锁 true |
| `QSC_DEBUG_UPDATE_VERIFY_SIGNATURE` | Boolean | `true` | 仅 ① | debug 校验签名；release / minifiedDebug 硬锁 true |
| `QSC_KEYSTORE_FILE` | String | `keystore/android202691318649/android.keystore` | ① | 签名 keystore 路径（非敏感） |
| `QSC_KEYSTORE_KEY_ALIAS` | String | `com.qingshu.securitycenter` | ① | 签名别名（非敏感） |
| `QSC_KEYSTORE_PASSWORD` | String（敏感） | 空 | `ORG_GRADLE_PROJECT_*` / 用户级 | keystore 口令 |
| `QSC_KEYSTORE_KEY_PASSWORD` | String（敏感） | 空 | `ORG_GRADLE_PROJECT_*` / 用户级 | key 口令 |
| `QSC_ENABLE_CONFIG_VIEWER` | Boolean | `false` | [P] / ① | true=「关于」长按 10 秒进配置查看页 |
| `QSC_PYTHON` | String | 自动探测 `python3`→`python`→`py -3` | ①（`findProperty`） | 指定 Python 解释器 |

`QSC_ALLOW_SCREENSHOT`（默认 false，[P] / ①）是截屏 / 录屏放行开关：默认令牌页保持 `FLAG_SECURE`（黑屏、缩略图空白），置 true 全应用解除防护以便联调 / 演示 / 无障碍；**生产包不要打开**，否则验证码可被系统截屏捕获。所有变体都可配，因为放行仅影响屏幕捕获、不改变升级校验链。

### 发版脚本与 CI（30–38）

| 参数 | 类型 | 默认值 | 通道 | 作用 |
| --- | --- | --- | --- | --- |
| `QSC_IS_FORCE_UPDATE` | Boolean | `release_config.json.is_force_update` | **[J]** / ④ | 本次发版是否强制升级 |
| `QSC_AUTO_UPDATE` | Boolean | `release_config.json.auto_update`（基线 false） | **[J]** / ④ | 自动检查时弹框(true)还是 toast(false) |
| `RELEASE_KEYSTORE_B64` | String（敏感） | 无 | ③ shell 直读 | keystore 文件 base64，发版还原 |
| `GITHUB_TOKEN` | String（敏感） | 无 | ③ shell 直读 | 同步产物到 GitHub 的 PAT |
| `tag_name` | String | CNB 内置 | ③ | Tag 部署事件携带的 Tag 名 |
| `CNB_TOKEN` / `CNB_BRANCH` | String | CNB 内置 | ③ | 版本对齐回推仓库 |
| `NEW_VERSION` | String | 流水线内 export | ③ | 从 Tag 解析的 `X.Y.Z` |
| `release_config.json` 7 字段 | — | 见下 | 发版脚本 | 发版基线配置 |
| `package_release.py` 11 参数 | — | 见下 | 命令行 | 发版流程控制 |

### 库侧参数（qup 17 / scan 5 / udb 运行时）

| 库 | 参数集 | 构造位置 | 注入情况 |
| --- | --- | --- | --- |
| qup `UpdateConfig` 17 项 | `serverUrls` / `checkRetriesPerUrl` / `checkIntervalHours` / `enableForceUpdate` / `enableBackgroundCheck` / `downloadTimeoutMs`(300_000) / `downloadThreads` / `enableResume` / `connectTimeoutMs`(15_000) / `readTimeoutMs`(30_000) / `wifiOnlyDownload` / `allowCleartextDownload`(false) / `allowCleartextCheck`(false) / `requireChecksum` / `verifyApkIdentity` / `verifyApkSignature` / `cdnBaseUrl` / `cdnBaseUrlFallback` | `ValidatorApp.initQupUpdater()` | 12 项来自 BuildConfig；6 项用库默认（`checkRetriesPerUrl` / 两个超时 / 两个明文开关等）需改 Kotlin 并重出 AAR |
| scan `ScanOptions` 5 项 | `modes`（QR）/ `policy`（SINGLE_AUTO）/ `barcodeFormats`（FORMAT_QR_CODE）/ `stabilityMillis`(250) / `lensFacing`（后置） | `ui/scan/ScanScreen.kt` | 前两项宿主显式传，后三项用库默认 |
| udb 运行时配置 | `UdbConfig` / `GiteeOptions` / `GithubOptions` 的 `repo` / `branch` / `dir` / `ttl` / `token` / `apiUrl` | `BackupConfig`（`qingshu_backup` SharedPreferences） | 用户在备份设置页填写，不进 BuildConfig / key.yml |

`allowCleartextDownload` / `allowCleartextCheck` 与 `QSC_REQUIRE_HTTPS` 是不同层：前者是 qup 库对明文地址的**运行时**拦截，后者是 qsc **构建期**的地址校验 + Manifest 明文策略。

### release_config.json 与发版命令

`scripts/release_config.json` 基线 7 字段：`version_name`（`1.7.20`，发版按 Tag 写回）、`download_url`（`app-{versionName}.apk`）、`changelog`（空，优先取 CHANGELOG.md）、`is_force_update`（false）、`auto_update`（false）、`apk_path`、`output_path`。

```bash
cd "D:/WorkspaceProject/cnb/qingshu.work/Android/qsc"
python3 scripts/package_release.py --version-name 1.7.33                 # 常规发版
python3 scripts/package_release.py --no-build --no-sync --version-name 1.7.33  # 只重建 version.json
python3 scripts/package_release.py --version-name 1.7.33 --force --auto-update # 强制 + 弹框
```

`package_release.py` 11 个参数：`--no-bump` / `--version-name X` / `--bump-part` / `--no-sync` / `--no-build` / `--apk PATH` / `--out PATH` / `--download-url U` / `--changelog "..."` / `--force` / `--auto-update`。`--force` / `--auto-update` 是 `store_true`，只能置 true；要显式设 false 必须用 key.yml 或改 `release_config.json`。更多 CI 细节见[发版流水线](/projects/qsc/deploy/02-release-pipeline.html)。

## 注意事项

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| key.yml 配了 `QSC_DOWNLOAD_THREADS` 没生效 | 不在脚本白名单，裸名 Gradle 读不到 | 改 `ORG_GRADLE_PROJECT_QSC_DOWNLOAD_THREADS` |
| 开了续传却从不断点续传 | 续传仅线程数=1 时生效，或服务端未返回 ETag | 设 `ORG_GRADLE_PROJECT_QSC_DOWNLOAD_THREADS: 1`，确认响应有 `ETag` |
| 日志「未设置环境变量 QSC_BASE_URL」 | 白名单项写成 `ORG_GRADLE_PROJECT_` 前缀，脚本读不到裸名 | 白名单项改回裸名 |
| 地址拼接出现多余引号 / 空格 | YAML 裸写 `[a,b]` 被解析成数组 | 去方括号或整体加引号 |
| release 包「装得上但连不通」 | 后端 http 但开了 `QSC_REQUIRE_HTTPS=true`，或被明文策略拦 | 私有化 http 场景保持 false |
| 想让某版本强制但只改了宿主开关 | `QSC_UPDATE_ENABLE_FORCE` 默认 true，只能关不能开 | 改 key.yml `QSC_IS_FORCE_UPDATE: true` 或发版加 `--force` |
| key.yml `QSC_AUTO_UPDATE: true` 线上仍 false | 该字段只影响下次发版的 `version.json`，不回填已发布 JSON | 重新发版，核对日志 `autoUpdate = ...` |
| 配置查看页看不到库参数 | qup / scan 参数不经 BuildConfig | 改 Kotlin 构造并重出 AAR，配置查看页仍不显示库参数 |

::: danger 敏感字段不入库
两个 keystore 口令、签名口令、`RELEASE_KEYSTORE_B64`、`GITHUB_TOKEN` 只在密钥仓库 `key.yml` 或用户级 `~/.gradle/gradle.properties` 保存，绝不提交代码仓库；配置查看页对所有口令 / 令牌 / 盐 / 哈希字段名做掩码（正则 `(?i)(pass(word)?|secret|token|salt|hash|passphrase|keystore|pin|api[_-]?key)`），布尔开关例外不误伤。
:::

配置基础见[构建配置](/projects/qsc/reference/01-build-config.html)，发版流程见[发版流水线](/projects/qsc/deploy/02-release-pipeline.html)，构建命令见[构建与发布](/projects/qsc/deploy/01-build-and-release.html)。
