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

### 播放与转码

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 播放无画面 | 是否启用了 wgpu | mpv render API 只支持 OpenGL，必须只用 glow |
| 转码窗口开出第二个 | 窗口存在性判定 | `window_exists` 与 `focus_window` 分开；置顶失败不应重复开进程 |
| 收件箱文件没被取走 | 文件是否为 `.txt`、格式是否正确 | 取件端只认 `.txt`；先写 `.tmp` 再 rename；非 UTF-8 路径应为 `qsW8:` + hex |
| 转码暂停后数据丢失 | 是否误点了「停止」 | 暂停保留 `.part`，停止才是结束；启动清扫对「仍被持有」的 `.part` 有跳过护栏 |
| 非 UTF-8 路径变乱码 | 是否经过 `to_string_lossy` | 冷启动 `--add` 用 `OsString`、`.part` 用 `OsString::push`，不转 String |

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
