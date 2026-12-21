---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '备份、升级校验、扫码、许可清单、纯本地模式与版本基线按症状处理'
parent: '/projects/qsc/'
icon: /icons/qsc.png
stack: 'Kotlin + Jetpack Compose'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

本文按症状汇总 qsc 开发与使用的常见问题，覆盖备份、升级、扫码、构建、纯本地模式五类。核心诊断入口：升级失败的 `AllEndpointsUnavailable`、构建期的 `checkLicenses`、设置页纯本地模式横幅。

## 核心特性

- 升级失败有明确错误分类（瞬时 / 非瞬时、全部不可用）。
- 构建期强校验（许可清单、URL 形状、签名配置），问题在打包前暴露。
- 纯本地模式在设置页常驻横幅提示，避免「以为联网其实没联」的误判。

## 升级失败的定位路径

升级是跨库（qup）+ 宿主 + 系统的链路，失败点分散——按这个顺序收窄：

```text
升级没触发 / 失败
   │
   ├─ 检查是否纯本地模式 → NetworkGate 拦了 UPDATE_CHECK / APK_DOWNLOAD
   │     └─ 设置页有常驻横幅提示；关掉本地模式再试
   │
   ├─ 检查多地址日志 → 是否全 AllEndpointsUnavailable
   │     ├─ 是 → 网络/CDN 问题；前台应引导官方下载页
   │     └─ 否 → 看请求到哪一步失败
   │
   ├─ 检查版本比较 → 本地 versionCode 读到了吗
   │     └─ 读不到 fail-closed 中止（安全设计，不是 bug）
   │
   ├─ 检查下载前六道预检 → 摘要规格/HTTPS/WiFi/空间/单飞
   │     └─ 严格模式缺摘要会在下载前拒绝
   │
   └─ 检查身份校验 → 包名/versionCode/签名
         └─ 任一失败先删包再抛错；签名失败警惕 CDN 被替换
```

## 云备份同步异常的定位

| 现象 | 先检查 | 处理 |
| --- | --- | --- |
| 同步不动 | `UdbGate.isNetworkAllowed` | 纯本地模式会拦下每次请求 |
| 本地写没上云 | 写队列是否 flush | WorkManager 两阶段先 flush 再 pull；看 FlushResult.failed |
| 远端有本地没有 | 冲突策略 | `MERGE_MISSING`/`PULL_MISSING` 才会补齐；`LOCAL_WINS` 不会 |
| 删了没同步 | 设计如此 | udb 不做删除传播，需在各设备分别删 |
| 令牌失效 | token 存储/Device Flow | GitHub Device Flow 重授权；Gitee PAT 是否过期 |
| 恢复后条目少 | 密钥不同或去重 | 换机须用同一备份密码；恢复按密钥去重合并 |

## 应用锁与防截屏异常

| 现象 | 先检查 | 处理 |
| --- | --- | --- |
| 锁屏没触发 | `ProcessLifecycleOwner` 前后台事件 | 冷启动与回前台都应锁；检查是否被系统优化杀掉 |
| 锁屏下仍能见页面 | `AppLockOverlay` 层级 | 顶层不透明覆盖，验证前不可交互；检查是否被其它 Window 盖过 |
| 生物识别用不了 | 设备是否录入 + androidx.biometric | 无生物识别时走应用锁密码通道 |
| 令牌页能截屏 | `FLAG_SECURE` 是否加上 | 仅 `CODES` 路由加；离开恢复是正常的，其它页面本就可截 |
| 扫码确认页可截 | 设计范围 | 只有令牌页受 FLAG_SECURE 保护；扫码内容不显示明文码值 |

::: tip 证据清单
报升级/同步问题时附：app 版本名与 versionCode、三个 AAR 版本、是否纯本地模式、`NetworkGate` 拦截日志、`FlushResult` / `UpdateError.message`（英文技术细节在 message 里，界面只显示 userMessage）。
:::

## 注意事项

### 备份与恢复

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 备份密码忘了 | 是否有其它可用备份 | 备份密码是唯一解密钥匙，远端不保存、无找回手段，对应备份永久无法解密 |
| 恢复后令牌没增加 | 恢复是否按密钥去重 | 已存在的令牌自动跳过是预期行为，检查是否是重复备份 |
| 云备份没同步 | 是否开了纯本地模式、网络闸门状态 | 纯本地模式下 udb 请求在 `UdbGate` 即被拦下；关闭后重试 |

