---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: 'DLL、字体、wgpu、打包常见问题'
parent: '/projects/qsplayer/'
icon: /icons/qsplayer.svg
stack: 'Rust + egui + libmpv'
---

[← 返回 qsPlayer](/projects/qsplayer/)

## 介绍

本文汇总 qsPlayer 构建与运行的常见问题。

## 常见问题

<div class="faq">
  <div class="faq-item">
    <h4>程序无窗口静默退出（0xC06D007E）？</h4>
    <p>通常是 <code>vulkan-1.dll</code> 缺失——它是 libmpv-2.dll 的静态导入，Win10 不自带。随包携带官方 LunarG loader（1.4.363.0）到 <code>bin/</code> 目录。</p>
  </div>
  <div class="faq-item">
    <h4>为什么必须禁用 wgpu、只用 glow？</h4>
    <p>mpv 的 render API 只支持 OpenGL。若同时启用 wgpu，画面要绕一圈系统内存才能送进 UI，硬件解码的零拷贝优势全部作废。</p>
  </div>
  <div class="faq-item">
    <h4>字体显示异常？</h4>
    <p>egui 0.37 字体后端 skrifa 不认 woff2，须先经 <code>scripts/woff2_to_ttf.py</code> 转成 ttf；运行期按「exe 同级 fonts/ → 源码目录 → cwd」探测，缺失自动逐字重回退系统字体。</p>
  </div>
  <div class="faq-item">
    <h4>加密播放的保护边界？</h4>
    <p>挡不住同账户进程读内存、翻拍 / HDMI 采集、播放中实时篡改；口令丢失不可恢复。当前版本不提供防截屏能力。</p>
  </div>
  <div class="faq-item">
    <h4>打包与许可？</h4>
    <p>用 <code>npm run package</code> 按白名单出包（自检静态 CRT 与 DLL SHA256）。mpv 主体为 GPL 系许可，闭源分发前需评估。</p>
  </div>
</div>

## 注意事项

::: tip 诊断环境变量
`QS_DEBUG_WIN=1` 输出转码窗口定位的窗口枚举日志，用于排查多窗口定位问题。
:::
