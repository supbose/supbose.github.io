---
layout: DocLayout
sidebar: false
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
title: 'qsTranscode 转码压缩'
tagline: '批量转码：参数档案、四态按钮、进程级暂停与收件箱入列，含验证与排障'
stack: 'Rust + egui + ffmpeg'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsTranscode（`src/transcode.rs`）是独立的转码压缩窗口，由播放器控制条「转码」按钮拉起，也可单独启动。它用 ffmpeg 编码，参数档案与历史落共享 SQLite。本篇写全这一个应用的用法与内部机制——四态按钮、进程级挂起、收件箱入列；加密 / 裁剪是别的应用，见各自篇章。工具集全貌见[架构与工具集](/projects/qsplayer/dev/01-architecture.html)（链接见站内）。

## 核心特性

- **参数档案 + 工具栏快捷格式**：档案存共享 SQLite，切换即用；工具栏「快捷格式」下拉列出自定义档案与「不套用档案」，选中即把整组参数载入全局面板，行级「编码设置」仍优先于快捷选择；默认不套用档案，按列表组成自动识别目标形态，不覆盖手调码率 / 分辨率。输出格式全表见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)。
- **媒体类型筛选即处理筛选**：「显示选项」同时勾选视频 / 音频，默认全开；未命中的文件既不显示也不进「全部转换」队列，列表顶部会显示「显示 0 / 共 N」。
- **主按钮四态**：空闲「全部转换」→ 运行中「全部暂停」→ 暂停中「继续转码」→ 停止中…（禁用防重复）；运行行另有独立「停止」，语义是中止，不是暂停。
- **进程级暂停（加固后）**：`src/ffmpeg.rs` 的 `ProcGuard` 在 Windows 上持进程句柄防 PID 复用 + 创建时间交叉校验，枚举 ffmpeg 线程 `SuspendThread`/`ResumeThread`——全部线程成功才算生效，任何失败回滚；写入冻结、`.part` 保留、看门狗计时一并冻结。
- **收件箱入列**：窗口已开时不新起进程，播放器把文件写进 `%TEMP%\qsTranscode-inbox` 的 `.txt` 请求，本窗口每 500ms 轮询取走。
- **窗口单实例**：连点不重复开窗；存在性判定与置顶分开，置顶失败不重开进程。
- **非 UTF-8 路径安全**：请求内容双轨编码（合法 UTF-8 原样写，非 UTF-8 写 `qsW8:` + 十六进制），全程不经过 `to_string_lossy`。

## 使用场景

- **压缩视频**：控制条「转码」把当前播放文件带进本窗口，选档案后批量转换。
- **批量队列**：一次加入多个文件，统一跑完；中途可整体暂停。
- **多进程联动**：播放器、转码窗口同时开着，新文件自动入列、窗口置前，不重复开进程。

## 快速上手

### 前置条件

| 项 | 说明 |
| --- | --- |
| ffmpeg | 转码依赖 ffmpeg 可执行文件，随分发包或系统 PATH 提供 |
| feature | 该 bin 需 `store-db`（见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)） |
| 参数档案 | 首次使用在窗口内新建一套，存共享 SQLite |

### 启动与入列

```bash
qsTranscode.exe --add="D:\Media\a.mp4"     # 冷启动并加入待转列表（--add 可重复传）
qsTranscode.exe --demo --params                # 示例数据 + 启动即展开参数面板
```

从播放器控制条点「转码」时：

| 情形 | 行为 |
| --- | --- |
| 转码窗口未开 | 拉起 qsTranscode.exe，用 `--add=<路径>` 把当前播放文件带过去，启动即在列表里 |
| 转码窗口已开 | 不新起进程：把文件写进收件箱目录，本窗口轮询取走并入列，同时把窗口移到前台 |

