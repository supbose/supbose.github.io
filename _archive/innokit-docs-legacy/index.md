---
layout: DocLayout
sidebar: false
title: 'Inno Setup 打包工具 (inno-kit)'
tagline: '图形化 Windows 安装包制作工具，配置集中、打包一键完成'
tags: [工具, Windows, 安装器]
icon: /icons/innokit.svg
iconBg: 'linear-gradient(135deg, rgba(255,166,87,0.22), rgba(255,166,87,0.06))'
github: https://cnb.cool/supbose/rust/wind-ui/inno-setup-rust
download: https://cnb.cool/supbose/rust/wind-ui/inno-setup-rust
website: https://37o3u85x3zk0c8z1k2a.traesite.cn/
version: v1.1.6
platform: Windows x64
type: 开发者工具
stack: 'Rust + Wind UI'
---

## 介绍

inno-kit（仓库内项目名 `inno-build-lite`）是基于 **Inno Setup 6.7.3（Unicode）** 的 Windows 安装包制作模板，唯一构建单元是 `gui-rust/` 下的 **Rust 配置台**（crate `inno-build-gui`，windui 桌面 GUI）。设计理念是「配置集中，模板不动」：所有可配置项集中在 `release/inno/build.json`，主安装脚本 `Main.iss` 是模板文件、永不修改。

发布目录 `release/` 自包含：配置台 exe + 配置模板 + 随包 Inno Setup 编译器（最小集约 12 MB）+ 产物目录，拷走即用，目标机器无需 Python / Node，也无需另装 Inno Setup。

## 核心特性

- **图形化配置台**：顶部项目栏 → 左侧表单（版本 / GUID、应用信息、编译开关）+ 附加来源列表 → 右侧配置摘要与打包操作 → 底部实时日志与进度条；release 版无控制台窗口，启动错误走原生 MessageBox
- **多项目管理**：`release/inno/profiles/` 下每项目一个 JSON + `active.txt` 记录激活项，支持切换 / 另存为 / 重命名 / 删除，切换前未保存修改会提示
- **版本与 GUID 操作**：主 / 次 / 修订号 +1、生成新 GUID；换 GUID 等于发布全新应用（与旧版共存），不是升级覆盖
- **后台线程打包**：ISCC 在子进程编译（`CREATE_NO_WINDOW` 不弹黑框），进度条按编译阶段推进（预处理 8% → 编译 [Code] 35% → 生成安装文件 55% → 写入 / 压缩文件 70% → 版本信息 94% → 完成 100%），成功满格变绿、失败标红停在失败阶段；超时上限 300 秒
- **配置不被污染**：每次打包生成临时脚本 `Main.temp.<pid>.<随机>.iss` 编译、结束自动清理；**只有编译成功才写回 `build.json` 与当前项目**，失败 / 超时保持原值
- **编译器路径自动探测**：显式填写 → 随包 `release/Inno Setup/ISCC.exe` → `ISCC_PATH` 环境变量 → 常见安装目录 → `PATH`
- **产物按版本命名**：`<name>_<version>.exe`，便携版自动加 `_Portable` 后缀；支持一键打开 `release/dist/`

## 使用场景

- 把 Windows 客户端 exe 打成标准安装包，供终端用户安装（默认 x64、装到 `{localappdata}` 每用户目录）
- 同一套模板为多个产品 / 多个版本出包，配置经 profiles 彼此独立
- 制作便携版（不写卸载注册表、最低权限、解压即用）与常规安装版
- 安装包需附带 dll、配置、文档等额外文件（`extraSources`）

## 快速上手

### 直接出包（无需构建）

1. 确认 `release/Inno Setup/ISCC.exe` 存在（随包携带，正常情况下无需处理）
2. 双击 `release/inno-build-gui.exe` 打开配置台
3. 填写应用名称 / 中文名、版本号、发布者与 GUID，确认 `sourceMain` 指向要打包的客户端 exe
4. 如需携带其他文件，在「附加来源」里添加文件 / 目录（`path` / `dest` / `recursive`）
5. 点「开始打包」（或「修订号 +1 并打包」「新 GUID 并打包」），产物输出到 `release/dist/`

排查安装问题时给产物加日志参数：

```bat
launcherclient_1.1.6.exe /LOG=install-debug.log
```

### 重新构建配置台

改了 `gui-rust/` 源码后需要 Rust 工具链（cargo 在 PATH 中）：

```bash
# 推荐：release 构建并复制到 release/，同时校验 release/inno/ 资源齐全
py -3 scripts/build_gui_rust.py
py -3 scripts/build_gui_rust.py --debug   # debug 构建（带控制台，便于调试）

# 或直接 cargo（在 gui-rust/ 目录内）
cd gui-rust
cargo run            # debug：带控制台窗口
cargo build --release # 产物在 gui-rust/target/release/inno-build-gui.exe
```

