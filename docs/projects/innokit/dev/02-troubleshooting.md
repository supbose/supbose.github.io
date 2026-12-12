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

## 按失败阶段的定位表

打包失败会标红停在某个阶段，按阶段查不同东西：

```text
打包失败
   │
   ├─ 配置校验阶段（还没调用 ISCC）
   │    ├─ 版本号格式 → 必须 x.y.z 三段数字
   │    ├─ GUID → 花括号配对 + 合法 UUID；别把 AppId 当版本号
   │    ├─ extraSources path → 路径不存在/含通配符/含双引号
   │    └─ dest → 含 .. 越界被拒；长度 >200 被拒
   │
   ├─ 渲染临时脚本阶段
   │    └─ release/inno/Main.iss 模板是否缺失/被改写
   │          （模板只读，改了会绕过配置台校验）
   │
   ├─ ISCC 编译阶段
   │    ├─ release/inno/ISCC.exe 及编译器资源是否齐全
   │    ├─ sourceMain 指向的 exe 是否存在
   │    └─ 输出目录是否可写 / 磁盘空间
   │
   └─ 打包"成功"但装出来不对
         ├─ 换 GUID 了？→ 装成了新应用，与旧版共存（不是覆盖）
         ├─ extraSources dest 填错 → 文件落到非预期子目录
         └─ 目录按 Source "<目录>\*" 处理 → 复制的是内容不是目录本身
```

## 症状与处理速查

| 现象 | 先检查 | 处理 |
| --- | --- | --- |
| 「打包」按钮标红不动 | 底部实时日志的最后一行 | 按上表定位失败阶段 |
| 配置保存被拒 | 版本号/GUID 格式 | 校验规则见架构页；保存前就校验，坏值写不进 build.json |
| 打包失败但配置变了 | 是否用了旧版 Python 工具 | 新版（Rust 配置台）失败不写回；旧版 `scripts/build.py` 语义不同 |
| 多项目打包互相干扰 | 是否改了 Main.iss | 模板只读；临时脚本按 pid+随机隔离，改模板会破坏隔离前提 |
| 装完出现两个应用 | GUID 变了 | 保持 GUID 不变、递增版本才是覆盖升级 |
| 附加文件找不到 | `dest` 与 `recursive` | 目录复制的是内容（`Source: "<目录>\*"`）；递归需 `recursive=true` |
| 配置台启动无窗口 | release 版无控制台 | 看日志/资源是否齐全；`release/inno/` 缺失会导致编译阶段失败 |

::: tip 进度条不是真实百分比
ISCC 不输出百分比，进度条是按编译阶段推进的"阶段式"进度——停在某一格不等于卡死，先看日志确认处于哪个阶段。
:::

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
