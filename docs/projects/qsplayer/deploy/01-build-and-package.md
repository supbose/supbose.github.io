---
layout: DocLayout
sidebar: false
title: '构建与打包'
tagline: 'mpv 运行时准备、编译、三种 DLL 布局、静态 CRT、本地与 CI 打包'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv + MSVC'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

qsPlayer 是 Windows 桌面应用，构建的关键是准备 libmpv 运行时（链接期链接，不是 dlopen）、放好几个原生 DLL，并保证 CRT 静态链接。本篇把从零构建、分发布局、本地打包与 CI 打包写全。版本口径：发版版本号的唯一来源是 `package.json`（`Cargo.toml` 的 0.1.3 只是内部包标识，不参与发版命名）。

## 核心特性

- `libmpv2-sys` 是链接期链接（`rustc-link-lib=mpv`），MSVC 下需 `libmpv-2.dll` + `mpv.lib`（MSVC 导入库）。
- `build.rs` 自动把 dll / 字体复制到 `target/<profile>/`。
- 静态 CRT：`.cargo/config.toml` 开 `-C target-feature=+crt-static`，干净 Win10 无需装 VC++ 运行库。
- 本地包 `bin/` 布局与 CI 包平级布局两种都能跑；打包脚本会自动校验静态 CRT 与 DLL 的 SHA256。
- 发版包内 `README.txt` 的 exe 清单由 `scripts/package_release.py` 的 `EXE_FILES` 动态生成（当前 6 个，含 qsCut / qsTray、不含已搁置的 qsEdit 系列），不再手写「五个 exe」。
- 仓库还带一份静态「使用说明网站」源码 `site/`（原生 HTML/CSS/JS），部署地址为 <https://qsplayer.traesite.cn/>；版本号与下载地址由 `site/site.config.json` 单独注入，不随 `package.json` 自动更新。

## 使用场景

- 本地开发跑 `cargo run`。
- 本地出分发 zip（`npm run package`）。
- CI 手动按钮出包并发 pre-release。
- 维护官网静态页：改 `site/index.html` / `styles.css` / `main.js`，同步 `site/site.config.json` 的版本与下载地址。

## 快速上手

### 前置条件

| 项 | 说明 |
| --- | --- |
| 系统 | Windows x64（本地构建）/ Linux arm64 + cargo-xwin（CI） |
| Rust 工具链 | edition 2024；MSVC target（本地需 VS Build Tools 提供链接器） |
| mpv 运行时 | `libmpv-2.dll` + 自生成的 `mpv.lib`，放 `lib/` |
| Python | 运行 `scripts/*.py` 构建 / 打包脚本时需要 |

### 1. 准备 mpv 运行时（只需一次）

预编译包只提供 mingw 格式 `.dll.a`，MSVC 用不了，必须自己生成导入库：

```bash
# 下载 shinchiro/mpv-winbuild-cmake dev 包（含 dll + 头文件）；GitHub 不通用 gh-proxy 前缀
PROXY="https://gh-proxy.com"
VERSION="20261021"
curl -sL -o mpv-dev.7z "$PROXY/https://github.com/shinchiro/mpv-winbuild-cmake/releases/download/$VERSION/mpv-dev-x86_64-$VERSION-git-e471496c56.7z"
7z x mpv-dev.7z -o./mpvdev
mkdir -p lib
cp mpvdev/libmpv-2.dll lib/
cp -r mpvdev/include lib/include

# 生成 MSVC 导入库（内部走 dumpbin → lib /def:）
python scripts/make_mpv_lib.py lib/libmpv-2.dll lib
# → lib/mpv.lib（206 个导出符号）
```

产物：`lib/libmpv-2.dll`（121 MB，静态打包 ffmpeg 无外部依赖）、`lib/mpv.lib`、可删的 `.def/.exp` 中间产物、`include/`（备查）。`lib/*.dll`、`lib/*.lib` 已在 `.gitignore` 排除。

### 2. 编译与运行

```bash
cargo build --release
cargo run
cargo run -- "D:\path\to\movie.mp4"    # 命令行直接打开
```

`build.rs` 三件事：① `rustc-link-search=native=lib` 让链接器找到 `mpv.lib`；② 复制 `lib/libmpv-2.dll` 到 `target/<profile>/`；③ 复制 `src/font/*.ttf` 到 `target/<profile>/fonts/`。

### 3. 分发布局

分发时 6 个 exe（qsPlayer / qsTranscode / qsCut / qsVault / qsVaultList / qsTray）与 `fonts/` 放主目录，`bin/` 子目录放三个运行时 DLL（`libmpv-2.dll`、`vulkan-1.dll`、`d3dcompiler_47.dll`）、`ffmpeg.exe` / `ffprobe.exe` 及它们的 AV 系列 DLL。`python scripts/build_production.py` 自动收集并校验。`bin/` 内的 ffmpeg 是转码 / 剪裁导出子进程首选位置（`src/ffmpeg.rs::ffmpeg_bin()` 先查 exe 同级 `bin/`），`ffplay.exe` 代码无引用、不收包。

