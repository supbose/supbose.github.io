---
layout: DocLayout
sidebar: false
title: '故障排查'
tagline: '备份、升级校验、许可清单与纯本地模式常见问题'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + Jetpack Compose'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

本文汇总 qsc 开发与使用的常见问题。

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>备份密码忘了怎么办？</h4>
    <p>备份密码是唯一解密钥匙，不保存在远端、无任何找回手段，遗忘后对应备份永久无法解密。建议导出后立刻试恢复一次验证可用性。</p>
  </div>
  <div class="faq-item">
    <h4>为什么 release 包关不掉升级安全校验？</h4>
    <p><code>requireChecksum</code> / <code>verifyApkIdentity</code> / <code>verifyApkSignature</code> 三项在 release 与 minifiedDebug 变体编译期硬锁 true。内网联调请改用 debug 变体的 <code>QSC_DEBUG_UPDATE_*</code> 属性。</p>
  </div>
  <div class="faq-item">
    <h4>升级检查失败会怎样？</h4>
    <p>qup 的所有地址不可用时抛 <code>AllEndpointsUnavailable</code>，宿主展示「官方下载」兜底浮层引导用户手动下载。瞬时错误会自动重试 1 次，非瞬时错误直接切下一地址。</p>
  </div>
  <div class="faq-item">
    <h4>新增依赖后构建失败？</h4>
    <p>须先跑 <code>python scripts/gen_licenses.py</code> 重新生成 ThirdPartyLicenses.kt 并提交，否则 <code>./gradlew checkLicenses</code>（挂在 check 任务）直接失败。</p>
  </div>
  <div class="faq-item">
    <h4>纯本地模式的影响？</h4>
    <p>开启后更新检查 / 下载、登录 / 注册 / 扫码确认、云端备份停止；令牌增删改出码、应用锁、本机 .qsc 备份正常。这是应用层限制，不影响设备上其它应用。</p>
  </div>
  <div class="faq-item">
    <h4>扫码识别不到 / 误触？</h4>
    <p>检测需连续稳定 250ms 才判定；画面恰好 1 个码时自动确认，多个码才画框点选。确认 `barcodeFormats` 是否仅含 `FORMAT_QR_CODE`。</p>
  </div>
</div>