### 升级与校验

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| release 包关不掉升级安全校验 | 当前变体 | `requireChecksum` / `verifyApkIdentity` / `verifyApkSignature` 在 release 与 minifiedDebug 编译期硬锁 true；内网联调改用 debug 变体 `QSC_DEBUG_UPDATE_*` |
| 升级检查失败 | 更新地址可达性 | 所有地址不可用时抛 `AllEndpointsUnavailable`，展示「官方下载」兜底；瞬时错误自动重试 1 次，非瞬时直接切下一地址 |
| 服务端 version.json 与 APK 不匹配 | 版本规则 | versionCode `major×10000+minor×100+patch`，服务端须同规则；从 main 发版显式指定版本名 |

### 扫码与构建

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 扫码识别不到 / 误触 | 稳定窗口、barcodeFormats | 需连续稳定 250ms 才判定；确认 `barcodeFormats` 仅含 `FORMAT_QR_CODE` |
| 扫码登录被拒 | `origin` 是否白名单内 | 白名单外来源直接拒绝；生产在 `qr_trusted_origins` 配置可信域名 |
| 新增依赖后构建失败 | 许可清单是否重生成 | 先跑 `python scripts/gen_licenses.py` 生成 ThirdPartyLicenses.kt 并提交，否则 checkLicenses 失败 |
| key.yml 配了参数不生效 | 注入通道是否正确 | 白名单项写裸名（脚本转 -P）；非白名单项写 `ORG_GRADLE_PROJECT_` 前缀，见[配置注入与查看](/projects/qsc/reference/05-config-injection.html) |
| 「关于」长按 10 秒进不去配置页 | 该包是否 `QSC_ENABLE_CONFIG_VIEWER=true` | 默认关闭、入口完全隐藏；本地 `./gradlew assembleDebug -PQSC_ENABLE_CONFIG_VIEWER=true` 验证 |
| 升级抽屉长按 3 秒没切备用源 | 是否在下载中 / ALT 列表是否为空 | 下载中长按无效；空列表则入口不存在，查 key.yml `QSC_ALT_DOWNLOAD_URLS` |
| 切语言后文案仍是旧语言 | appContext 的 locale | 升级 / 错误文案经 `withAppLocale()` 取当前 locale；补 `values-en/strings.xml` |
| 令牌页能截屏了 | `QSC_ALLOW_SCREENSHOT` 是否被置 true | 生产包保持 false；true 会解除 FLAG_SECURE、验证码可被系统截获 |

<div class="faq">
  <div class="faq-item">
    <h4>纯本地模式的影响？</h4>
    <p>开启后更新检查 / 下载、登录 / 注册 / 扫码确认、云端备份停止；令牌增删改出码、应用锁、本机 .qsc 备份正常。这是应用层限制，不影响设备上其它应用。</p>
  </div>
  <div class="faq-item">
    <h4>为什么确认页绝不自动 confirm？</h4>
    <p>扫码登录是防钓鱼中继的关键环节。即使来源通过白名单，也必须由用户在二次确认页主动确认——白名单外来源直接拒绝，绝不自动放行。</p>
  </div>
  <div class="faq-item">
    <h4>升级抽屉为什么不能点外部关闭？</h4>
    <p>下载中遮罩吞点击、<code>onDismiss = null</code>，只能经抽屉内按钮关闭 / 取消，避免误关中断下载。这是强约束，勿回退。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 versionCode 会从 main 发版出问题？</h4>
    <p><code>QSC_VERSION_NAME</code> 是基线，真实发版落在 <code>vX.Y.Z</code> 分支；从 main 直接发版须显式传 <code>--version-name</code>，否则 versionCode 低于线上导致 Play 单调门槛与自升级链路失效（已知约束 R-2）。</p>
  </div>
</div>

构建见[构建与发布](/projects/qsc/deploy/01-build-and-release.html)，配置见[构建配置](/projects/qsc/reference/01-build-config.html)与[配置注入与查看](/projects/qsc/reference/05-config-injection.html)，发版产物分发见[发版流水线与产物分发](/projects/qsc/deploy/02-release-pipeline.html)，单测 / 许可校验见[测试与质量护栏](/projects/qsc/dev/03-testing-and-quality.html)。
