---
layout: DocLayout
sidebar: false
title: '构建与打包'
tagline: 'mpv 库准备、构建命令、分发布局与运行库依赖'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsPlayer 是单一 crate、多 bin 项目；构建前需准备 libmpv 运行时，发版经 `npm run package` 按白名单出包。

## 核心特性

- `build.rs` 自动复制 dll 与字体到 `target/<profile>/`
- 单 bin 构建时按 `required-features` 裁剪依赖树
- 发版 exe 全部静态链接 MSVC CRT

## 快速上手

### 构建

```bash
# 1. 准备 mpv 运行时（一次性）
python scripts/make_mpv_lib.py lib/libmpv-2.dll lib   # → lib/mpv.lib（206 个导出符号）

# 2. 编译（default 全开 = 全部 bin）
cargo build --release

# 只编单个 bin 时按 required-features 裁剪
cargo build --release --no-default-features --features=store-db --bin qsCut

# 3. 运行
cargo run --bin qsPlayer -- "D:\path\to\movie.mp4"
```

### 分发布局

6 个维护中的 exe 与 `fonts/` 放主目录；`libmpv-2.dll`、`vulkan-1.dll`、`d3dcompiler_47.dll` 放 `bin/` 子目录（相对位置不可改，程序启动时经 `SetDllDirectoryW` 把 `bin/` 加入 DLL 搜索路径）：

```text
qsPlayer 分发目录/
├── qsPlayer.exe  qsTranscode.exe  qsCut.exe
├── qsVault.exe   qsVaultList.exe  qsTray.exe
├── fonts/                    # HarmonyOS Sans SC 三字重（ttf）
└── bin/                      # libmpv-2.dll、vulkan-1.dll、d3dcompiler_47.dll
```

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>运行库与 DLL 有什么坑？</h4>
    <p>exe 静态 CRT，干净 Win10 无需装 VC++ 运行库；但 <code>libmpv-2.dll</code>（约 121 MB）仍依赖系统 UCRT。<code>vulkan-1.dll</code> 是 libmpv-2.dll 的静态导入，Win10 不自带——缺失时程序无窗口静默退出（<code>0xC06D007E</code>），随包携带官方 LunarG loader 即可。</p>
  </div>
  <div class="faq-item">
    <h4>打包与许可？</h4>
    <p>用 <code>npm run package</code> 按白名单出包（自检静态 CRT 与 DLL SHA256），不要直接压缩整个 <code>dist/</code> 目录。mpv 主体为 GPL 系许可，闭源分发前需评估。</p>
  </div>
</div>
