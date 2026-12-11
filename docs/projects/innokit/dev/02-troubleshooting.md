---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '版本同步、附加来源、打包失败与安装排障'
parent: '/projects/innokit/'
icon: /icons/innokit.svg
stack: 'Rust + Wind UI + Inno Setup 6.7.3'
---

[← 返回 inno-kit](/projects/innokit/)

## 介绍

本文按症状汇总 inno-kit 的常见问题，覆盖打包配置、编译过程与安装后行为。核心排障手段：看配置台底部日志、装包加 `/LOG`、核对 `sourceMain` 与 GUID。

## 核心特性

- 打包期问题看配置台日志与进度条停在哪个阶段。
- 安装期问题在测试机用 `/LOG` 抓安装日志，静态编译无法验证运行时行为。

## 注意事项

### 排障表

| 现象 | 先检查 | 处理办法 |
| --- | --- | --- |
| 装的是旧客户端 | `sourceMain` 是否同步版本 | 递增 version 不自动改 sourceMain 路径，手动指向新客户端 exe |
| 新版本不覆盖旧版而是共存 | GUID 是否变了 | 换 GUID = 新应用；想升级覆盖就保持 GUID 不变 |
| extraSources 不生效 | path 通配符、dest 合法性 | path 不支持通配符；dest 不得越界（如 `..\evil`）；目录复制的是内容 |
| 打包失败、进度条标红 | 底部日志停在哪个阶段 | 按失败阶段查 sourceMain 存在性、路径合法性、ISCC 编译器路径 |
| 编译器找不到 | ISCC.exe 路径 | 默认探测随包 `release/Inno Setup/ISCC.exe` → `ISCC_PATH` → 常见目录 → PATH；或在 compilerPath 显式指定 |
| 打包后配置没保存 | 是否编译成功 | 只有编译成功才写回 build.json；失败 / 超时保持原值，需手动保存配置 |
| 安装后行为异常（进程检测 / 旧版清理 / 卸载） | 测试机实测日志 | 用 `launcherclient_<ver>.exe /LOG=install-debug.log` 抓日志；静态编译无法验证运行时 |
| 旧 Python 脚本跑不起来 | 脚本路径 | build.py / build_gui.py 路径写死项目根，与当前 release/inno/ 不符，改用 Rust 配置台 |

<div class="faq">
  <div class="faq-item">
    <h4>为什么打包失败后我的配置改动没了？</h4>
    <p>这是设计行为：只有编译成功才把界面值写回 <code>build.json</code>，失败 / 超时保持原值，避免留下导致失败的脏配置。修好问题后重新打包，或先点「保存配置」。</p>
  </div>
  <div class="faq-item">
    <h4>从 Main.iss 同步会有什么影响？</h4>
    <p>它用模板当前配置覆盖界面未保存修改（不立即写盘），并会清空附加来源列表。有未保存改动时慎用。</p>
  </div>
  <div class="faq-item">
    <h4>便携版和常规版有什么区别？</h4>
    <p>打开 <code>PortableBuild</code> 后不写卸载注册、最低权限运行，产物名带 <code>_Portable</code> 后缀；适合免安装分发场景。</p>
  </div>
  <div class="faq-item">
    <h4>想装到别的目录可以吗？</h4>
    <p>默认安装到 <code>{localappdata}\&lt;name&gt;</code>（每用户目录），由模板约定；如需改安装位置，涉及 <code>Main.iss</code> 模板改动，不在 <code>build.json</code> 字段范围内。</p>
  </div>
</div>

配置字段见[配置项](/projects/innokit/reference/01-configuration.html)，构建见[构建与发布](/projects/innokit/deploy/01-build-and-release.html)。
