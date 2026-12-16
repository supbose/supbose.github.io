---
layout: DocLayout
sidebar: false
title: 'lite 精简版下载器'
tagline: '模态弹窗六态、默认无服务无提权无插件，后台检测 + 下载暂停 + 自定义阶段图标'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 Launcher](/projects/launcher/)

## 介绍

lite（crate `lite`，可执行文件 `lite.exe`）是 newLauncherclient 仓库的第三个构建单元，也是 workspace 的第三个成员，定位为「纯启动下载器」：只做检测 → 下载 → 校验 → 安装 → 启动，界面为模态弹窗 + 六态固定框体（440×380），默认不卸载服务、不提权、不安装插件。它与完整客户端 `launcherclient.exe` 共用 `src-core` 后端（`cli` / `config` / `manifest` / `download` / `install` / `flow` 等）与本地 `windui` UI 框架，区别只在界面壳与默认边界。

本篇面向需要给终端用户分发轻量更新器的集成方，讲清 lite 的可见逻辑、默认边界、打包命令、自定义图标与排障。完整状态屏客户端见[终端用户使用](/projects/launcher/guide/01-end-user.html)，后端配置字段见[配置项](/projects/launcher/reference/01-configuration.html)，打包产物的清单契约见[命令行与清单契约](/projects/launcher/reference/02-cli-and-manifest.html)。

## 核心特性

- **模态弹窗六态固定框体**：窗口固定 `440×380`（`theme.rs` 的 `WINDOW_W` / `WINDOW_H`），六个核心态 `checking` / `available` / `downloading` / `verifying` / `done` / `error`，另加 `check-timeout` / `paused` 两个特化态，共 8 个演示阶段（`DEMO_STAGES`，新阶段追加在末尾以保持 `--stage N` 编号稳定）。
- **启动即隐藏、后台检测**：启动后立即隐藏窗口，在后台线程做更新检查；无更新则静默退出，有更新才弹窗；若 300 ms 内还没出决策，先显示「检测中」屏，避免用户以为没启动。
- **20 秒检测看门狗**：后台检测假死超过 20 s 时切到「检测超时」态，提供重试 / 跳过 / 退出三个出口。
- **Ctrl+Alt+U 兜底唤起**：窗口被永久隐藏时可用该快捷键手动唤起，避免只能杀进程。
- **下载暂停**：接 `qsltd-updater-core` 的 `DownloadPause`（`pause` / `resume` / `wait_while_paused`），暂停徽标 `PAUSED_BADGE = "已暂停"` 注入后映射为 `paused` 态；分卷以 `.part` 保留断点，恢复后从断点续传。
- **默认无服务 / 不提权 / 无插件**：随包 `update.json` 固定 `services: []`、`required_libs_enabled: false`、`fail_open: true`；未配置服务时更新不触发 UAC，清单下发的必要库 / 插件一律不下载不安装。
- **按需提权**：显式配置 `--service <名称>` 后，`services` 非空，core 在安装前执行 `sc stop` / `sc delete` 并按原有规则请求管理员权限。
- **运行期自动规范化 SVG 图标**：`lite.exe` 读取 `style/*.svg` 时即时把 `viewBox` 收紧到图形本体（透明边会自动画满、超出画布会自动放大不裁切），最终用户只要把 SVG 放进 `style/` 即可，无需 Python 或重新打包。
- **exe 文件图标与版本信息嵌入**：`lite/version.rc` 的 `1 ICON "../assets/icon.ico"` 由 `lite/build.rs` 调系统 `rc.exe` 编入 exe（与 `src-windui` 共用根 `assets/icon.ico`），版本信息由 `scripts/build.py` 打包时从 `package.json` 同步；非 Windows 平台自动跳过。
- **独立的产物目录**：无服务包输出到 `dist/<版本>/lite/`，带服务包输出到 `dist/<版本>/lite-service/`，exe 名固定 `lite.exe`，不覆盖完整客户端与共享 `target/<profile>/update.json`。

## 使用场景

- **无服务应用的轻量更新**：目标程序没有 Windows 服务、无需补库时，用 `lite:release` 打最小更新器，检测失败直接启动已装版本，不打扰用户。
- **带服务应用**：目标程序装有服务（如 `QsmServer`）时，服务进程会占住安装目录，必须用 `lite:release:service` 显式配置服务名，让 core 在安装前停删服务并提权。
- **自定义品牌形象**：把自家图标放进 `style/`（png 或 svg，按阶段 key 命名），无需改代码或重编译即可替换窗口里的阶段图标；资源管理器里的文件图标则替换 `assets/icon.ico` 后重编。
- **离线逐屏演示 / 截图**：用 `--demo` + `--stage` + `--screenshot` 在本地复现任意阶段界面，不联网、不读配置，适合设计与验收比对。

