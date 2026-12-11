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

本文汇总 inno-kit 开发与出包中的常见问题。配置台底部日志区实时回显 ISCC 子进程输出（经管道），是打包失败的第一手线索。

## 常见问题

<div class="faq">
  <div class="faq-item">
    <h4>升级版本打到旧客户端？</h4>
    <p>递增 <code>version</code> 不会自动改 <code>sourceMain</code> 里的版本号路径，升级时须同步修改该路径，否则打包的是旧 exe。</p>
  </div>
  <div class="faq-item">
    <h4>附加来源没打进去？</h4>
    <p><code>extraSources</code> 的 <code>path</code> 不支持通配符，非法目标目录（如 <code>..\evil</code>）会被拒绝。目录按 <code>Source: "&lt;目录&gt;\*"</code> 复制内容而非目录本身。</p>
  </div>
  <div class="faq-item">
    <h4>打包失败配置会变吗？</h4>
    <p>不会。临时脚本编译失败或超时（300 秒）时 <code>build.json</code> 保持原值，只有编译成功才写回；「保存配置」（Ctrl+S）则先校验版本号 / GUID 合法性再落盘。</p>
  </div>
  <div class="faq-item">
    <h4>找不到 ISCC.exe？</h4>
    <p>按「显式填写 → 随包 <code>release/Inno Setup/ISCC.exe</code> → <code>ISCC_PATH</code> 环境变量 → 常见安装目录 → PATH」顺序排查；正常发布布局下随包就有，无需另装 Inno Setup。</p>
  </div>
  <div class="faq-item">
    <h4>如何调试安装包运行问题？</h4>
    <p>运行安装包时加 <code>/LOG=install-debug.log</code> 参数生成详细安装日志。进程检测、旧版清理、卸载界面需在测试机实测。</p>
  </div>
</div>

## 注意事项

::: warning 换 GUID
换 GUID 等于发布全新应用（与旧版共存），不是升级覆盖。只想升级请保持 GUID 不变、递增版本号。
:::
