---
title: 'launcherclient 桌面客户端'
tagline: '启动 + 联网升级的 Windows 客户端：自更新、必要库检测与离线放行'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + Tokio'
---

[← 返回 通用启动器](/projects/launcher/)

## 介绍

launcherclient 是通用启动器的 Windows 桌面客户端，由两个 crate 组成：

- **`qsltd-updater-core`（src-core）**：与界面无关的共享核心，承载配置读取、清单拉取、下载、校验、解压安装、版本清理、必要库检测、服务处理、单实例与提权等全部后端逻辑，UI 编排统一收敛在 `flow` 模块，阶段进度经 `PhaseHandle` 快照推给界面。
- **`launcherclient-windui`（src-windui）**：wind-ui-rust 原生 UI 壳（tiny-skia 自绘 + Win32/DirectWrite），产出可执行文件 `launcherclient.exe`。项目已完全弃用 egui/eframe 与 Tauri 方案。

客户端把「检测 → 下载 → 校验 → 解压安装 → 必要库补齐 → 启动」做成一条无人值守链路：联网时自动检查并应用更新，断网时按配置退化为纯启动器直接拉起本机已装程序。

## 核心特性

- **多镜像并发与故障转移**：`manifest_url` 可配多个地址，并发请求取最先成功返回的清单；全部失败才报错。运行时「切换镜像源」把选中地址提到首位，其余保留用于故障转移
- **快速启动探测**：启动时先用短超时 Client（连接 0.4 秒 / 总 1 秒）并发探测所有镜像；判定硬断网（DNS 失败 / 拒绝 / 无路由）时直接采用 5 分钟 TTL 内的清单缓存秒开，探测超时则回退完整检测
- **断点续传与并发下载**：分卷以 `.part` 文件保留，暂停后可从断点继续；分卷默认 3 路并发（可配 1~8），CDN 单连接限速时明显提速
- **自动重试**：下载 / 解压校验同一环节失败默认自动重试（含首次共 3 次，可配至 10 次），重试屏显示第几次与当前镜像；重试用尽后提供「前往官网」入口
- **完整性校验**：默认要求清单提供 SHA256（整包，或分卷逐项 `part_sha256`），校验不通过直接拒绝安装；`require_sha256: false` 或 `--allow-missing-sha256` 仅限可信内网放行
- **版本目录隔离与回滚**：每个版本装进 `app_<version>` 独立目录，旧版本目录即回滚资产（默认保留 2 份，含当前版本），当前版本目录永不被清理；启动时顺带清理上次删除失败的残留
- **强制更新**：由服务端清单 `min_version` / `force_update` 驱动，命中后界面阻断，只能更新或退出，用于安全补丁推送
- **必要库检测与一键补齐**：内置 WebView2 / VC++ / Python / Node.js / Go / Git / .NET 七个组件的只读探测（注册表或版本命令）与静默安装；安装包三级取包（独立分发包 → 随主更新包 `_prereq/` 目录 → 清单 URL），全部先 SHA256 校验再执行；静默参数写死在代码中，绝不执行清单下发的任何命令
- **离线放行**：`fail_open` 开启且本地存在有效安装时，检查失败不弹任何窗口，直接静默拉起本机程序
- **单实例互斥**：以独占文件句柄（`updater.lock`）保证同一应用只有一个更新器在跑，重复启动自动退出；最多等 5 秒给提权交接留窗口
- **按需提权**：常规操作都在当前用户目录进行，不请求 UAC；仅配置了需卸载的 Windows 服务或必要库需要管理员时，才以 `runas` 副本重启并锚定原数据目录
- **托盘与后台模式**：下载中可「切到后台」，主窗隐藏，右下角出现 284×118 状态浮窗，可再收成 284×34 胶囊；快捷键 `Ctrl+Alt+F` 展开 / `Ctrl+Alt+C` 收起；更新完成后托盘元素自动消失、主窗回到前台
- **双界面模板**：主模板 F（环形进度 + 步骤条）/ 副模板 H（极简单行状态），双击直启自动用 F、被其他应用带参调用自动用 H，可用 `--template` 或配置强制指定

