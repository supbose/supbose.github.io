---
layout: DocLayout
sidebar: false
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
title: 'qsTray 系统托盘'
tagline: '独立常驻托盘：单实例互斥、双击拉起/激活播放器、右键菜单'
stack: 'Rust + Win32 FFI'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsTray（`src/tray.rs`）是独立常驻的系统托盘进程：在通知区放一个图标，双击 / 左键把播放器拉起或激活，右键菜单提供常用入口。播放器关掉后托盘仍在，下次双击再拉起——这是方案 A「独立托盘」的取舍。本篇写全这一个应用的行为与排障。它不依赖任何 feature，基础构建即有（见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)）。

## 核心特性

- **独立常驻**：不随播放器退出，关闭播放器后托盘图标仍在。
- **播放器自动拉起**：`src/main.rs` 启动播放器时调 `spawn_tray_process()` 拉起同目录 `qsTray.exe`；找不到静默跳过并打印 `[tray] 未找到同目录的 qsTray.exe，跳过托盘启动`，失败不影响播放器。
- **全局单实例**：用全局互斥体名保证全系统只有一个托盘实例，重复启动不会叠图标。
- **拉起或激活**：统一的「打开一个 bin」逻辑——目标窗口已开着就置顶激活，否则冷启动同目录 exe。
- **右键菜单**：打开播放器 / 打开转码 / 打开剪裁 / 加密播放器 / 批量加密 / 退出托盘。
- **悬停提示**：托盘图标带 tooltip（`Shell_NotifyIconW` 的 `NIF_TIP`）。
- **Win32 FFI**：整段是消息泵 + 托盘，`unsafe` 调用不可避免，与 `win.rs` 的裸 API 写法一致。

## 使用场景

- **快速唤起**：双击托盘图标把播放器拉到前台；播放器没开就启动它。
- **多入口**：右键菜单直接打开转码、剪裁、加密播放器、批量加密。
- **常驻后台**：关掉播放器窗口后仍保留托盘，随时再开。

## 快速上手

### 前置条件

| 项 | 说明 |
| --- | --- |
| 系统 | Windows（依赖 Win32 Shell_NotifyIconW / TrackPopupMenu） |
| 位置 | `qsTray.exe` 需与目标 exe（如 qsPlayer.exe）放同一目录 |
| feature | 无，基础构建即有 |

### 启动与操作

```bash
qsTray.exe           # 常驻托盘，双击拉起或激活播放器
```

1. 启动后通知区出现托盘图标（缺图标资源时退化为无图标，仅 tooltip）。常见做法是启动播放器时由它自动拉起托盘；也可直接双击 `qsTray.exe`。
2. 双击 / 左键图标：目标窗口已开就置顶激活，否则从同目录拉起 qsPlayer.exe。
3. 右键图标：从菜单选打开播放器 / 转码 / 剪裁 / 加密播放器 / 批量加密 / 退出托盘。
4. 点「退出托盘」结束托盘进程——不影响已打开的其他窗口。

### 验证

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 常驻 | 关掉播放器后看通知区 | 托盘图标仍在 |
| 激活 | 播放器已开时双击托盘 | 播放器置前，不重复开进程 |
| 冷启动 | 播放器没开时双击托盘 | 拉起同目录 qsPlayer.exe |
| 单实例 | 重复启动 qsTray.exe | 只有一个托盘图标 |

## 配置

qsTray 无配置文件：菜单项与对应 exe 名写在 `src/tray.rs` 常量里（打开项对应同目录的 `qsPlayer.exe` / `qsTranscode.exe` / `qsCut.exe` / `qsVault.exe` / `qsVaultList.exe`）。要加菜单项需改源码并重新构建。

## 单实例与拉起逻辑

```rust
// 全局互斥体：保证全系统只有一个托盘实例
CreateMutexW(...)  // 已存在同名互斥体 → 退出，避免叠图标

// 统一的「打开一个 bin」逻辑
fn open_bin(title, exe_name, label) {
    if window_exists(title) { focus_window(title); return; }  // 已开 → 激活
    // 否则从同目录起 exe，找不到时打印诊断并退出
}
```

- 存在性判定（`window_exists`）与置顶（`focus_window`）分开——置顶可能被系统前台锁拒绝，不能因置顶失败就又开一个进程。
- 拉起同目录 exe 用 `ShellExecute`；找不到时输出 `[tray] 未找到同目录的 <exe>` 诊断，不静默失败。
- `QS_DEBUG_WIN=1` 等诊断开关对托盘同样适用，排查窗口查找问题时开启。

## 注意事项

::: tip 同目录依赖
托盘靠「同目录 sibling exe」工作——把 qsTray.exe 单独拷到别处，菜单项会找不到目标 exe。分发布局见[构建与打包](/projects/qsplayer/deploy/01-build-and-package.html)。
:::

| 现象 | 先检查 | 说明 |
| --- | --- | --- |
| 托盘图标不出现 | 是否已有 qsTray 实例；播放器启动时日志是否提示缺 exe | 全局互斥体保证单实例，第二个会被挡住；缺 exe 时播放器只跳过，需检查同目录布局 |
| 菜单点了没反应 | 同目录是否有对应 exe | 缺目标 exe 时只打印 `[tray] 未找到…` 日志 |
| 重复开播放器 | 窗口标题匹配是否成立 | 置顶失败不应重开；存在性判定与置顶分开处理 |

通用故障见[故障排查](/projects/qsplayer/dev/03-troubleshooting.html)。