### 验证

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 转码四态 | 点主按钮依次观察 | 空闲→运行中→暂停中→停止中，文案与禁用状态正确 |
| 暂停不卡死 | 暂停转码等待超过看门狗阈值 | 进程挂起期间看门狗计时冻结，不会被误判卡死；恢复后继续写同一 `.part` |
| 收件箱入列 | 转码窗口已开时从播放器点转码 | 文件进列表、窗口置前，不新起进程 |
| 输出可播 | 转一段 H.264 到 H.265 | 输出文件大小下降且能被播放器正常打开 |
| 快捷格式 | 工具栏选一份自定义档案 | 全局参数整组载入，行级档案仍覆盖快捷选择；默认「不套用」时按文件类型自动识别 |
| 筛选生效 | 关掉「音频」只勾视频后点全部转换 | 列表顶部显示「显示 N / 共 M」，音频文件不建任务 |
| 暂停时子进程退出 | 暂停中从任务管理器结束 ffmpeg | 下一轮 `try_wait()` 察觉，界面退出「已暂停」而不是永远挂着 |
| 格式约束 | 选 WebM + H264 | 组合在下拉里置灰并注明原因；0 字节产物按失败删除 |

## 配置

- 转码参数档案与历史：SQLite `%APPDATA%\qsPlayer\qsplayer.db`（与播放器、qsCut 共用）。
- 输出格式：`src/encode_format.rs`，细节见仓库 README。
- 诊断环境变量 `QS_DEBUG_WIN=1` 输出转码窗口枚举日志。

## 转码四态与进程挂起

批量转换主按钮是个四态状态机，不是简单的「开始 / 停止」：

```text
空闲「全部转换」
   │ 点击
   ▼
运行中「全部暂停」  ──点击──▶ 暂停中「继续转码」
   │                                  │ 点击
   │ 请求停止                          └──▶ 回到运行中
   ▼
停止中…（禁用防重复点击）→ 空闲
```

**暂停是进程级挂起**，不是「停止再重来」：`ProcGuard` 在 Windows 上枚举 ffmpeg 线程调 `SuspendThread`/`ResumeThread`——写入冻结、`.part` 保留、看门狗计时一并冻结。继续时从冻结点接着写，不重头转。

护栏：进程启动时会清扫遗留 `.part`，但遇到「仍被持有」（上次的 ffmpeg 还活着）则跳过，不硬删——避免两个进程同时写同一个半成品。

## ProcGuard 的四道护栏

进程级挂起用裸 Win32 实现，P0/P1 修复后不再是「只凭 PID 枚举线程」：

| 护栏 | 源码行为 | 防止什么 |
| --- | --- | --- |
| 句柄防 PID 复用 | `ProcGuard::new` 用 `OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION)` 持句柄，进程对象不销毁则 PID 不复用 | 子进程退出后挂到无关进程 |
| 创建时间校验 | `still_same_process()` 对比 `GetProcessTimes` 的创建时间，句柄对应原进程才允许操作 | 极端情况下的 PID 回收误伤 |
| 全部线程成功 | `apply_all()` 最多三轮枚举新线程，任一 `SuspendThread`/`ResumeThread` 失败就回滚已操作线程；`resume()` 失败重试 3 次 | 部分成功导致状态机与实际进程不一致 |
| 存活与收尾 | 挂起期间每轮 `try_wait()` 探测崩溃 / 外部 kill；停止时先 `resume()` 再 `kill()`，`wait_child_bounded()` 最多等 5s 后强杀 | 窗口永远停在「已暂停」或 kill 后收不到退出 |

挂起期间不读进度管道、不跑停滞看门狗；恢复时丢弃挂起期积压的进度消息并重置 `last_msg`，否则 120s 无进度会被误判卡死。统一的取消标识是 `ERR_CANCELLED = "已取消"`，调用方用它判「用户取消」而不是靠字符串散落比较。

## 输出格式与 ffmpeg 定位

视频与纯音频各有独立「输出格式」下拉，选中项同时决定封装器（`of=`）、编码器（`oac=` / `ovc=`）和产物后缀，不是只改扩展名：

