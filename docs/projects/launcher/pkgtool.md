---
title: 'src-pkgtool 打包工具'
tagline: '图形化更新包制作：分卷 zip + SHA256 + 版本清单，多项目管理'
parent: '/projects/launcher/'
icon: /icons/launcher.svg
stack: 'Rust + Wind UI + SQLite'
---

[← 返回 通用启动器](/projects/launcher/)

## 介绍

pkgtool（crate 名 `qsltd-pkgtool`，可执行文件 `pkgtool.exe`，窗口标题「QsLtd 更新包打包工具」）是面向**分发方**的图形化打包工具，为 [launcherclient 客户端](/projects/launcher/client.html) 制作消费的更新包：分卷 zip、SHA256 校验值与 version.json 版本清单一键生成。它是旧版 Python 脚本 `versionTools.py` 的纯 Rust GUI 重实现。

本 crate 刻意**不进 workspace**（根 Cargo.toml `exclude`）：workspace 的 release profile 全局唯一、成员无法覆盖，纳入会破坏其规避 windows-sys 编译崩溃的宽松 release 设置（`opt-level = 2`、`lto = false`、`codegen-units = 16`），因此自带独立的 Cargo.lock 与构建配置。

界面共六个 Tab：**打包 / 历史构建 / 日志 / 必要库 / 设置 / 关于**。窗口无边框自绘标题栏、固定 1182×768 居中；打包在后台线程执行，进度与日志经消息通道回传，UI 全程不阻塞。

## 核心特性

- **五阶段打包流水线**：按 展开文件清单 → 压缩打包 → 计算校验值 → 切分分卷 → 生成版本清单 顺序执行，阶段条实时显示进度与细节（如「12 / 300 个文件」）
- **分卷产物**：超过单卷大小（1~2048 MB）自动切成 `{app}_{version}.zip.001/.002…` 并删除完整包；每卷独立 SHA256 写入清单 `part_sha256`
- **多镜像清单**：每个下载前缀生成一份清单（首个 `version.json`，其余 `version_2.json`…），与客户端 `manifest_url` 数组一一对应；旧包与多余清单自动清理
- **必要库配置**：与客户端的必要库检测配套——内置 7 项（WebView2 / VC++ / Python / Node.js / Go / Git / .NET）逐项开关，可填下载地址、SHA256、最低版本；选择本地安装包后自动计算哈希并改为独立分发包 `lib_{app}_{id}_{version}.zip`（同样支持分卷）；自定义库每行 `id | 显示名 | 下载地址`，客户端只提示不代装
- **多项目管理**：配置以命名项目形式存进 SQLite，底部栏可新建 / 切换 / 重命名 / 删除项目，每个项目独立一套配置；停止输入 0.6 秒后逐项自动保存，关窗兜底保存
- **历史构建页**：只读扫描输出目录中的 `{app}_版本.zip*` 产物，提供打开目录、复制清单、清理历史（保留当前 `version.json` 指向的发布包）；构建记录本身不写数据库
- **发布策略**：版本号、更新日志（分号或换行分隔，留空沿用上一版）、最低允许版本（`min_version`）、强制更新开关（`force_update`）、应用商店地址（`store_url`）随打包写入清单，驱动客户端的强制更新与商店入口

## 使用场景

- **发布新版本**：填好文件清单与发布信息，一键产出分卷包 + 多镜像清单，上传 CDN 后客户端即可检测到更新
- **补齐运行库**：在「必要库」页勾选 WebView2 等组件或挂上本地安装包，客户端安装完成时自动检测缺失并静默补齐
- **安全补丁强推**：设置页开启强制更新或填最低版本，发布后客户端进入阻断式强制更新屏
- **多产品分发**：一个工具管多个命名项目，各项目独立配置应用名、文件清单与镜像地址

## 快速上手

### 构建运行

pkgtool 被 workspace 排除，需在其 crate 目录单独构建（同样依赖本地路径的 wind-ui-rust，见依赖表）：

```powershell
# 开发运行
cd src-pkgtool
cargo run

# 发布构建（使用本 crate 自己的宽松 release profile）
cargo build --release

# 或经统一脚本：同步版本号后构建，产物复制到 dist/<版本号>/pkgtool.exe
python scripts/build.py --target pkgtool

# 开发期逐页截图（0=打包 1=历史构建 2=日志 3=必要库 4=设置 5=关于）
pkgtool.exe --page 3 --screenshot prereq.png
```