### 界面与状态屏

主窗口 710×320，四段布局：深色状态横幅 / 左右分栏（左侧说明与变更内容，右侧版本、大小、耗时等键值信息）/ 底部按钮栏 / 顶部 3px 通栏进度条。UI 按阶段快照（`stage_key`）渲染对应状态屏：

| 状态屏 | 你会看到 | 可做的操作 |
| --- | --- | --- |
| 检测中 | 扫光进度条、检查详情 | 取消、查看日志 |
| 发现新版本 / 可选更新 | 新版本号、包体积、更新内容；可选更新带可跳过标记 | 立即更新、查看详情 / 启动应用 |
| 下载中 / 已暂停 | 百分比、已下 / 总量、速度 | 暂停（保留断点）/ 继续、切到后台 |
| 校验中 / 解压安装中 | 校验进度、安装步骤状态 | 查看日志（安装阶段关窗被拦截） |
| 更新完成 | 全绿状态、版本号、必要库结果 | 启动应用、确认手动安装库 |
| 已是最新 | 中性横幅、当前版本 | 开始启动、检查更新 |
| 错误 | 失败阶段、错误详情、断点进度 | 重试、查看日志、（条件）前往官网 |
| 重试中 | 第 n/总 次、当前镜像源 | 停止重试、切换镜像源 |
| 强制更新 | 安全说明，不提供跳过 | 立即更新、（条件）退出程序 |

必要库环节另有独立文案屏：预检 / 下载 / 安装 / 复查 / 失败 / 手动安装清单。

<Tip>安装进行中主按钮禁用，点关闭、按 Esc 或 Alt+F4 都会弹出确认遮罩，防止安装到一半中断。</Tip>

## 使用场景

- **终端用户日常升级**：双击图标即完成检查、下载、校验、安装、补库、启动全流程，无需关心 VC++、WebView2 等运行库。典型链路：检测到新版本 → 点「立即更新」→ 下载中可暂停保留断点或切到后台由托盘胶囊继续 → 校验通过自动安装 → 点「立即重启」拉起程序；失败自动回滚并提示重试或切换镜像源
- **分发方程序发布通道**：配合 [pkgtool 打包工具](/projects/launcher/pkgtool.html) 产出分卷包 + 清单，上传 CDN 后客户端即可检测升级
- **断网应急**：`fail_open` 开启、本地版本有效（非 0.0.0）且安装目录真实存在三个条件同时满足时，断网双击不弹任何窗口直接静默拉起本机程序，必要库检测同样跳过；若本地没有可用安装则落到「更新检查失败」错误屏，列出失败的镜像与原因，联网后点「重试」即可
- **安全补丁强推**：服务端标记 `force_update` 后阻断跳过入口，确保 CVE 级补丁送达
- **客户端集成检测**：其他程序用 `--check-only` 做无窗口更新探测，按退出码分支处理

## 快速上手

### 终端用户使用

1. **双击启动器**：自动完成启动清理、读取本地版本，并并发探测所有更新源地址，硬断网立即判定、命中 5 分钟内缓存可秒开
2. **按界面提示操作**：发现新版本点「立即更新」；已是最新则直接点「开始启动」拉起目标程序
3. **等待自动完成**：下载 → SHA256 校验 → 解压安装 → 必要库补齐 → 自动拉起程序，全程无需干预

单实例应用：重复双击不会产生多个窗口；已有实例运行时新启动自动退出。

### 构建运行

要求 Windows x64、Rust 工具链（edition 2024，`rust-version = 1.99.1`）。`src-windui` 以本地路径依赖引用 wind-ui-rust（见依赖表），需先按清单注释把仓库 clone 到对应路径。