★ `bin/` 相对位置不能改：各加载 mpv 的 bin 在 `main()` 开头调 `shell::init_native_dll_dir()`，用 `SetDllDirectoryW` 把 exe 同级 `bin/` 插到「exe 目录之后、System32 之前」；`bin/` 不存在时不改动。旧平级布局与本地 `cargo run` 仍可跑，两种布局不必二选一。

关键 DLL 说明：

| DLL | 作用 | 缺失后果 |
| --- | --- | --- |
| `libmpv-2.dll` | 播放器核心（/DELAYLOAD 延迟加载） | 程序启动但播放失败 |
| `vulkan-1.dll` | libmpv 的静态导入，Win10 不自带 | 延迟加载抛 `0xC06D007E`，无窗口无弹窗直接退出、stderr 为空 |
| `d3dcompiler_47.dll` | Direct3D 编译 | 画面渲染失败 |

`vulkan-1.dll` 随包带官方 LunarG loader（1.4.363.0 x64，MIT/Apache-2.0，许可见 `VulkanRT-License.txt`），无需管理员安装；源文件与许可钉在 `.cnb/`，本地与 CI 都自动带上并校验 SHA256。

### 4. 本地打包

```bash
npm run package          # = python scripts/package_release.py
npm run package:check    # 只校验不写文件
```

按白名单从 `dist/` 生成 `dist/qsPlayer-<version>-windows-x64.zip` 与 `.sha256`，包内含 6 个 exe、`bin/` 下 3 个 DLL、`fonts/`、`runtime/` 全套兜底文件、中文 `README.txt` 与逐文件 SHA256 清单 `MANIFEST.txt`。`--no-runtime` 出精简包，`--version` / `--out` 可覆盖。打包前自检 6 个 exe 的静态 CRT 与两个 DLL 的 SHA256，不符即中止不产出。

**不要直接压缩整个 `dist/`**：里面还有 4 个动态 CRT 的 `qsVault - *.exe` 旧备份、客户回传诊断结果、许可证 / TOTP 备份目录。

### 5. CI 打包（页面手动触发）

push 和推 tag 都不自动打包。在 CNB 切到目标分支 → 分支详情页 → 点「打 Windows 包」（配置在 `.cnb/web_trigger.yml`）→ 填版本号则发 pre-release 并挂 zip/sha256，留空只出构建产物。推 `v*` 标签的老入口保留。

| 阶段 | 内容 |
| --- | --- |
| 工具链 | Linux/arm64 + cargo-xwin（自带 MSVC CRT 与 Windows SDK，免装 VS） |
| 交叉编译 | `cargo xwin build --release --target x86_64-pc-windows-msvc` |
| 打绿色包 | 官方 mpv 预编译包组装 dll / exe / d3dcompiler / ICU 运行时 / fonts |
| 发布 | 填版本号才建 pre-release 并上传附件 |

CI 链路（`.cnb/pack-windows.sh`）保持平级布局（包的 `mpv.exe` 要求 dll 同级）；本地包才是 `bin/` 布局。两边都要有 `lib/mpv.lib`：CI 用 `.cnb/gen-mpv-lib.sh` 从 `lib/mpv.def` 生成（纯 Python 写 COFF 导入库，无需 lib.exe），本地用 `scripts/make_mpv_lib.py`。`/DELAYLOAD` 的 stub 依赖 MSVC `delayimp.lib`（`.cargo/config.toml` 已显式加），少了报 `undefined symbol: __delayLoadHelper2`。ICU 三个 `.so` 走本仓制品库、sha256 锁死（换版本改脚本顶部 `ICU_SHA`）。

## 使用说明网站（`site/`）

仓库自带面向终端用户的静态说明站，部署在 <https://qsplayer.traesite.cn/>，内容按「第一次启动 → 播放 → 工具箱（剪裁 / 转码 / 加密）→ 格式 → 加密与播放 → 解压后的目录注意事项」组织，并用页内 tab 与明暗主题切换。

| 文件 | 职责 |
| --- | --- |
| `site/index.html` | 页面结构与全部中文文案；版本号位置用 `data-site-version`、下载按钮用 `data-site-download` 占位 |
| `site/main.js` | 主题切换（`localStorage` 记忆 `qsplayer-site-theme`）、滚动入场、工具箱 tab、`fetch("site.config.json")` 注入版本与下载地址 |
| `site/styles.css` | 明暗主题样式 |
| `site/site.config.json` | 唯一配置：`version` 与 `downloadUrl`；**当前为 `v1.2.15`**，与发版真源 `package.json` 的 `1.2.17` 不一致，属于源码里的已知漂移，发版时需手动同步 |

维护要点：

- 这是纯静态页，不需要 Rust 工具链，也没有 npm 构建脚本；直接改文件并部署 `site/` 目录即可。
- `scripts/build_demo_web.sh` / `scripts/setup_web.sh` 是 egui wasm 模板残留，已被标注「已废弃」，依赖仓库中不存在的 `crates/egui_demo_app` 与 `web_app` feature；`package.json` 的 `build:web` 入口也已移除，维护官网**不要**调用这两个脚本。
- 官网内容与本站文档的分工：官网讲「怎么用」，本站 `guide/` / `reference/` / `dev/` 讲参数、边界与实现，遇到冲突以源码为准。

