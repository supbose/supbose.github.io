---
layout: DocLayout
sidebar: false
title: '开源协议与声明'
tagline: 'qsc 采用的开源许可、版权归属、第三方清单与使用边界'
parent: '/projects/qsc/'
icon: /icons/qsc.png
---

[← 返回 qsc](/projects/qsc/)

## 介绍

qsc 以 **Apache License 2.0** 发布。本页说明本项目采用的许可协议、版权归属、第三方组件清单与使用边界，便于使用者判断能否用于自己的场景。完整法律文本以项目仓库根目录的 `LICENSE` 文件为准，本页只做中文导读与要点提示。

- 开源协议：Apache License 2.0
- 版权所有者：supbose（生效年份 2026）
- 协议原文：[Apache License 2.0 官方文本](https://www.apache.org/licenses/LICENSE-2.0)
- 仓库地址：https://cnb.cool/qingshu.work/Android/qsc
- 归属声明：仓库根目录 `NOTICE`；第三方组件完整清单：`THIRD-PARTY-LICENSES.md`

协议来源口径：用户未另行指定协议时，按源码仓库根目录真实 `LICENSE` 取证（仓库 `LICENSE`、`NOTICE`、`package.json` 的 `license` 字段、`开发说明.md` 四者一致指向 Apache-2.0）；本站 `license/LICENSE` 逐字复制自该仓库，下方代码片段直接导入该文件，改协议只需改一处。

## 核心特性

- **许可类型** — Apache-2.0，属于宽松型许可，允许商用、修改与再分发，须保留版权、许可与归属声明，并说明改动。
- **版权归属** — supbose；`NOTICE` 明确本程序以 Apache License 2.0 发布并指向第三方清单，转载、分发时须保留。
- **专利授权** — Apache-2.0 含明示的专利授权条款（第 3 节）与专利诉讼终止条款；相较 MIT，这是选择 Apache-2.0 的关键差异。
- **商标边界** — 许可不授予使用项目名称、商标或产品名的权利（`LICENSE` 第 6 节）；「青数身份验证器」名称与盾牌图标不属于授权范围。
- **使用边界** — 允许用于学习、开发与商业项目；本站项目卡片标注「仅供开发学习使用」是使用提示，不改变仓库 `LICENSE` 的法律授权，二者冲突时以仓库原文为准。
- **免责声明** — 软件按「现状」提供，不作任何明示或暗示担保；因使用产生的风险由使用者自行承担。
- **第三方组件** — 应用内「关于 → 查看第三方开源许可」展示完整依赖协议；随 APK 附带 `THIRD_PARTY_LICENSES.txt`，满足 Apache-2.0 §4 / MIT / BSD 的随附义务。

## 使用与分发

Apache-2.0 的核心允许与限制如下，完整条款以仓库 `LICENSE` 为准。

| 行为 | 是否允许 | 条件 / 说明 |
| --- | --- | --- |
| 本地学习与开发使用 | 允许 | 无附加条件 |
| 商业使用 | 允许 | 须保留版权、许可与 `NOTICE` 归属声明 |
| 修改源码 | 允许 | 须在改动文件附显著变更说明 |
| 再分发（源码 / 二进制） | 允许 | 须随附 `LICENSE` 全文，保留 `NOTICE` 内容 |
| 闭源衍生 | 允许 | 须保留声明并标注改动；Apache-2.0 不要求开源衍生作品 |
| 使用上游商标 / 产品名 | 不允许 | 协议第 6 节明确不授予商标使用权 |
| 改动后仍声称是原项目 | 不允许 | 须标明改动来自你，而非上游 |

第三方依赖按各自协议授权，清单见[第三方依赖](/projects/qsc/deps.html)与仓库 `THIRD-PARTY-LICENSES.md`；各组件版权归其作者 / 组织所有。

## 协议原文

- 官方文本：[Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0)
- 仓库文件：https://cnb.cool/qingshu.work/Android/qsc/blob/main/LICENSE（以仓库实际分支与路径为准）
- 归属声明：https://cnb.cool/qingshu.work/Android/qsc/blob/main/NOTICE
- 本站副本：下方展示的 `LICENSE` 全文（与本页同目录，逐字复制自项目仓库）

<<< @/projects/qsc/license/LICENSE

## 注意事项

::: danger 协议以仓库原文为准
本站协议页是中文导读，条款表述以仓库 `LICENSE` 英文原文为最终依据；`NOTICE` 与 `THIRD-PARTY-LICENSES.md` 是分发时必须一并保留的组成部分。
:::

| 场景 | 怎么处理 |
| --- | --- |
| 分发 APK | 保留应用内「关于 → 开源许可」入口与随包 `THIRD_PARTY_LICENSES.txt` |
| 修改源码后再发布 | 标注改动，保留 `LICENSE` 与 `NOTICE`，按协议第 4 节随附相关声明 |
| 核对第三方协议 | 见[第三方依赖](/projects/qsc/deps.html)，按构建单元列出全部直接依赖的版本、SPDX 协议与用途 |

<div class="faq">
  <div class="faq-item">
    <h4>本站曾写作 MIT，为什么现在是 Apache-2.0？</h4>
    <p>旧文档沿用了初始登记值。2026-12 按源码复核：仓库 <code>LICENSE</code>（Apache 2.0 全文）、<code>NOTICE</code>（Apache License 2.0 声明）、<code>package.json</code> 的 <code>license</code> 字段与 <code>开发说明.md</code> 四处一致，故同步更正本项目卡片、协议全文与声明页。</p>
  </div>
  <div class="faq-item">
    <h4>「仅供开发学习使用」是否限制商用？</h4>
    <p>这是项目卡片的使用提示，不是许可条款。Apache-2.0 允许商用；法律边界以仓库 <code>LICENSE</code> 原文为准。</p>
  </div>
  <div class="faq-item">
    <h4>许可信息会变更吗？</h4>
    <p>以项目仓库最新提交为准；依赖变动时源码会重跑 <code>scripts/gen_licenses.py</code> 同步清单，使用时请核对所用版本的许可文件。</p>
  </div>
</div>
