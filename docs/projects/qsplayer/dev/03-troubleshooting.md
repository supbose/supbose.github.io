---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '构建链接、DLL 加载、字体、播放与转码常见问题及诊断入口'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

本文按「构建 → 启动 → 播放 → 转码」四段汇总 qsPlayer 常见问题。诊断手段：启动日志（字体实际用的是哪份）、`QS_DEBUG_WIN=1`（窗口枚举）、收件箱目录内容、包内 `MANIFEST.txt`（文件校验）。

## 核心特性

- 启动日志会打印实际使用的字体文件与回退情况。
- `QS_DEBUG_WIN=1` 输出转码窗口 `EnumWindows` 枚举日志。
- 发布包 `MANIFEST.txt` 逐文件 SHA256，可用于核对包完整性。

## 按症状的因果链

"双击没反应""无窗口退出且 stderr 为空"这类症状，根因常在 DLL 链上而非代码——按因果顺序查：

```text
程序无窗口退出 / 双击没反应
   │
   ├─ 查 bin/vulkan-1.dll 在不在
   │    └─ 缺 → libmpv-2.dll 静态导入它，抛 0xC06D007E
   │          无窗口、无弹窗、stderr 空（最隐蔽的坑）
   │
   ├─ 查 bin/libmpv-2.dll 在不在（121 MB）
   │    └─ 缺 → DELAYLOAD 运行期 LoadLibrary 失败
   │
   ├─ 查 DLL 搜索路径：exe 是否把 bin/ 加入 add_dll_directory
   │    └─ 新版把 DLL 移进 bin/，旧 exe 不改搜索路径就找不到
   │
   ├─ 查 UCRT：libmpv-2.dll 依赖系统 UCRT（Win10 自带）
   │    └─ 精简版 Windows 删了 UCRT → 加载失败
   │
   └─ 查 exe 的 CRT：打包白名单须全静态 CRT
        └─ 混入动态 CRT 的 qsVault - *.exe → 干净机器上启动失败
```

## 编译期问题定位

| 现象 | 根因 | 处理 |
| --- | --- | --- |
| unresolved external: mpv | 缺 `lib/mpv.lib`（链接期导入库） | 用 `scripts/make_mpv_lib.py` 从 dll 生成；`/DELAYLOAD` 不能替代它 |
| 链接找不到 mpv | `cargo:rustc-link-search=native=lib` 未生效 | 确认 `lib/` 相对工作目录位置 |
| MSYS2 pacman 装 libmpv 后卡死 | 包管理器装的库与本项目链接方式冲突 | 用官方 shinchiro/mpv-winbuild-cmake dev 包，不用 pacman 版 |
| eframe 编译错 wgpu 相关 | 开了默认 features | `default-features = false` + `features = ["glow"]` |
| 字体符号显示方框 | `fonts/` 缺 HarmonyOS Sans SC | 该字体缺 ✕✓▾▴▶ 字形，图标本应自绘；核对 fonts 布局 |

## 播放与转码问题

| 现象 | 先检查 | 处理 |
| --- | --- | --- |
| 画面黑/无硬解 | VO 是否 gpu-next、GPU 驱动 | 换驱动；确认 render API 走 GPU 纹理 |
| 转码暂停后续接不上 | `.part` 是否被另一个 ffmpeg 持有 | 启动清扫有"仍被持有则跳过"护栏；杀残留进程再试 |
| 看门狗误判超时 | 是否处于挂起态 | 挂起期间看门狗一并冻结，属预期；继续后恢复计时 |
| 收件箱文件路径乱码 | 是否非 UTF-8 路径 | 双轨编码应以 `qsW8:` + hex 传递；脏 hex 被丢弃是设计 |
| 加密文件解不开 | 是否新 keyed_mac 头 / 老 SHA-256 flags | 老文件按 flags 兼容读；序列号是 .qsvlic 的 KDF 口令，不是文件密钥 |

::: tip 无弹窗退出的通用排查
release 是 GUI 子系统，启动失败不会弹错误框。先看 `bin/` 下三个 DLL 是否齐全与版本匹配，再看是否有残留 ffmpeg 进程占用 `.part`，最后才怀疑代码。
:::

## 续期、缓存与凭据问题

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| TOTP 续期输入正确码仍被拒 | 是否连错 5 次进入 30 秒冷却 | `code_cooling()` 对所有验码入口统一节流，等冷却结束；成功验码会清零计数 |
| 续期成功但重启后又过期 | 是否有「缓存写盘失败」红字提示 | 写盘失败时内存已续但不回滚，重启后按磁盘状态恢复；排查 `%APPDATA%` 权限与 DPAPI 缓存目录 |
| qsVault 续期后 qsVaultList 看不到 | 两边是否读同一份缓存 | 两个应用共用 DPAPI 缓存，`save_totp_caches_merged()` 只追加；若缓存写盘失败则另一边看不到 |
| 缓存目录出现 `.corrupt-*` 文件 | 原缓存是否损坏 | 损坏文件被改名隔离而非删除，可留作取证；重新导入许可证 / TOTP 恢复 |
| 剪贴板里的序列号 / 密钥没了 | 是否超过 60 秒 | `shell::CLIPBOARD_SECRET_TTL` 到点写空串覆盖，属预期；跨应用的复制感知不到，到点也会清 |
| 解密失败后输出目录留 `.part` | exe 是否早于 P0-1 修复 | 新路径在 `check_keyed_mac()` 里对 IO 错误 / MAC 不一致都删 `.part`；旧 exe 需升级 |
| 删源没执行 | 是否只过了无密钥摘要校验 | 删源只认 `verify_roundtrip()` 的 `RoundtripOk`，密文被改动或源文件大小变化都会拒绝 |
| 导出超时却报「已取消」 | exe 是否早于 P1-5 修复 | 新路径用独立 `timed_out` 优先归类为「导出超时（预算 …s）」；`ERR_CANCELLED` 只表示用户取消 |