## 快速上手

### 前置条件

| 项 | 说明 |
| --- | --- |
| 系统 | Windows x64；windui 基于 Win32 / DirectWrite，非 Windows 不嵌入资源但可编译 |
| Rust 工具链 | edition 2024，`rust-version = 1.99.1` |
| windui 依赖 | 本地路径 `../../wind-ui-rust`（与 `src-windui` 同一路径依赖），需先 clone 到声明位置 |
| Python | 用 `build_lite.py` 打包时必需（读取 / 生成 `update.json`、同步版本） |

### 构建与本地运行

```powershell
# 在仓库根构建 lite（workspace 成员）
cargo build -p lite --release

# 本地正式版运行（debug 档，走 lite/runtime/）
npm run lite:run
npm run lite:run:release      # release 档

# 逐屏演示，不联网、不读配置
npm run lite:demo
npm run lite:demo:list        # 列出全部演示阶段
```

本地 `npm run lite:run` 时，`run_lite.py` 会把 `lite/config/update.json` 写到 `lite/runtime/update.json` 并把 exe 复制到该目录；直接运行 `target/<profile>/lite.exe` 而不放配置时，core 可能生成通用默认模板，那不是 lite 专用配置，不推荐。

### 打包一次正式发布

```powershell
# 先看最终配置与产物路径，不编译、不落盘
npm run lite:build:dry -- --name "聚合音乐" --app-name qsm

# 目标应用无服务
npm run lite:release

# 目标应用带服务（如 QsmServer）
npm run lite:release:service
```

`lite:release` 等价于：

```powershell
python scripts/build_lite.py --name "聚合音乐" --app-name qsm `
  --manifest-url https://qsc.cdn.qcsm.ltd/update/qsm/version_2.json `
  --manifest-url https://qsw.us.ci/update/qsm/version.json `
  --homepage https://qsm.us.ci --retry-times 5 --max-versions 3
```

`lite:release:service` 在上面基础上再加 `--service QsmServer`，产物输出到 `dist/<版本>/lite-service/`。

### 验证一次打包

| 检查点 | 方法 | 期望 |
| --- | --- | --- |
| 配置预览 | `npm run lite:build:dry` | 打印的 `services` / `required_libs_enabled` / `fail_open` 符合要求 |
| 产物齐全 | 查看 `dist/<版本>/lite/`（带服务为 `lite-service/`） | `lite.exe` 与 `update.json` 同目录存在 |
| 默认边界 | 打开随包 `update.json` | `services: []`、`required_libs_enabled: false`、`fail_open: true` |
| 文件图标 | 资源管理器查看 `lite.exe` | 显示根 `assets/icon.ico` 图标（非 Windows 跳过） |
| 阶段图标 | 放进 `style/` 后运行 | 自定义图片按 42×42 图标位 `Fill` 拉满，SVG 自动收紧 viewBox |
| 界面复现 | `npm run lite:demo` + `--stage N` | 对应阶段弹窗正常渲染，可截图 |

## 配置

lite 随包配置的取值优先级：**CLI 参数 > `QSLTD_*` 环境变量 > `lite/config/update.json` 模板**。例如 `QSLTD_NAME="环境变量标题" python scripts/build_lite.py --name "命令行标题"` 最终 `name` 为「命令行标题」。

### 产品线参数（与 `build.py` 共用）

| 参数 | 说明 |
| --- | --- |
| `--name <标题>` | 写入 `update.json.name`，同时作为构建期默认标题，最长 64 字符 |
| `--app-name <名称>` | 写入 `app_name`，决定配置 / 下载 / 安装目录；仅允许字母数字开头、由字母数字 `. _ -` 组成 |
| `--manifest-url <地址>` | manifest 地址，可重复传，顺序即故障转移优先级 |
| `--homepage <地址>` | 官网首页，需以 `http://` 或 `https://` 开头 |
| `--retry-times <0-10>` | 写入 `retry_times`（0 按 1 处理） |
| `--max-versions <N>` | 写入 `max_versions`，至少为 1 |

### lite 专属参数

| 参数 | 说明 |
| --- | --- |
| `--launch <目标程序>` | 覆盖随包 `launch`，默认 `lite/config/update.json` 中的 `qsm.exe` |
| `--current-version <版本>` | 覆盖随包 `current_version` |
| `--allow-missing-sha256` | 写入 `require_sha256: false`，仅可信内网 / 自建环境使用 |
| `--service <服务名>` | 可选、可重复；写入 `services`。配置后 core 安装前停删服务并请求管理员权限；不传沿用模板 `[]` |
| `--out-subdir <目录名>` | 产物输出子目录，默认 `lite`；带服务包建议 `lite-service` 避免覆盖无服务包 |

