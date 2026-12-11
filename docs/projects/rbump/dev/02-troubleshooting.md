---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '零配置默认、TS 版差异、CI 非交互与验证命令'
parent: '/projects/rbump/'
icon: /icons/rbump.svg
stack: 'Rust'
---

[← 返回 rbump](/projects/rbump/)

## 介绍

本文汇总 rbump 使用与迁移中的常见问题。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>零配置时默认操作哪个文件？</h4>
    <p>默认操作当前目录的 <code>package.json</code>；含 Cargo.toml 的目录要加 <code>-r</code> 显式指定 Rust 项目模式，否则会因找不到 package.json 报错。</p>
  </div>
  <div class="faq-item">
    <h4>与原 TS 版有哪些差异？</h4>
    <p>配置仅支持 TOML / YAML；Cargo.toml 改用 toml_edit 写回；<code>rbump patch</code> 自动识别为类型、操作 default 包；dry-run 遇脏工作区仅警告（只读不落盘）。</p>
  </div>
  <div class="faq-item">
    <h4>非交互环境（CI）怎么跑？</h4>
    <p>stdin 非 TTY 时：未显式传版本类型会直接报错（不会挂起等输入）；存在未提交更改时默认中止，需显式加 <code>-u</code>。</p>
  </div>
  <div class="faq-item">
    <h4>如何验证与排错？</h4>
    <p><code>cargo test</code>（集成测试需要系统 git）、<code>cargo clippy</code>、<code>cargo build --release</code>；行为细节以仓库 docs/ 下文档与源码为准。</p>
  </div>
  <div class="faq-item">
    <h4>tag 已存在会怎样？</h4>
    <p>检测报错、拒绝覆盖。想重发请先删除远程 tag 或调整 <code>tagPrefix</code>。</p>
  </div>
</div>
