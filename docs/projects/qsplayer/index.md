---
layout: DocLayout
sidebar: false
title: '音视频播放器 (qsPlayer)'
tagline: '基于 libmpv 的桌面音视频播放器，支持转码、裁剪与加密视频播放'
tags: [桌面端, Windows, Rust]
icon: /icons/qsplayer.svg
iconBg: 'linear-gradient(135deg, rgba(210,153,34,0.22), rgba(210,153,34,0.06))'
github: https://cnb.cool/supbose/rust/player/qsPlayer
download: https://cnb.cool/supbose/rust/player/qsPlayer
website: https://qsplayer.traesite.cn/
version: v1.2.16
platform: Windows x64
type: 桌面应用
stack: 'Rust + egui + libmpv'
---

## 介绍

qsPlayer 是一个 **Rust 单一 crate、多 bin** 的桌面音视频工具集（`Cargo.toml` 内 8 个 `[[bin]]`，其中 6 个维护中、2 个已搁置）。解码、音画同步、seek 与硬件解码全部交给 libmpv，本项目只负责窗口、控件与交互；画面经 mpv render API 直出 GPU 纹理，无 CPU 拷贝。

各功能拆成独立可执行文件，彼此通过**同目录 sibling exe** 或**收件箱目录**协作，不共享进程内存：播放器点「转码 / 剪裁 / 加密」时拉起（或复用）对应窗口，把当前文件经 `--add=<路径>` 或 `%TEMP%\qs*-inbox` 投递过去。UI 全部基于 eframe/egui 自绘（`src/kit` 设计令牌 → 基础组件 → 页面模板），无第三方控件库。

::: tip 已搁置的 bin
`qsEdit`（`src/edit.rs`）与 `qsEditNew`（`src/edit_new.rs`）自 2026-11-12 起停止开发，仅留作历史备份、源码零改动；剪辑 / 裁剪能力统一由 qsCut 接管，发版白名单不含这两个 exe。
:::

## 核心特性

### qsPlayer — 主播放器（`src/main.rs`）

- 无边框自绘窗口，标题栏、空状态、控制条全部自绘；打开文件 / 命令行传参 / 窗口拖放三种入口
- 播放列表四种循环模式：顺序 → 列表循环 → 单曲循环 → 随机；进度拖动、音量、倍速、全屏
- 底部状态栏显示时长、分辨率、编码器、丢帧；音频文件用 symphonia 探测元数据并绘制频谱
- 播放历史与收藏落 SQLite（`%APPDATA%\qsPlayer\qsplayer.db`，与转码侧共库），历史支持「续播」
- 工具箱菜单三项：剪裁 → qsCut、转码 → qsTranscode、加密 → qsVaultList（单实例复用，已开着就置顶）
- 文件关联注册（`src/file_assoc.rs`，写系统注册表 / LaunchServices）；双击关联文件时若窗口已开，经播放器专用收件箱投递，与转码收件箱互不串扰

### qsTranscode — 转码压缩（`src/transcode.rs`）

- 用 mpv 编码模式（`o`/`of`/`ovc`/`oac`）在后台线程逐文件执行，视频重编码、抽音轨成 MP3 等
- 批量主按钮四态：全部转换 → 全部暂停 → 继续转码 → 停止中…；暂停是**进程级挂起 ffmpeg 子进程**（枚举线程 `SuspendThread`/`ResumeThread`），写入冻结、`.part` 保留，恢复后续写同一文件
- 参数档案（Profile）存 SQLite，与 qsCut 共用同一份档案和格式定义表（`src/encode_format.rs`）
- 输出格式同时决定封装器、编码器与扩展名，不兼容组合在下拉中置灰，编码前另有预检

### qsCut — 视频剪裁（`src/cut.rs`）

- 五段纵向下钻布局：标题栏 / 预览区 + 文件列表 / 可剪切播放条（标尺、区间、播放头）/ 音频轨 / 底部操作条
- 预览用与播放器同一份 `player.rs`（libmpv → FBO → egui 纹理）真实出画面；音频轨复用波形解码绘制真实 PCM 峰值包络
- 剪切区间经 `ExportPlan` 转成 ffmpeg `-ss`/`-t` 参数后台导出：先写 `.part`，成功后改名，失败清理
- 输出格式复用 qsTranscode 的参数档案；媒体来源三条：冷启动 `--add=`、命名收件箱、直接拖入

### qsVault — 加密播放（`src/vault.rs`）