### 控制类参数

| 参数 | 说明 |
| --- | --- |
| `--version` | 只打印 `package.json` 版本号后退出 |
| `--sync-version-only` | 只同步并校验版本文件，不编译 |
| `--dry-run` | 只校验参数、打印最终配置与产物路径，不落盘 |

### 支持的 QSLTD_* 环境变量

| 环境变量 | 说明 |
| --- | --- |
| `QSLTD_APP_NAME` | 应用名 |
| `QSLTD_NAME` | 构建期标题 |
| `QSLTD_MANIFEST_URLS` | 多个地址用 `|` 分隔 |
| `QSLTD_HOMEPAGE` | 官网首页 |
| `QSLTD_RETRY_TIMES` | 重试次数 |
| `QSLTD_MAX_VERSIONS` | 保留版本目录数 |
| `QSLTD_SERVICES` | 多个服务名用 `|` 分隔；配置后停删服务并请求管理员权限 |

打包后的 `lite.exe` 仍可接 core 的运行时 CLI 参数，例如 `lite.exe --app-name qsm --name "聚合音乐" --manifest https://example.com/version.json`；本地开发经 `python scripts/run_lite.py -- --app-name qsm --name "聚合音乐"` 透传。

## 自定义阶段图标（style/）

窗口头部 42×42 图标位支持按阶段 key 放图片，无需改代码或重新编译：

```text
dist/<版本>/lite/
  lite.exe
  update.json
  style/
    checking.svg        # 检测中
    available.svg       # 发现新版本
    downloading.svg     # 下载中
    verifying.svg       # 校验 / 安装
    done.svg            # 完成
    error.svg           # 失败
    check-timeout.svg   # 检测超时
```

- 源目录为 `lite/style/`，打包时复制到产物目录，`npm run lite:run` 时也复制到 `lite/runtime/style/`；打包脚本只复制根目录图标文件，排除 `presets/` 与 HTML。
- 支持 `.png` 和 `.svg`，同名时 `.png` 优先；每个阶段独立读取，缺哪个阶段就只有那个阶段回退内置自绘图标。
- 图标位固定 42×42：自定义图片按 `Fill` 拉满（自带底色 / 圆角 / 造型，不再叠加内置圆角方块）。
- **SVG**：exe 运行期自动把 `viewBox` 收紧到图形本体，推荐 `viewBox="0 0 42 42"`、本体正方形居中且长边画满到 38 以上（达到 exe 的 90% 阈值就不会二次改写）。
- **PNG**：按位图路径 `Fill` 拉满，推荐 84×84 正方形透明图（2× 高清），四边透明边控制在 4 px 以内，否则留白会被一起放大。
- 构建期脚本 `scripts/normalize_lite_icons.py` 用于产物预规范化（`--dry-run` 预览 / `--in-place` 就地，已画满自动跳过），仅供开发者 / 构建环境，最终用户无需关心。

`lite/style/presets/` 内置六套现成图标，均为 SVG + PNG 双格式、7 个阶段齐全，可用 `python scripts/gen_lite_icon_sets.py` 重新生成：

| 套系 | 目录 | 风格 |
| --- | --- | --- |
| 实心晶彩 | `presets/flat/` | 实心圆角方块 + 白色符号，饱满醒目 |
| 轻盈线稿 | `presets/line/` | 浅色圆角方块 + 语义色线性符号，干净清爽 |
| 环形状态 | `presets/ring/` | 浅色圆角方块 + 语义色圆环 + 中心符号，带进度感 |
| 经典彩圆 | `presets/classic/` | 纯色正圆 + 白色符号，明黄 / 天蓝 / 青绿配色 |
| 彩环徽章 | `presets/halo/` | 纯色正圆 + 白色细环 + 缩小符号，徽章感 |
| 多彩方寸 | `presets/tile/` | 圆角方块 + 多彩配色 + 白色符号 |

挑一套把目录下 7 个文件复制到 `lite/style/` 根目录覆盖同名文件，再正常打包即可随包分发；先看 `lite/style/presets/index.html` 总览页对比效果。注意 `style/` 换的是运行窗口里的阶段图标，资源管理器里 `lite.exe` 的文件图标由 `lite/version.rc` 的 `assets/icon.ico` 决定，二者互不影响。

## 演示阶段与截图

`--demo` 走假数据逐屏演示，不碰网络；演示数据逐字取自 lite 设计稿（v2.8.0 / 24.7 MB / 62% / NET_1042 等）。阶段编号 0–7 顺序固定：