### 打包一次更新

1. **打包页**：填写应用名（决定产物名 `{app}_{version}.zip`，默认 `qsm`）与输出目录，设定单卷大小；用「＋添加文件 / ＋添加目录」登记要分发的内容（目录路径以 `/*` 结尾表示内容平铺到 zip 根）
2. **设置页**：填写版本号（默认取输出目录上一版 +1）、更新日志、下载前缀（可多个，对应多个 CDN 地址）、最低允许版本、强制更新开关、应用商店地址
3. 点「开始打包」，等待五阶段完成
4. 把分卷与 `version_N.json` 上传到对应 CDN，客户端即可检测到新版本

### 产物清单示例

打包成功后在输出目录生成的 `version.json`，字段与客户端消费契约一致：

```json
{
  "version": "2.1.2",
  "update": true,
  "size_bytes": 96468992,
  "url": "https://cdn.example.com/qsm_2.1.2.zip",
  "parts": ["qsm_2.1.2.zip.001", "qsm_2.1.2.zip.002"],
  "part_sha256": ["<64位hex>", "<64位hex>"],
  "sha256": "<64位hex>",
  "force_update": false,
  "min_version": "2.0.0",
  "store_url": "https://example.com/store",
  "release_date": "2026-12-09T08:00:00.000Z",
  "changelog": ["修复下载超时问题", "新增必要库检测"],
  "required_libs": [
    { "id": "webview2", "sha256": "<64位hex>", "min_version": "100.0.0.0" },
    { "id": "redis", "url": "https://example.test/redis", "name": "Redis" }
  ]
}
```

`force_update` 恒写入；`min_version` / `store_url` 仅非空时写入；选本地安装包的内置库会带 `package` 对象（独立分发包地址按当前镜像前缀生成，含 `zip_sha256` 与分卷信息）。

## 配置

### packtool.db（SQLite）

首次运行在 **exe 同目录**创建 `packtool.db`，建 `projects`（id / name / config_json / 时间戳）与 `meta`（当前选中项目）两张表，并自动生成「默认项目」；检测到旧版单配置文件 `packtool.json` 时自动导入为一个命名项目（原文件保留不删）。数据库不可用时降级为内存配置，界面仍可用（仅本次运行有效）。

### 校验规则

- 版本号：`x.y` ~ `x.y.z.w`（正则 `^\d+(\.\d+){1,3}$`）
- `min_version`：三段 semver（可带 pre/build 后缀），两段会误判强制更新，打包阶段拦下
- SHA256：64 位十六进制；内置库必填，自定义库可留空
- 自定义库 id：小写字母数字下划线、≤64 字符，且不得与内置 id 重名
- 本地安装包哈希不一致时中止打包；单卷大小 0 或超范围按边界夹取

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/launcher/deps.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>为什么 pkgtool 不在 workspace 里？</h4>
    <p>workspace 的 <code>[profile.release]</code> 全局唯一、成员无法覆盖。pkgtool 需要放宽 LTO 与优化级别来规避 rustc 编译 windows-sys（rfd 传递依赖）时偶发的访问越界崩溃，所以独立成另一个构建单元，有自己的 Cargo.lock。</p>
  </div>
  <div class="faq-item">
    <h4>打包期间能切项目吗？</h4>
    <p>不能。打包进行中禁止切换 / 新建 / 删除项目（产物会记到错误的项目名下）；删除项目时至少保留一个，删掉当前项目自动切到剩余第一个。</p>
  </div>
  <div class="faq-item">
    <h4>内置库的下载地址要自己填吗？</h4>
    <p>只有 WebView2 预填了官方地址与实测 SHA256（勾选即用）；其余内置库版本更新频繁，写死哈希会失效，需选本地安装包自动生成哈希或手工填写。</p>
  </div>
  <div class="faq-item">
    <h4>清单里的库能被客户端当命令执行吗？</h4>
    <p>不能。清单只提供包与校验值，静默安装参数固定在客户端代码中；自定义库不下载不执行，只在客户端完成屏列出「前往下载」提示。</p>
  </div>
</div>

<p class="tip">⚠️ 清单里的下载前缀决定用户从哪里下载：发布前核对 <code>version_N.json</code> 中的 URL 指向自己的 CDN；本地安装包哈希不一致会中止打包，不要绕过。</p>