- 把媒体加密为 `.qsv` 容器，解锁后经 `qsv://` 协议交给 libmpv **流式解密播放，明文不落盘**；批量解出明文是唯一落盘路径
- 一个 exe 四个态：Locked（锁屏输口令）/ Playing（解密播放）/ Encrypting（加密）/ Decrypting（批量解密）
- 加密内核（`src/crypto.rs`）：Argon2id 内存硬化派生 + ChaCha20 流加密；新文件摘要用 BLAKE3-256（实测 2.8 GiB/s），旧文件 SHA-256 按 flags 兼容读回；2026-11-17 起新文件带 `keyed_mac` 头 MAC
- 许可证体系（`src/vault_license.rs`）：`.qsvlic` 序列号许可证 + TOTP 二因子，凭据缓存走 DPAPI 保护；口令不进 argv / 收件箱 / 环境变量，用完立即 `zeroize`
- 硬纪律：口令错与文件坏同一条提示；锁定 = 就地清零；口令丢失不可恢复必须在锁屏明说

### qsVaultList — 批量加解密（`src/vault_list.rs`）

- 目录导入、多线程批量加密 / 解密任务列表；行右键菜单（加密 / 解密 / 暂停 / 取消 / 删除），暂停落在工作线程块边界（Condvar 真停线程）
- 多把密钥 + 别名：许可证（QSC1 v5）与 TOTP（QTT v2）列表缓存，加密用「选中把」，解密按文件头 license_id 跨列表解析钥匙
- 双击数据行 / 播放图标 = 播放文件：明文拉 qsPlayer、加密拉 qsVault 流式播放（经一次性令牌通道递送凭据免输直进），绝不触发加解密
- 日志弹窗记录每次加解密的时间与耗时；列表 / 日志上限、完成提示音等可在设置里配

### qsTray — 系统托盘（`src/tray.rs`）

- 常驻独立进程，全程裸 Win32（消息泵 + `Shell_NotifyIconW`），不引入 GUI 框架；全局互斥体保证全系统单实例
- 双击 / 左键拉起或激活播放器；右键菜单：打开播放器 / 打开转码 / 打开剪裁 / 加密播放器 / 批量加密 / 退出

## 使用场景

- 本地音视频播放，尤其需要硬件解码零拷贝输出的场景
- 批量转码压缩：视频重编码、视频抽音轨成 MP3、统一文件格式，中途可挂起恢复
- 按时间区间裁剪视频片段，带真实画面预览与音频波形
- 把敏感视频加密成 `.qsv` 容器后分发，解锁流式播放、明文不落盘
- 开发调试：`--uitpl` / `--demo` 等参数查看 UI 模版与示例数据

## 快速上手

### 构建运行

```bash
# 1. 准备 mpv 运行时（一次性）：libmpv-2.dll + 头文件放进 lib/，再生成 MSVC 导入库
python scripts/make_mpv_lib.py lib/libmpv-2.dll lib   # → lib/mpv.lib（206 个导出符号）

# 2. 编译（default 全开 = 全部 bin；build.rs 自动复制 dll 与字体到 target/<profile>/）
cargo build --release

# 只编单个 bin 时按 required-features 裁剪依赖树（例：qsCut 跳过 symphonia 与加密内核）
cargo build --release --no-default-features --features=store-db --bin qsCut

# 3. 运行
cargo run --bin qsPlayer -- "D:\path\to\movie.mp4"
cargo run --bin qsTranscode --release
cargo run --bin qsCut --release
cargo run --bin qsVault --release
cargo run --bin qsVaultList --release
cargo run --bin qsTray --release
```

### 各 exe 使用示例

```bash
qsPlayer.exe "D:\Media\影片.mkv"            # 命令行直接打开；也可拖放文件到窗口
qsPlayer.exe --uitpl                        # UI 模版演示页（列表态）；--uitpl-empty 为空状态
qsTranscode.exe --add="D:\Media\a.mp4"      # 冷启动并加入待转列表（可重复传）
qsTranscode.exe --demo --params             # 示例数据 + 启动即展开参数面板
qsCut.exe --add="D:\Media\a.mp4"            # 冷启动剪裁窗口并带入文件
qsVault.exe --add="D:\Media\a.qsv"          # 打开加密文件（口令只在窗口输入，不进 argv）
qsTray.exe                                  # 常驻托盘，双击拉起播放器
npm run package                             # python scripts/package_release.py 按白名单出分发包
```

<div class="kbd-table-wrap">