| 编号 | 阶段 key | 画面 |
| --- | --- | --- |
| 0 | `checking` | 检测中 |
| 1 | `available` | 发现新版本 |
| 2 | `downloading` | 下载中 |
| 3 | `verifying` | 校验 / 安装中 |
| 4 | `done` | 完成 |
| 5 | `error` | 失败 |
| 6 | `check-timeout` | 检测超时 |
| 7 | `paused` | 下载已暂停 |

用 `npm run lite:demo:list` 列出全部阶段；`--screenshot <路径>` 时自动隐藏底部演示功能栏，保持 440×380 弹窗原尺寸。`--log-preview` 启动即弹出阶段详情（验证长列表滚动），`--update-preview` 启动即弹出「更新详情」。

## 与 qsm:release 对照

| 项目 | `npm run qsm:release` | `npm run lite:release` |
| --- | --- | --- |
| 底层脚本 | `scripts/build.py --target launcher` | `scripts/build_lite.py` |
| 目标产物 | 完整启动器 `launcherclient.exe` | lite 启动下载器 `lite.exe` |
| 产物路径 | `dist/<版本>/` | 无服务 `dist/<版本>/lite/`；带服务 `dist/<版本>/lite-service/` |
| 配置文件 | 由 core 首次运行生成，或随主配置分发 | 脚本从 `lite/config/update.json` 生成并随包分发 |
| 服务 | `--service QsmServer` | 默认 `services: []`，可传 `--service` 配置，支持多服务 |
| 提权 | 服务场景可能触发 UAC | 默认不提权；配置服务后按 core 规则请求管理员权限 |
| 必要库 / 插件 | 按 core 默认与服务端清单决定 | 固定关闭（`required_libs_enabled: false`） |
| 检测失败策略 | 沿用原配置 / 默认值 | 固定 `fail_open: true` |

一句话：`lite:release` 默认是无服务精简版；`lite:release:service` 在保持 lite 产物形态的同时启用与 `qsm:release` 相同的服务处理能力，参数和版本口径对齐，但产物目录独立。

## 注意事项

### 排障决策树

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 目标应用带服务却更新失败 | 随包 `update.json.services` | 服务进程占住安装目录；用 `lite:release:service` 或 `--service` 配置服务名，让 core 停删服务 |
| 窗口启动后看不到 | lite 启动即隐藏窗口的设定 | 有更新才弹窗；300 ms 内先显示检测中屏；仍未出现按 `Ctrl+Alt+U` 唤起，或检查 20 s 看门狗是否切到检测超时态 |
| 自定义图标没生效 | `style/` 下的文件名与阶段 key、png/svg 同名优先级 | 按阶段 key 命名（如 `downloading.svg`）；同名时 png 优先；SVG 检查 viewBox，PNG 用 84×84 且透明边 ≤ 4 px |
| 打包后图标是通用默认 | 是否直接跑了 `target/<profile>/lite.exe` | 那是 core 生成的通用模板，不是 lite 专用；用 `npm run lite:run` 或正式打包让脚本写入 `update.json` |
| 换文件图标没变化 | 改的是 `style/` 还是 `assets/icon.ico` | 窗口阶段图标看 `style/`；资源管理器文件图标看 `assets/icon.ico` 且需重新构建 |
| 下载暂停后进度丢失 | `.part` 断点文件与 `downloads/` | 分卷 `.part` 保留断点，恢复后从断点续传；清理 `downloads/` 会丢失断点 |

### FAQ

<div class="faq">
  <div class="faq-item">
    <h4>lite 会自动生成 update.json 吗？</h4>
    <p>正式打包时 <code>build_lite.py</code> 会生成随包 <code>update.json</code>；本地正式运行 <code>npm run lite:run</code> 时 <code>run_lite.py</code> 把 <code>lite/config/update.json</code> 写到 <code>lite/runtime/update.json</code>；demo 模式不生成配置。直接运行裸 exe 生成的通用模板不推荐。</p>
  </div>
  <div class="faq-item">
    <h4>能改产物 exe 名吗？</h4>
    <p>脚本固定输出 <code>lite.exe</code>，分发时可自行改名。core 读取配置依赖 exe 所在目录，与文件名无关。</p>
  </div>
  <div class="faq-item">
    <h4>lite 和 launcherclient 能共用一份 update.json 吗？</h4>
    <p>不建议混用。lite 默认固定 <code>required_libs_enabled: false</code>、<code>fail_open: true</code>，且服务配置必须由 <code>build_lite.py --service</code> 显式决定；不要把其他包的 <code>update.json</code> 拷进 lite 目录。</p>
  </div>
</div>

配置细节见[配置项](/projects/launcher/reference/01-configuration.html)，构建与发版见[构建与发版](/projects/launcher/deploy/01-build-and-release.html)，架构与调用链见[架构与构建单元](/projects/launcher/dev/01-architecture.html)。
