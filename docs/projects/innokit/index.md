---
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

<ProjectHeader />

## 项目定位

inno-kit 是基于 Inno Setup 6.7.3（Unicode）的 Windows 客户端安装包制作模板。它内置 Inno Setup 编译器，提供 Rust / windui 图形化配置台，让制作安装包变得简单直观、开箱即用。

## 背景与目标

设计理念是「配置集中，模板不动」——所有可配置项集中在 `build.json`，主安装脚本 `Main.iss` 是模板文件、永不修改。

目标是让打包可复现且安全：每次打包生成临时脚本，编译成功后才写回配置，失败或超时保持原值，不会污染原始配置；发布目录自包含，拷走即可用。

## 主要功能

- 应用信息 / 版本 / GUID 配置，支持主版本、次版本、修订号 +1 与生成新 GUID
- 编译开关：x64 构建、安装前清理旧版、文件关联、便携版、仅装新版本等
- 附加来源 extraSources：主程序之外追加文件或目录，可指定目标子目录与是否递归
- 多项目配置：profiles 目录管理多个项目，支持切换 / 另存为 / 重命名 / 删除
- 图形化配置台：左侧表单、右侧配置摘要、底部实时日志与进度条，后台线程打包不卡顿
- 编译器路径自动探测：随包 ISCC.exe → 环境变量 ISCC_PATH → 常见安装目录 → PATH
- 产物按版本命名，便携版自动加 _Portable 后缀；支持打开 dist 与 /LOG 调试安装

## 适用场景

- 把 Windows 客户端 exe 打成标准安装包，供终端用户安装
- 同一套模板为多个产品 / 多个版本出包，配置彼此独立
- 制作便携版（不写卸载注册表、解压即用）与常规安装版
- 需要在安装包中附带 dll、配置、文档等额外文件的场景

## 核心特点

- `build.json` 是唯一数据源，`Main.iss` 永不改写；临时脚本编译后自动清理
- 只有编译成功才写回配置，失败 / 超时保持原值，配置不被污染
- Inno Setup 编译器随包携带（release/Inno Setup/，约 12 MB 最小集），目标机器无需另装
- 打包在后台线程执行，进度条按 ISCC 编译阶段推进，成功变绿、失败标红并停在失败阶段
- release/ 目录自包含：exe + 配置 + 编译器 + 产物，拷走即可使用

## 使用前提

<div class="info-grid">
  <div class="info-item">
    <div class="label">使用方式</div>
    <div class="value">直接运行 release/inno-build-gui.exe，无需 Python / Node 环境</div>
  </div>
  <div class="info-item">
    <div class="label">编译器</div>
    <div class="value">随包携带 Inno Setup 6.7.3 Unicode，确认 release/Inno Setup/ISCC.exe 存在即可</div>
  </div>
  <div class="info-item">
    <div class="label">目标系统</div>
    <div class="value">默认 x64，安装到 {localappdata}（每用户目录）；无其它运行时依赖</div>
  </div>
  <div class="info-item">
    <div class="label">重建配置台</div>
    <div class="value">改了 gui-rust/ 源码后需 Rust 工具链，运行 py -3 scripts/build_gui_rust.py 重新构建</div>
  </div>
</div>

## 基本操作步骤

1. 解压后直接双击 `release/inno-build-gui.exe` 打开配置台
2. 在界面中填写应用名称 / 中文名、版本号、发布者信息与 GUID
3. 设置主程序 exe 路径（sourceMain 字段），确认文件存在
4. 如需携带其他文件（dll、配置、文档），在「附加来源」里添加文件 / 目录
5. 点「开始打包」（或「修订号 +1 并打包」），等待编译完成
6. 产物自动输出到 `release/dist/`，命名为 launcherclient_&lt;version&gt;.exe

<div class="ui-guide">
  <div class="ui-item">
    <strong>项目管理</strong>
    <p>顶部工具栏切换不同项目配置，支持新建、重命名、删除。</p>
  </div>
  <div class="ui-item">
    <strong>表单区</strong>
    <p>左侧填写应用信息、版本、编译开关，实时校验。</p>
  </div>
  <div class="ui-item">
    <strong>日志与进度</strong>
    <p>底部实时显示编译日志和进度条，成功变绿、失败标红。</p>
  </div>
</div>

## 工具使用方法（分发方）

