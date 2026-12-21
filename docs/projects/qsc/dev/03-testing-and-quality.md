---
layout: DocLayout
sidebar: false
title: '测试、许可校验与质量护栏'
tagline: 'Robolectric 单测、设备测试、开源许可清单三级校验、R8 与 i18n 守门'
parent: '/projects/qsc/'
icon: /icons/qsc.png
stack: 'Kotlin + Gradle + Robolectric + scripts/gen_licenses.py'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 的质量护栏覆盖了「代码正确性 / 依赖许可合规 / 发布包可验证」三层：单测用 Robolectric 在 JVM 上跑真 Room（内存库）与 Compose UI 测试，设备测试只覆盖 JVM 结构上不了的 AndroidKeyStore 与 SQLCipher native 层；依赖变更必须同步开源许可清单，由生成脚本 + 提交钩子 + Gradle `checkLicenses` 三级校验；发布包用 R8 混淆 + `minifiedDebug` 变体真机验证，i18n 用 lint `MissingTranslation` fatal 守门。本篇面向维护者把这些校验的执行方式、失败原因与修复路径写全。架构见[架构与模块](/projects/qsc/dev/01-architecture.html)，构建命令见[构建与发布](/projects/qsc/deploy/01-build-and-release.html)。

## 核心特性

- **JVM 单测（Robolectric 4.17）**：跑真 Room（in-memory）验证 DAO 与唯一索引；WorkManager 测试驱动 `BackupDirtySync` 的防抖 / 入队 / 替换 / 延迟语义；Compose UI 测试验证锁定覆盖层的触摸独占（防穿透）。
- **单测 JVM 参数**：`--add-exports=java.base/jdk.internal.access=ALL-UNNAMED`——Robolectric 4.17 FileDescriptor 拦截器需要访问 `jdk.internal.access.SharedSecrets`，JDK 21 模块系统默认不导出，缺此参数全部单测报 "Failed to interact with raw FileDescriptor internals"。
- **设备测试（androidTest）**：只覆盖 AndroidKeyStore（Robolectric 无此 JCA Provider）与 SQLCipher native 页级加密（Robolectric 加载不了 `libsqlcipher.so`，单测只能接明文 SQLite）；纯逻辑留在 `src/test`，不搬到设备上凑数。
- **开源许可清单强制同步**：新增 / 升级依赖必须重跑 `scripts/gen_licenses.py`，输出三处——应用内 `ui/about/ThirdPartyLicenses.kt`、随 APK `THIRD_PARTY_LICENSES.txt`、仓库根 `THIRD-PARTY-LICENSES.md`。
- **三级许可校验**：生成（脚本手动跑）→ 提交（`.githooks/pre-commit` 暂存含 `build.gradle.kts` / `settings.gradle.kts` 时校验）→ 构建（`./gradlew checkLicenses` 挂在 `check` 上，不通过即构建失败）。
- **R8 与 minifiedDebug**：release 开启 `isMinifyEnabled` + `isShrinkResources`，`minifiedDebug` 走同一套 R8 规则但用 debug 签名可直接 `adb install`，必须 `isDebuggable = false`（AGP 8 对 debuggable + minify 强制禁用优化，验证无意义）。
- **i18n 守门**：`lint { fatal += "MissingTranslation" }` 把漏翻提升为 fatal，随 `assembleRelease` 的 `lintVitalRelease` 自动执行；`github_oauth_client_id` 标 `translatable="false"` 豁免。
- **URL 构建期护栏**：所有 `QSC_*` URL 属性经 `requireUrlShape` 校验 `^https?://\S+$`，坏值构建期失败（防 1.7.22–1.7.24 的启动闪退）。
- **JDK toolchain**：Gradle `languageVersion=21` + Kotlin `jvmToolchain(21)`，缺失经 foojay resolver 自动下载，字节码目标 17（Robolectric SDK 36 沙盒要求 JVM ≥21）。

## 使用场景

| 场景 | 命令 / 位置 | 验证点 |
| --- | --- | --- |
| 本地跑全部 JVM 单测 | `./gradlew :app:testDebugUnitTest` | BUILD SUCCESSFUL，测试报告在 `app/build/reports/tests/` |
| 改了 DAO / 唯一索引 | 跑单测 + 真机恢复一次备份 | 不重复条目、唯一键生效 |
| 改了应用锁覆盖层 | Compose UI 测试 + 真机触摸穿透验证 | 验证前底层不可点击 |
| 新增 / 升级依赖 | `python scripts/gen_licenses.py` 再 `./gradlew checkLicenses` | 三处清单一致，否则退出 2 / 3 |
| 真机验证混淆包 | `./gradlew installMinifiedDebug` | 可安装、logcat 可见、升级 / 备份 / 扫码三链路正常 |
| 新增中英文案 | `values/strings.xml` + `values-en/strings.xml` 同步 | `assembleRelease` 的 lintVitalRelease 不报 MissingTranslation |
| 发版留档 mapping | `build/outputs/mapping/release/mapping.txt` | 崩溃堆栈可用 `retrace -verbose` 还原 |

## 快速上手

### 测试命令