```powershell
# 仓库根目录：构建整个 workspace（core + 客户端）
cargo build --release

# 只构建 / 运行客户端
cargo build -p launcherclient-windui --release
cargo run -p launcherclient-windui

# 正式发版：python 脚本统一同步版本号并构建，产物复制到 dist/<版本号>/
python scripts/build.py --target launcher

# 单元测试（纯逻辑，无系统副作用）；真实服务冒烟需管理员权限显式开启
cargo test -p qsltd-updater-core
cargo test -p qsltd-updater-core --features integration
```

### 命令行用法

```
launcherclient.exe [--app-name <名称>] [--name <标题>] [--launch <目标程序>]
                   [--manifest <清单地址>] [--current-version <版本>]
                   [--template <F|H>] [--check-only] [--allow-missing-sha256]
```

| 参数 | 说明 | 默认 |
| --- | --- | --- |
| `--app-name` | 应用名，决定配置 / 下载 / 安装目录与拉取的清单 | update.json 的 `app_name`，再回落内置默认 `qsm` |
| `--name` | 启动器标题（标题栏与系统窗口标题），最长 64 字符 | update.json 的 `name`，再回落编译期烘焙标题 |
| `--launch` | 更新完成后拉起的目标程序，相对路径按安装目录解析 | 自动定位安装目录中的主程序 |
| `--manifest` | 服务器 version.json 地址，覆盖 update.json | 内置默认地址 |
| `--current-version` | 强制指定当前版本，覆盖本地 app.json 探测 | 自动探测 |
| `--template` | 强制界面模板 F / H（大小写不敏感） | 自动判定 |
| `--check-only` | 纯检测：不建窗、不下载、不拉起，按退出码结束 | 关闭 |
| `--allow-missing-sha256` | 放行「清单没给 SHA256」的包，只能关校验不能开 | 关闭 |

`--check-only` 退出码：`0` 无更新 / `1` 检测失败 / `2` 有更新（可跳过）/ `3` 必须更新（首次安装、命中 `min_version` 门槛或 `force_update`）。

开发期还支持 windui 的预览参数：`--preview --stage <0-16>` 离线渲染各状态屏、`--screenshot <路径>` 截图。

## 配置

### update.json

配置随启动器分发在 **exe 同目录**（其次查找当前工作目录），flat JSON，所有字段可省略、缺省回落内置默认。优先级：**命令行参数 > update.json > 内置默认值**。首次运行若不存在会自动生成带 `_说明` 字段的默认模板。

| 配置项 | 默认值 | 说明 |
| --- | --- | --- |
| `app_name` | `qsm` | 应用名，决定下载 / 安装 / 日志与版本记录目录（`%APPDATA%\<app_name>`） |
| `manifest_url` | 内置两个地址 | 更新清单地址，单个字符串或数组；并发请求取最先成功者 |
| `name` | 「启动器」 | 窗口标题栏显示名，留空用编译期烘焙标题 |
| `launch` | 自动定位 | 更新完成后拉起的目标程序 |
| `current_version` | 自动探测 | 强制指定当前版本（备用，一般从本地 app.json 读） |
| `fail_open` | `false` | 检查失败时是否静默拉起本地已装程序（仅本地安装有效时生效） |
| `homepage` | 内置默认 | 全部地址失败后「前往官网」按钮的链接 |
| `retry_times` | `3` | 同一环节自动重试次数（含首次），0 按 1 处理，上限 10 |
| `parts_concurrency` | `3` | 分卷并发下载数，允许 1~8 |
| `require_sha256` | `true` | 是否强制要求清单提供校验值 |
| `required_libs_enabled` | `true` | 必要库补齐总开关，关闭后清单下发也不检测不安装 |
| `launcher_template` | 自动判定 | 界面模板 F / H，非法值回落 F |
| `max_extract_total_mb` | `8192` | 解压产物总量上限（防 zip bomb），允许 64~1048576 |
| `max_extract_entry_mb` | `512` | 单文件解压上限，允许 1~65536，不超总量 |
| `max_versions` | `2` | 保留的版本目录数（含当前版本，旧目录即回滚资产） |
| `services` | 不处理 | 更新前需停止并卸载的 Windows 服务名列表 |