::: warning 旧版 Python 工具不可用
`scripts/build.py` 与 `scripts/build_gui.py` 的配置路径仍写死为项目根（`ROOT/build.json`），而当前配置已迁移到 `release/inno/`，这两个脚本及 `package.json` 里对应的 `npm run build*` 命令**无法直接使用**；日常打包请用 Rust 配置台。
:::

## 配置

### build.json（唯一数据源，位于 `release/inno/`）

```json
{
  "version": "1.1.8",
  "guid": "{85D77D5C-5A80-4523-843A-5A434100DFB8}",
  "app": {
    "name": "launcherclient",
    "nameZh": "音乐聚合",
    "exeName": "qsmlauncherclient.exe",
    "publisher": "supbose",
    "publisherUrl": "https://qsw.us.ci/",
    "copyrightYear": "2026",
    "iconFile": ".\\resource\\icon.ico",
    "licenseUrl": "https://qsw.us.ci/license",
    "clientExeName": "qsmlauncherclient.exe",
    "sourceMain": "E:\\...\\qsmlauncherclient.exe"
  },
  "switches": {
    "x64Build": true,
    "UninstallBefore": true,
    "Windows7SP1AndNewer": false,
    "RegisteAssociations": false,
    "PortableBuild": false,
    "OnlyInstallNewVersion": false
  },
  "extraSources": [],
  "compilerPath": ""
}
```

| 字段组 | 说明 |
| --- | --- |
| `version` / `guid` | 产品版本 `x.y.z`（决定产物文件名与安装信息）；AppId，换 GUID = 新应用 |
| `app.name` / `nameZh` / `exeName` | 英文标识（安装目录名 `{localappdata}\<name>`、产物前缀）/ 中文显示名 / 安装后的主程序文件名 |
| `app.clientExeName` | 安装前检测并结束的同名进程 |
| `app.sourceMain` | 要打包的主程序 exe 本机绝对路径；**递增 version 不会自动改它**，升级时需同步修改 |
| `switches.x64Build` | `true` 仅构建 64 位包；关闭走 x86 旧版检测路径 |
| `switches.UninstallBefore` | 安装前清理旧版本目录与卸载注册表项 |
| `switches.Windows7SP1AndNewer` | 预留开关，模板当前未使用 |
| `switches.RegisteAssociations` | 文件关联：显示「设为默认」选项 |
| `switches.PortableBuild` | 便携版：不写卸载注册、产物名带 `_Portable` |
| `switches.OnlyInstallNewVersion` | 检测到已装更高版本时阻止安装 |
| `extraSources[]` | 主程序之外追加的文件 / 目录：`path`（必填，不支持通配符）/ `dest`（相对 `{app}` 子目录）/ `recursive`（仅目录，默认 `true`）；目录按内容复制 |
| `compilerPath` | 指定 ISCC.exe，留空自动探测；随项目保存 / 切换 |

### 其它

- **配置台根目录**：默认为 exe 同级的 `inno/` 子目录（发布布局自包含）；`INNO_ROOT` 环境变量可显式覆盖，仅用于测试 / 特殊部署
- **产物目录**：exe 同级的 `dist/`（即 `release/dist/`）

## 第三方依赖

完整清单（库 | 版本 | 协议 | 用途）见 [第三方依赖页](/projects/innokit/deps.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>升级版本时要同步改什么？</h4>
    <p>递增 <code>version</code> 不会自动改 <code>sourceMain</code> 里的版本号（如 <code>dist\1.1.4\</code>），升级时记得同步修改，否则会打到旧客户端。更换 GUID 等于新应用、与旧版共存，不是升级覆盖。</p>
  </div>
  <div class="faq-item">
    <h4>附加来源有哪些限制？</h4>
    <p>主程序只由 <code>sourceMain</code> 指定；<code>extraSources</code> 的 <code>path</code> 不支持通配符，非法目标目录（如 <code>..\evil</code>）会被拒绝。目录按 <code>Source: "&lt;目录&gt;\*"</code> 复制内容而非目录本身。</p>
  </div>
  <div class="faq-item">
    <h4>打包失败配置会变吗？</h4>
    <p>不会。临时脚本编译失败或超时（300 秒）时 <code>build.json</code> 保持原值，只有编译成功才写回；「保存配置」（Ctrl+S）则先校验版本号 / GUID 合法性再落盘，非法值拒绝保存。</p>
  </div>
  <div class="faq-item">
    <h4>如何调试安装问题？</h4>
    <p>运行安装包时加 <code>/LOG=install-debug.log</code> 参数生成详细安装日志。安装器运行时行为（进程检测、旧版清理、卸载界面）需在测试机实测，静态编译无法验证。</p>
  </div>
</div>

<p class="tip">💡 配置台以 GUI 子系统启动（release 无控制台窗口）；ISCC 子进程用 <code>CREATE_NO_WINDOW</code> 创建，日志仍经管道实时回显到底部日志区。</p>