## 注意事项

### 构建与链接

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| `undefined symbol: __delayLoadHelper2` | `.cargo/config.toml` 是否加 `delayimp.lib` | `/DELAYLOAD` 的 stub 依赖 MSVC delayimp，rustc 不会自动带，需显式链接 |
| `rustc-link-lib=mpv` 找不到库 | `lib/mpv.lib` 是否存在（Windows/MSVC） | 用 `scripts/make_mpv_lib.py` 从 dll 生成 MSVC 导入库；CI 用 `.cnb/gen-mpv-lib.sh` |
| dumpbin 无输出 | Git Bash 参数是否被 MSYS 改写 | 加 `MSYS_NO_PATHCONV=1`，把 `/` 写成 `//` |
| 中文变方块 | 字体是否为 woff2 | egui 0.37 只认 ttf/otf/ttc，用 `woff2_to_ttf.py` 转换；内置字体缺失会回退系统字体 |

### 启动与 DLL

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 双击无窗口直接退出、stderr 为空 | `bin/vulkan-1.dll` | 缺它时延迟加载 libmpv 抛 `0xC06D007E`；随包带一份官方 LunarG loader 放 `bin/` |
| 程序能启动但播放失败 | 系统 UCRT | libmpv 是外部预编译 DLL，依赖系统 UCRT；精简系统先补 Windows Update |
| DLL 找不到 | `bin/` 相对位置 | `init_native_dll_dir()` 把 exe 同级 `bin/` 加进搜索路径；旧平级布局也能跑 |
| 关联文件开出两个播放器 | 窗口标题「音视频播放器」是否可枚举 | 单实例先 `window_exists` 再用 `NamedInbox("Player")` 投递；不能用 `focus_window` 的返回值判定 |
| 播放器启动后没托盘 | 同目录 `qsTray.exe` / 已有托盘实例 | 启动只尝试拉一次，缺 exe 时日志 `[tray] 未找到…`；托盘全局单实例 |

### 播放与转码

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 播放无画面 | 是否启用了 wgpu | mpv render API 只支持 OpenGL，必须只用 glow |
| 转码窗口开出第二个 | 窗口存在性判定 | `window_exists` 与 `focus_window` 分开；置顶失败不应重复开进程 |
| 收件箱文件没被取走 | 文件是否为 `.txt`、格式是否正确 | 取件端只认 `.txt`；先写 `.tmp` 再 rename；非 UTF-8 路径应为 `qsW8:` + hex |
| 转码暂停后数据丢失 | 是否误点了「停止」 | 暂停保留 `.part`，停止才是结束；启动清扫对「仍被持有」的 `.part` 有跳过护栏 |
| 非 UTF-8 路径变乱码 | 是否经过 `to_string_lossy` | 冷启动 `--add` 用 `OsString`、`.part` 用 `OsString::push`，不转 String |
| 找不到 ffmpeg | 发布包 `bin/`、固定安装目录、PATH | 查找顺序：exe `bin/ffmpeg(.exe)` → exe 同级 → `C:/ffmpeg/bin` → `D:/ffmpeg/bin` → PATH |
| 缩略图一直生成中 | 单张是否超过 15s | 超时置取消位；后台线程未停则 `ThumbTask` 所在 Thumbnailer 退休重建 |
| 暂停后进程消失但 UI 还在等 | 挂起期间是否被外部 kill | `ProcGuard` 每轮 `try_wait()` 应察觉；旧 exe 无此护栏 |

<div class="faq">
  <div class="faq-item">
    <h4>为什么并发跑 cargo test --bins 偶尔失败？</h4>
    <p>qsEdit 的 <code>encode_paused_freezes_child_then_resumes</code> 与 qsCut 的「自定义输出目录的陈旧残片被清扫且活跃残片保留」存在既有时序抖动，单独重跑均通过。权威基线请用 <code>cargo test --bins -- --test-threads=1</code>：1219 passed / 1 ignored / 0 failed。</p>
  </div>
</div>

<div class="faq">
  <div class="faq-item">
    <h4>打包校验为什么中止？</h4>
    <p><code>npm run package</code> 前会自检 6 个 exe 的静态 CRT、<code>vulkan-1.dll</code> 与 <code>libmpv-2.dll</code> 的 SHA256，任何一项不符即中止且不产出 zip。动态 CRT 通常是误把旧备份 <code>qsVault - *.exe</code> 打包进来了。</p>
  </div>
  <div class="faq-item">
    <h4>为什么不要直接压缩 dist/？</h4>
    <p><code>dist/</code> 里还有 4 个动态 CRT 的 <code>qsVault - *.exe</code> 旧备份、客户回传诊断结果、许可证 / TOTP 备份目录。必须用 <code>npm run package</code> 按白名单出包。</p>
  </div>
</div>

构建细节见[构建与打包](/projects/qsplayer/deploy/01-build-and-package.html)，加密边界见[加密与安全设计](/projects/qsplayer/dev/02-security.html)。