innokit 本体即打包工具：`release/inno-build-gui.exe` 图形配置台，随包携带 Inno Setup 6.7.3 编译器，目标机器无需 Python / Node。

1. 确认 `release/Inno Setup/ISCC.exe` 存在（正常情况下无需处理）
2. 双击 `inno-build-gui.exe` 打开配置台，修改应用信息 / 版本 / GUID，确认 `sourceMain` 指向要打包的客户端 exe
3. 点「开始打包」或「修订号 +1 并打包」，产物生成在 `release/dist/`，命名 `{name}_{version}.exe`（便携版带 `_Portable` 后缀）

关键约定：

- `release/inno/build.json` 是唯一数据源，`Main.iss` 模板永不改写；每次打包生成临时脚本编译，**只有编译成功才写回配置**
- 换 GUID 等于发布全新应用（与旧版共存），不是升级覆盖；递增版本号不会自动更新 `sourceMain` 里的路径，升级时需同步修改
- 附加文件 / 目录通过 `extraSources` 配置（`path` / `dest` / `recursive`，不支持通配符，非法路径会被拒绝）
- 编译器路径探测顺序：显式填写 → 随包 `ISCC.exe` → `ISCC_PATH` 环境变量 → 常见安装目录 → `PATH`
- 排查安装问题：产物加 `/LOG=install-debug.log` 参数运行
- 多项目：配置台支持切换 / 另存为 / 重命名 / 删除项目（`profiles/` 目录）；旧版 Python 脚本因配置路径已迁移不再可用

### 配置模板（build.json）

```json
{
  "version": "1.1.6",
  "guid": "{85D77D5C-5A80-4523-843A-5A434100DFB8}",
  "app": {
    "name": "myapp",
    "nameZh": "我的应用",
    "exeName": "myapp.exe",
    "publisher": "supbose",
    "publisherUrl": "https://example.com/",
    "copyrightYear": "2026",
    "iconFile": ".\\resource\\icon.ico",
    "licenseUrl": "https://example.com/license",
    "clientExeName": "myapp.exe",
    "sourceMain": "E:\\build\\myapp.exe"
  },
  "switches": {
    "x64Build": true,
    "UninstallBefore": true,
    "RegisteAssociations": false,
    "PortableBuild": false,
    "OnlyInstallNewVersion": false
  },
  "extraSources": [
    { "path": "D:\\build\\readme.txt", "dest": "doc", "recursive": false },
    { "path": "D:\\build\\plugins", "dest": "plugins", "recursive": true }
  ],
  "compilerPath": ""
}
```

排查安装问题时给产物加日志参数：

```bat
myapp_1.1.6.exe /LOG=install-debug.log
```

## 典型应用示例

场景一：为「音乐聚合」客户端出包——把 nameZh 设为「音乐聚合」、version 设为 1.1.6、sourceMain 指向 qsmlauncherclient.exe，勾选「安装前清理旧版」，点「开始打包」得到 launcherclient_1.1.6.exe，升级安装时自动清理旧目录。

场景二：制作便携版——在编译开关中勾选「便携版」，产物名自动加 _Portable 后缀，不写卸载注册表、解压即用。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>升级版本时要同步改什么？</h4>
    <p>递增 version 不会自动改 sourceMain 里的版本号（如 dist\1.1.4\），升级时记得同步修改，否则会打到旧客户端。更换 GUID 等于新应用、与旧版共存，不是升级覆盖。</p>
  </div>
  <div class="faq-item">
    <h4>附加来源有哪些限制？</h4>
    <p>主程序只由 sourceMain 指定；extraSources 的路径不支持通配符，非法目标目录（如 ..\evil）会被拒绝。目录按内容复制，recursive 控制是否含子目录。</p>
  </div>
  <div class="faq-item">
    <h4>如何调试安装问题？</h4>
    <p>运行安装包时加 <code>/LOG=install-debug.log</code> 参数生成详细安装日志。安装器运行时行为（进程检测、旧版清理、卸载界面）需在测试机实测，静态编译无法验证。</p>
  </div>
  <div class="faq-item">
    <h4>旧版 Python 工具还能用吗？</h4>
    <p>scripts/build.py 与 build_gui.py 的路径仍写死为项目根，当前配置已迁移到 release/inno/，因此无法直接使用；日常打包请用 Rust 配置台。</p>
  </div>
</div>