| 快捷键 | 功能 |
| --- | --- |
| <kbd>Space</kbd> | 播放 / 暂停 |
| <kbd>←</kbd> / <kbd>→</kbd> | 快退 / 快进 5 秒 |
| <kbd>↑</kbd> / <kbd>↓</kbd> | 音量增 / 减 5 |
| <kbd>M</kbd> | 静音开关 |
| <kbd>F</kbd> | 全屏开关 |
| <kbd>Ctrl</kbd> + <kbd>O</kbd> | 打开文件 |
| <kbd>Ctrl</kbd> + <kbd>F</kbd> | 打开文件夹（导入全部媒体到列表） |
| <kbd>Esc</kbd> | 退出全屏 / 关闭弹窗 |

</div>

### 分发布局

6 个维护中的 exe 与 `fonts/` 放主目录；`libmpv-2.dll`、`vulkan-1.dll`、`d3dcompiler_47.dll` 放 `bin/` 子目录（相对位置不可改，程序启动时经 `SetDllDirectoryW` 把 `bin/` 加入 DLL 搜索路径；旧的平级布局也能跑）：

```text
qsPlayer 分发目录/
├── qsPlayer.exe  qsTranscode.exe  qsCut.exe
├── qsVault.exe   qsVaultList.exe  qsTray.exe
├── fonts/                    # HarmonyOS Sans SC 三字重（ttf）
└── bin/                      # libmpv-2.dll、vulkan-1.dll、d3dcompiler_47.dll
```

## 配置

- **跨应用共享设置**：`qsCommon.prefs` 一份文件被各 bin 挂载，主题 / 认证默认项等保证多窗口外观一致
- **参数档案与历史**：SQLite 库固定在 `%APPDATA%\qsPlayer\qsplayer.db`（qsPlayer 历史/收藏、qsTranscode/qsCut 档案共用）
- **收件箱目录**：`%TEMP%\qsTranscode-inbox`、`%TEMP%\qs<名字>-inbox`（如 `qsCut-inbox`）；请求文件先写 `.tmp` 再 rename 成 `.txt`，非 UTF-8 路径用 `qsW8:` + 十六进制双轨编码无损传递
- **诊断环境变量**：`QS_DEBUG_WIN=1` 输出转码窗口定位的窗口枚举日志
- **静态 CRT**：`.cargo/config.toml` 开 `-C target-feature=+crt-static`，发版 exe 全部静态链接 MSVC CRT
- **版本号唯一来源是 `package.json`**（当前 `1.2.16`）；`Cargo.toml` 里的 `0.1.3` 只是包标识，不参与发版命名

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/qsplayer/deps.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么必须禁用 wgpu、只用 glow？</h4>
    <p>mpv 的 render API 只支持 OpenGL。若同时启用 wgpu，画面要绕一圈系统内存才能送进 UI，硬件解码的零拷贝优势全部作废。</p>
  </div>
  <div class="faq-item">
    <h4>运行库与 DLL 有什么坑？</h4>
    <p>exe 静态 CRT，干净 Win10 无需装 VC++ 运行库；但 libmpv-2.dll（约 121 MB，已静态打包 ffmpeg）仍依赖系统 UCRT。`vulkan-1.dll` 是 libmpv-2.dll 的静态导入，Win10 不自带——缺失时程序无窗口静默退出（`0xC06D007E`），随包携带官方 LunarG loader（1.4.363.0）即可。</p>
  </div>
  <div class="faq-item">
    <h4>字体要注意什么？</h4>
    <p>egui 0.37 字体后端 skrifa 不认 woff2，须先经 `scripts/woff2_to_ttf.py` 转成 ttf；运行期按「exe 同级 fonts/ → 源码目录 → cwd」探测，缺失自动逐字重回退系统字体。</p>
  </div>
  <div class="faq-item">
    <h4>加密播放的保护边界是什么？</h4>
    <p>能挡第三方播放器 / ffprobe 直读、拷贝途中泄露、离线爆破提速（Argon2id）；挡不住同账户进程读内存、翻拍 / HDMI 采集、播放中实时篡改（流密码非 AEAD）。口令丢失不可恢复。序列号是 `.qsvlic` 的 KDF 口令，不是 `.qsv` 文件本身的解密钥匙。</p>
  </div>
  <div class="faq-item">
    <h4>打包与许可？</h4>
    <p>用 `npm run package` 按白名单出包（自检静态 CRT 与 DLL SHA256），不要直接压缩整个 `dist/` 目录。mpv 主体为 GPL 系许可，闭源分发前需评估。</p>
  </div>
</div>

<p class="tip tip-qsplayer">⚠️ 当前版本不提供任何防截屏能力：F4 的防截屏、失焦遮罩、记住密码、主窗口「加密播放」入口均未实现，屏幕内容可被 OBS、Win+Shift+S、任务栏缩略预览正常捕获。</p>