| 目标形态 | 默认 | 可选 | 关键约束 |
| --- | --- | --- | --- |
| 视频 | MP4 / `libx264` | MP4 / MKV / MOV / AVI / WebM | MKV 的封装器名是 `matroska`；MOV 只收 H264 / H265；AVI 只收 H264 + MP3/PCM；WebM 只收 VP9 + Opus/Vorbis（软件编码 `libvpx-vp9`，不下发 x264/x265 的 `preset`，CRF 模式补 `b=0`） |
| 纯音频 | MP3 | MP3 / M4A / AAC / WAV / OGG / FLAC | M4A 是 mp4 封装的 AAC（带元数据 / 封面），AAC 是 ADTS 裸流；WAV / FLAC 无损、不下发码率；OGG 用 Vorbis 质量编码，下发 `oacopts=b=` 会让 mpv 不发 EndFile 导致整批卡住 |

不兼容组合在下拉里直接置灰并注明原因，编码前还有一次预检（例如「MOV 只支持 H264/H265 视频编码，无法输出 H265」）；绕过界面也不会静默产出坏文件。产物落盘后为 0 字节按失败上报并删掉空文件。完整格式表与编码字段见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)。

ffmpeg 可执行文件查找顺序（`src/ffmpeg.rs::ffmpeg_bin()`）：**exe 同级 `bin/ffmpeg(.exe)` → exe 同级 `ffmpeg(.exe)` → `C:/ffmpeg/bin/ffmpeg.exe` → `D:/ffmpeg/bin/ffmpeg.exe` → PATH**。发布包把 `ffmpeg.exe` / `ffprobe.exe` 与它们的 DLL 放在 `bin/` 下；`ffplay.exe` 无代码引用、不进包。NVENC 编码器用 `cq` 代替 `crf`（`crf` 需转换）。

## 收件箱的路径编码（双轨）

跨进程递文件路径不用 `WM_COPYDATA` / 命名管道（egui 不给业务层原始窗口消息），改用 `%TEMP%\qs<名字>-inbox` 目录轮询。请求文件先写 `.tmp` 再 `rename` 成 `.txt`，取件端每 500ms 只认 `.txt`——避免读到写一半的内容。

| 路径类型 | 写入 | 取件端 |
| --- | --- | --- |
| 合法 UTF-8 | 原样写 | 原样读，字节与旧版完全一致（新旧 exe 互读） |
| 含孤立代理项等非 UTF-8 | `qsW8:` + 十六进制字节 | 按 hex 无损还原 |
| 无标记且非 UTF-8 / 脏 hex | — | 丢弃，绝不喂给 `unsafe` 转换 |

冷启动 `--add` 用 `OsString`、`.part` 用 `OsString::push`，全过程不经过 `to_string_lossy`——非 UTF-8 路径不会被 U+FFFD 改写。

## 注意事项

::: tip 暂停 ≠ 中止
转码「暂停」是进程级挂起 ffmpeg 子进程、写入冻结、`.part` 保留；要彻底结束请点运行状态行的「停止」。进程启动清扫 `.part` 时有「仍被持有则跳过」护栏，另一实例暂停转码不会被误删。
:::

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 播放器点转码没反应 | 本窗口是否已在运行、收件箱 `.txt` 是否被取走 | 已开时不新起进程，靠收件箱投递 |
| 文件名乱码 | 路径是否含非 UTF-8 | 双轨编码应无损；若被 U+FFFD 改写说明某处用了 `to_string_lossy` |
| 恢复转码从头开始 | `.part` 是否被删 | 检查是否有别的实例清扫了仍被持有的半成品；暂停期间文件被独占，清扫会用自改名探测跳过 |
| 状态显示「已暂停」但进程不在 | 暂停期间是否被外部 kill | `ProcGuard` 每轮 `try_wait()` 检测退出；如果界面没更新，检查是否用了旧版 exe |
| 报「编码停滞超过 120s（看门狗已终止）」 | 是否处于挂起态 | 挂起时看门狗冻结属预期；恢复后 `last_msg` 重置，不应再误报；仍在转但无进度消息时会按停滞处理 |
| 找不到 ffmpeg | 发布包 `bin/` 与 PATH | 查找顺序见上；优先同目录 `bin/ffmpeg.exe`，其次 `C:/ffmpeg/bin`、`D:/ffmpeg/bin`，最后 PATH |

跨 exe 通用故障见[故障排查](/projects/qsplayer/dev/03-troubleshooting.html)。