## 验证

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 编译 | `cargo build --release` | 6 个 exe 生成 |
| 静态 CRT | `npm run package:check` | 白名单 exe 无动态 CRT 导入 |
| 包完整 | 解压 zip | 6 exe + 3 DLL + fonts + README + MANIFEST 齐全 |
| 运行 | 双击 qsPlayer.exe | 有窗口、能播放，`fonts/` 删掉也能回退系统字体 |
| ffmpeg 可定位 | 打开转码 / 剪裁窗口跑一小段 | 优先命中 `bin/ffmpeg.exe`；缺 ffmpeg 时按查找顺序报明确失败 |
| 包内 README | 解压后看 `README.txt` | exe 清单与包内实际 6 个 exe 一致，由 `EXE_FILES` 动态生成 |
| 官网版本 | 打开官网看下载区 | 版本号来自 `site/site.config.json`；当前源码写 `v1.2.15`，与实际发版 `1.2.17` 不一致时需同步后再发布 |

文档侧的完整验证命令见[命令行与配置](/projects/qsplayer/reference/01-cli-and-config.html)；源码权威测试基线为 `cargo test --bins -- --test-threads=1` → 1219 passed / 1 ignored / 0 failed。

## 链接期 vs 运行期：mpv 的两件事

`libmpv2-sys` 是**链接期**链接（`rustc-link-lib=mpv`），不是 `dlopen`。所以 Windows/MSVC 下要同时备齐两样，缺一不可：

| 文件 | 作用 | 缺失后果 |
| --- | --- | --- |
| `libmpv-2.dll`（121 MB） | 运行期加载，静态打包了完整 ffmpeg | 程序无窗口退出 |
| `lib/mpv.lib`（MSVC 导入库） | **链接期**必需，由 dll 经 `make_mpv_lib.py` 生成 | 编译报 unresolved external |

`/DELAYLOAD:libmpv-2.dll` 常被误解：它只是把 mpv 调用改成运行期才 `LoadLibrary`，**链接期依然需要 `mpv.lib`** 让硬编码的链接指令通过。开发机与 CI 两边都要有 `lib/mpv.lib`。

## 分发布局的 DLL 搜索链

```text
app/
  qsPlayer.exe  qsTranscode.exe  ...（6 个静态 CRT exe）
  bin/
    libmpv-2.dll     121 MB，静态 ffmpeg，仍依赖系统 UCRT
    vulkan-1.dll     libmpv-2.dll 的静态导入，Win10 不自带
    d3dcompiler_47.dll / ICU 运行时
  fonts/            HarmonyOS Sans SC（缺字形符号靠自绘图标）
  runtime/          全套兜底文件
  README.txt        自动生成中文说明
```

- `bin/` 这个相对位置**不能改**：Windows 默认 DLL 搜索路径不含 exe 子目录，而 `libmpv-2.dll` 是 `/DELAYLOAD`，所以各 exe 在 `main()` 开头把 `bin/` 加入 DLL 搜索路径（`add_dll_directory`）。旧平级布局仍兼容（`bin/` 不存在就不改顺序）。
- **`vulkan-1.dll` 是最隐蔽的坑**：Win10 不自带（靠显卡驱动），缺失时 `libmpv-2.dll` 抛 `0xC06D007E`，**程序无窗口、无弹窗直接退出，stderr 为空**——表现像"双击没反应"，实际是 DLL 缺失。
- 官方 `mpv.exe` 要求 `libmpv-2.dll` 与自己同级，不能迁进 `bin/`；自研 exe 两种布局都能加载。

## 静态 CRT 与白名单校验

`.cargo/config.toml` 开 `-C target-feature=+crt-static`，发版白名单里的 exe 全部静态链接 MSVC CRT，不导入 `VCRUNTIME140.dll` / `api-ms-win-crt-*.dll`——干净 Win10 上直接可跑。

打包脚本会校验 6 个 exe 的静态 CRT、`vulkan-1.dll` 与 `libmpv-2.dll` 的 SHA256，任何一项不符即中止、不产出 zip。**不要直接压缩整个 `dist/`**：里面还有 4 个仍是动态 CRT 的 `qsVault - *.exe`（调试产物），混进去会在干净机器上启动失败。

体积主因：`libmpv-2.dll` 静态打包完整 ffmpeg 达 121 MB。

## 注意事项

::: warning woff2 要先转 ttf
egui 0.37 字体后端是 skrifa，只认 sfnt 容器（ttf/otf/ttc），woff2 被静默忽略（中文变方块）。用 `python scripts/woff2_to_ttf.py` 重新生成（依赖 `pip install fonttools brotli`）。
:::

::: tip MSVC 工具与 Git Bash
Git Bash（MSYS）会篡改以斜杠开头的参数（如 `/dependents`），导致 dumpbin 无输出。调 MSVC 工具时加 `MSYS_NO_PATHCONV=1` 并把 `/` 写成 `//`。
:::
