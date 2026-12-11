---
layout: DocLayout
sidebar: false
title: '制作安装包'
tagline: '图形化配置台出包：版本/GUID、多项目、附加来源、后台打包'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
stack: 'Rust + Wind UI + Inno Setup 6.7.3'
---

[← 返回 inno-kit](/projects/innokit/)

## 介绍

inno-kit 的唯一构建单元是 `gui-rust/` 下的 Rust 配置台（crate `inno-build-gui`）。它读取 `release/inno/build.json`，调用随包携带的 Inno Setup 编译器 ISCC.exe 产出安装包；主脚本 `Main.iss` 是模板、永不修改，每次打包生成临时脚本编译、结束自动清理。

## 核心特性

- **图形化配置台**：顶部项目栏 → 左侧表单（版本 / GUID、应用信息、编译开关）+ 附加来源列表 → 右侧配置摘要与打包操作 → 底部实时日志与进度条；release 版无控制台窗口
- **多项目管理**：`release/inno/profiles/` 下每项目一个 JSON + `active.txt` 记录激活项，支持切换 / 另存为 / 重命名 / 删除
- **版本与 GUID 操作**：主 / 次 / 修订号 +1、生成新 GUID；换 GUID 等于发布全新应用（与旧版共存），不是升级覆盖
- **后台线程打包**：ISCC 在子进程编译（`CREATE_NO_WINDOW` 不弹黑框），进度条按编译阶段推进，成功满格变绿、失败标红停在失败阶段；超时上限 300 秒
- **配置不被污染**：每次打包生成临时脚本编译、结束自动清理；**只有编译成功才写回 build.json 与当前项目**，失败 / 超时保持原值
- **编译器路径自动探测**：显式填写 → 随包 `release/Inno Setup/ISCC.exe` → `ISCC_PATH` 环境变量 → 常见安装目录 → `PATH`
- **产物按版本命名**：`<name>_<version>.exe`，便携版自动加 `_Portable` 后缀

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

完整字段说明见[配置项](/projects/innokit/reference/01-configuration.html)。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>升级版本时要同步改什么？</h4>
    <p>递增 <code>version</code> 不会自动改 <code>sourceMain</code> 里的版本号（如 <code>dist\1.1.4\</code>），升级时记得同步修改，否则会打到旧客户端。更换 GUID 等于新应用、与旧版共存。</p>
  </div>
  <div class="faq-item">
    <h4>附加来源有哪些限制？</h4>
    <p>主程序只由 <code>sourceMain</code> 指定；<code>extraSources</code> 的 <code>path</code> 不支持通配符，非法目标目录（如 <code>..\evil</code>）会被拒绝。目录按内容复制而非目录本身。</p>
  </div>
</div>