```bash
cd "D:/WorkspaceProject/cnb/qingshu.work/Android/qsc"

# JVM 单测（Robolectric；已配置 --add-exports，无需手加）
./gradlew :app:testDebugUnitTest

# 设备测试（需连接真机 / 模拟器；覆盖 Keystore 与 SQLCipher native）
./gradlew :app:connectedAndroidTest

# 许可清单校验（挂在 check 上）
./gradlew checkLicenses
# 等价 Python 直跑：
python scripts/gen_licenses.py --check --strict

# 真机验证混淆包（debug 签名 + release 同款 R8）
./gradlew installMinifiedDebug

# 崩溃堆栈还原
retrace -verbose build/outputs/mapping/release/mapping.txt stacktrace.txt
```

验证：`testDebugUnitTest` 全绿；`checkLicenses` 打印「许可清单一致」；`installMinifiedDebug` 安装后 logcat 正常可见（说明 `isDebuggable=false` 生效但未禁用日志）。

### 许可清单生成与校验

```bash
python scripts/gen_licenses.py                   # 生成：依赖变更后必跑（同步 Kotlin + assets + markdown）
python scripts/gen_licenses.py --check --strict  # 校验：清单不同步退出 2，许可未解析退出 3
git config core.hooksPath .githooks              # 启用提交前校验（每个 clone 执行一次）
```

Windows 无 `python` 命令时用 `py -3 scripts/gen_licenses.py`；Gradle 任务自动探测 `python3` / `python` / `py -3`，也可显式 `./gradlew checkLicenses -PQSC_PYTHON=C:/path/to/python.exe`。`checkLicenses` 先跑 `exportRuntimeCoordinates` 导出 `releaseRuntimeClasspath` 的 `group:artifact:version` 到 `build/tmp/release_runtime_coordinates.txt`（强制每次执行、禁用 UP-TO-DATE，防陈旧坐标假通过），再交给 Python 用同一套许可解析逻辑比对。

## 配置

| 项 | 位置 | 值 / 说明 |
| --- | --- | --- |
| `testOptions.unitTests.isIncludeAndroidResources` | `app/build.gradle.kts` | `true`——Robolectric 需合并资源与 manifest，否则 `createComposeRule` 报 "Unable to resolve activity" |
| `jvmArgs("--add-exports=...")` | `tasks.withType<Test>` | `java.base/jdk.internal.access=ALL-UNNAMED` |
| `lint.fatal` | `android { lint }` | `MissingTranslation` |
| `isMinifyEnabled` / `isShrinkResources` | `release` / `minifiedDebug` | 均 `true`；`res/raw/keep.xml` 保留 `@xml/*` 与 `@mipmap/*` |
| `isDebuggable` | `minifiedDebug` | `false`（关键，见上） |
| `QSC_PYTHON` | gradle.properties / `-P` | 指定 Python 解释器（含空格参数用空格分隔） |
| `core.hooksPath` | git config | `.githooks`，启用 `pre-commit` 许可校验 |

## 注意事项

::: warning 三项升级校验 release 不可关
`requireChecksum` / `verifyApkIdentity` / `verifyApkSignature` 在 release 与 minifiedDebug 编译期硬锁 true，任何属性都关不掉；版本检查与下载阶段都经 `resolveUpdateAction` 统一裁决，FORCE_DOWNLOAD 由 `ValidatorApp` 自动下载，前台不得重复触发第二次下载。
:::

::: danger 资源收缩白名单
release 开启 `isShrinkResources` 后，`res/raw/keep.xml` 保留 `@xml/*`（`qup_file_paths` / `network_security_config*` / `locales_config`）与 `@mipmap/*`（启动图标）。白名单漏项会导致运行时找不到 FileProvider 路径或启动图，发版前须真机回归升级弹窗、通知与扫码登录。
:::

| 已知约束 | 状态 | 处理 |
| --- | --- | --- |
| R-1 proguard 整包 keep | 已裁定保持现状 | 三个库整包 keep 与文件头「反射面收敛」声明不一致；收窄前须真机回归加密库读写 / 备份导出导入 / 扫码登录三条主链路 |
| R-2 版本号基线 | 已裁定保持现状 | `QSC_VERSION_NAME` 是 main 基线，真实发版在 `vX.Y.Z` 分支；从 main 发版须显式传 `--version-name`，否则 versionCode 低于线上 |
| `lintDebug` 存量 error | 已知 | `ContextCastToActivity` 未修；i18n 守门只把 MissingTranslation 提为 fatal，不触及该存量项 |

<div class="faq">
  <div class="faq-item">
    <h4>改了依赖只提交 ThirdPartyLicenses.kt 够吗？</h4>
    <p>不够。<code>gen_licenses.py</code> 同时维护应用内 Kotlin、随 APK 的 assets 全文与仓库根 markdown 三处，缺任一处 <code>--check --strict</code> 都会失败；提交钩子和 check 任务都会拦下。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 i18n 只守 MissingTranslation？</h4>
    <p>i18n 是高频回归点且修复成本极低（补一条字符串）；<code>lintDebug</code> 的其它存量 error 属独立技术债，不混进发版守门，避免一次改太多引入新风险。</p>
  </div>
  <div class="faq-item">
    <h4>设备测试为什么不全搬到 JVM？</h4>
    <p>Robolectric 没有 AndroidKeyStore JCA Provider，也加载不了 <code>libsqlcipher.so</code>，这两层只能跑设备；纯逻辑留在 JVM 上成本低一个量级。</p>
  </div>
</div>

测试与构建见[构建与发布](/projects/qsc/deploy/01-build-and-release.html)，许可边界见[开源协议与声明](/projects/qsc/license/PROJECT_NOTICE.html)，依赖清单见[第三方依赖](/projects/qsc/deps.html)。