```json
{
  "app_name": "qsm",
  "name": "",
  "manifest_url": [
    "https://cdn.example.com/update/qsm/version_2.json",
    "https://origin.example.com/update/qsm/version.json"
  ],
  "fail_open": true,
  "homepage": "https://qsm.us.ci",
  "launch": "qsm.exe",
  "retry_times": 5,
  "parts_concurrency": 3,
  "require_sha256": true,
  "required_libs_enabled": true,
  "max_extract_entry_mb": 512,
  "max_extract_total_mb": 8192,
  "max_versions": 3,
  "services": ["QsmServer"]
}
```

### 构建期默认值覆盖

`src-core/build.rs` 读取 `QSLTD_*` 环境变量（`QSLTD_APP_NAME` / `QSLTD_NAME` / `QSLTD_MANIFEST_URLS` / `QSLTD_HOMEPAGE` / `QSLTD_LAUNCHER_TEMPLATE` / `QSLTD_RETRY_TIMES` / `QSLTD_MAX_VERSIONS` / `QSLTD_SERVICES`）把产品线参数烘焙进 exe；未传的项回落代码内置默认。推荐经 `python scripts/build.py --target launcher --app-name <名称> …` 传入。

### 数据目录

运行数据集中在平台配置目录（Windows 为 `%APPDATA%\<app_name>`，不可用时依次退到 `%LOCALAPPDATA%`、`%PROGRAMDATA%\QsLtdService`、当前目录）：

<div class="info-grid">
  <div class="info-item">
    <div class="label">app.json</div>
    <div class="value">本地版本记录（UTC 秒级时间戳）；损坏或安装目录不存在时按 0.0.0 触发首次安装</div>
  </div>
  <div class="info-item">
    <div class="label">app\app_&lt;版本&gt;</div>
    <div class="value">各版本独立安装目录，旧目录作为回滚资产保留</div>
  </div>
  <div class="info-item">
    <div class="label">downloads\</div>
    <div class="value">下载缓存（完整包与分卷目录），安装成功后自动清理</div>
  </div>
  <div class="info-item">
    <div class="label">logs\updater.log</div>
    <div class="value">诊断日志，release GUI 进程唯一的事后追溯通道，轮转保留</div>
  </div>
</div>

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/launcher/deps.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么本地编译报找不到 windui？</h4>
    <p><code>windui</code> 是绑定本机盘符的路径依赖，且托盘显隐 API 只在 fork 的 <code>feat/tray-set-visible</code> 分支上（official 仓库无此 API）。换机时先按 <code>src-windui/Cargo.toml</code> 注释把该分支 clone 到清单声明路径，或把 path 依赖改成 git 依赖。</p>
  </div>
  <div class="faq-item">
    <h4>必要库的静默参数能被服务端改吗？</h4>
    <p>不能。清单只提供包地址与校验值（<code>id / url / sha256 / min_version / name / package</code>），探测口径、静默安装参数、落地文件名全部内置在客户端代码里——被改写的清单不构成任意命令执行入口。</p>
  </div>
  <div class="faq-item">
    <h4>「取消 / 停止重试」会回滚吗？</h4>
    <p>不会，这几枚按钮当前是关窗退出语义；已下载分片保留，下次启动断点续传。安装阶段关窗会被拦截并弹确认，防止装到一半中断。</p>
  </div>
  <div class="faq-item">
    <h4>校验失败拒绝安装怎么办？</h4>
    <p>整包与分卷双重校验不通过即视为包损坏或被篡改。可信内网可由分发方把 <code>require_sha256</code> 设为 false 持久放行，或用 <code>--allow-missing-sha256</code> 临时放行；公网环境不建议。</p>
  </div>
  <div class="faq-item">
    <h4>界面文案能切换语言吗？</h4>
    <p>当前版本界面文案内置于程序，暂未提供语言切换；文案外置在后续规划中。</p>
  </div>
</div>

<p class="tip">⚠️ 更新源地址与校验策略决定程序从哪台服务器下载：请只信任官方分发的 update.json；fail_open 与 require_sha256 两个放行开关都只在可信环境使用。</p>
