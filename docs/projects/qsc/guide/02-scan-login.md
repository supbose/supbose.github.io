---
layout: DocLayout
sidebar: false
title: '扫码登录确认'
tagline: 'PC 端扫码登录的手机确认流程、白名单校验与令牌扫码录入'
parent: '/projects/qsc/'
icon: /icons/qsc.svg
stack: 'Kotlin + Jetpack Compose'
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 的扫码能力基于自建 scan 库（CameraX + ML Kit），用于两类场景：PC 端扫码登录的手机确认，以及扫码添加 TOTP 令牌。扫码登录确认页建立在 `ScanView` 之上。

## 核心特性

- **扫码登录确认**：手机确认 PC 端扫码登录请求，`QrLoginSecurity` 做域名白名单校验（防钓鱼中继），会话 120 秒过期
- **单码自动识别**：scan 库 `SINGLE_AUTO` 策略下，画面恰好 1 个码时稳定 250ms 自动确认，不绘制检测框；≥2 个码才画框点选
- **多码点选**：检测框 ≥2 时浮出候选卡行，码位只画描边框、不绘制码的明文内容，避免敏感信息泄漏
- **图片批量识别**：`ScanView.importImages(uris)` 不走相机，结果聚合保序一次性回调

## 快速上手

在「扫码」页对准 PC 端登录二维码 → 核对卡片中的网站是本人主动操作的 → 确认登录。来源不在可信白名单的请求会被直接拒绝。

令牌录入：点「+」→ 扫码添加，识别到的 `otpauth://` 二维码交 totp 包解析。

## 注意事项

::: warning 防钓鱼
扫码确认时请核对卡片中的网站是本人主动操作的——来源不在可信白名单的请求会被直接拒绝。会话 120 秒过期。
:::

scan 库的集成细节见[scan 扫码库](/projects/qsc/reference/04-scan.html)。
