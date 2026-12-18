---
layout: DocLayout
sidebar: false
title: '开源协议与声明'
tagline: 'geoip 的源码 MIT 许可、版权归属与 data/ 数据库的上游授权边界'
parent: '/projects/geoip/'
icon: /icons/geoip.svg
---

[← 返回 geoip](/projects/geoip/)

## 介绍

geoip 以开源方式发布。本页说明本项目采用的许可协议、版权归属与使用边界，便于使用者判断能否用于自己的场景。完整法律文本以项目仓库根目录的 `LICENSE` 文件为准，本页只做中文导读与要点提示。

需要特别强调：项目**源码**采用 MIT 许可，但 `data/` 目录下的**数据库文件**保留各自上游授权，不受 MIT 覆盖。这是本项目许可结构最重要的一点，商用前必须分别核对。

- 源码开源协议：MIT
- 版权所有者：supbose（Copyright (c) 2026 supbose）
- 数据库授权：GeoLite2 = GeoLite EULA；qqwry = 纯真 CC BY-SA 4.0；ip2region xdb = 数据未单独声明开源协议（实现代码 Apache-2.0 OR MIT）
- 协议原文：[MIT License 官方文本](https://opensource.org/licenses/MIT)
- 仓库地址：https://cnb.cool/supbose/geoip（GitHub 同步仓库 https://github.com/supbose/a-geoip-api）

## 核心特性

- **许可类型（源码）** — MIT，属于宽松型许可；允许商用、修改、分发与闭源衍生，只需保留版权与许可声明，具体条款以 `LICENSE` 原文为准
- **版权归属** — supbose；转载、分发源码时须保留原版权与许可声明
- **使用边界（源码）** — 宽松使用，无附加条件；软件按「现状」提供，不作任何明示或暗示担保
- **数据库例外** — `data/` 下的库文件各有上游授权，MIT 不覆盖它们；这是本项目与常规单一许可项目的根本区别
- **非商用演示定位** — 项目本身是开源非商用演示服务，对外提供免费查询；商用或大规模分发前须重新核对各库条款

## 使用与分发

源码部分按 MIT 处理；数据库部分按各自上游授权处理。二者不可混为一谈。

| 行为 | 源码（MIT） | 数据库（data/） |
| --- | --- | --- |
| 本地学习与开发使用 | 允许 | 允许（遵守各库署名与使用限制） |
| 商业使用 | 允许，须保留版权与许可声明 | 须逐库核对：纯真仅限非商用且需授权；GeoLite2 受 EULA 约束；ip2region 数据未声明开源协议 |
| 修改源码 / 数据 | 允许，建议标注改动 | 修改后分发须遵守上游相同方式共享等条款（如 CC BY-SA 4.0） |
| 再分发 | 允许，须随附 LICENSE 全文 | GeoLite2 第三方披露受 EULA 6.1 约束；纯真需署名授权；详见 `data/LICENSE.md` |
| 闭源衍生 | 允许 | 数据本身不可闭源化规避上游授权义务 |

各库关键义务：

| 数据库 | 授权 | 关键义务 |
| --- | --- | --- |
| GeoLite2 City / ASN | GeoLite EULA（可版权元素受 CC BY-SA 4.0 管辖） | 署名 + 附官网链接；新版发布 30 天内删除旧库；不得用于识别个人/家庭/街道地址；向第三方披露受 EULA 6.1 约束 |
| qqwry.ipdb（社区版） | 纯真 CC BY-SA 4.0 | 须获纯真授权（网页署名或论坛发文二选一）；持续更新需提交截图审核；相同方式共享；仅限非商用 |
| ip2region v4/v6 xdb | 数据未单独声明开源协议；实现代码 Apache-2.0 OR MIT | 免费 xdb 由社区不定期维护；高精度场景官方建议购买商业数据；代码协议不自动覆盖数据文件 |

本项目在查询页页脚按 GeoLite2 与纯真的要求加入署名（"本产品包含 MaxMind 创建的 GeoLite2 数据"、"部分IP地址位置数据由纯真CZ88提供支持"），加「部分」二字是为如实限定范围——五库合并查询下省/市/运营商主要来自纯真，但坐标来自 GeoLite2、英文模式省市还取自 GeoLite2。

## 协议原文

- 源码 MIT 官方文本：[https://opensource.org/licenses/MIT](https://opensource.org/licenses/MIT)
- GeoLite EULA 全文：[https://www.maxmind.com/en/geolite2/eula](https://www.maxmind.com/en/geolite2/eula)
- 纯真社区版说明：[https://www.cz88.net/geo-public](https://www.cz88.net/geo-public)
- CC BY-SA 4.0：[https://creativecommons.org/licenses/by-sa/4.0/](https://creativecommons.org/licenses/by-sa/4.0/)
- ip2region 社区说明：[https://ip2region.net/about/intro](https://ip2region.net/about/intro) · 代码 LICENSE：[Apache-2.0 OR MIT](https://github.com/lionsoul2014/ip2region/blob/master/LICENSE.md)
- 仓库文件：`https://cnb.cool/supbose/geoip` 根目录 `LICENSE`（源码 MIT + 数据库授权附言），数据库明细见 `data/LICENSE.md`
- 本站副本：下方展示的 `LICENSE` 全文（与本页同目录，逐字复制自项目仓库）

<<< @/projects/geoip/license/LICENSE

## 注意事项

<div class="faq">
  <div class="faq-item">
    <h4>本页与仓库 LICENSE 冲突时以哪个为准？</h4>
    <p>以项目仓库根目录的 LICENSE 原文为准。本页是中文导读，条款表述以英文原文为最终依据；数据库授权的完整条款以各库官方出处原文为准。</p>
  </div>
  <div class="faq-item">
    <h4>源码 MIT，是不是就能直接商用整个服务？</h4>
    <p>不能一概而论。MIT 只覆盖源码；对外提供查询服务涉及数据库分发与披露，纯真社区版明确仅限非商用且需授权，GeoLite2 第三方披露受 EULA 6.1 约束。商用前须逐库核对，详见项目 <code>data/LICENSE.md</code>。</p>
  </div>
  <div class="faq-item">
    <h4>第三方依赖的协议在哪里看？</h4>
    <p>见[第三方依赖](/projects/geoip/deps.html)，其中列出各依赖的版本、SPDX 协议与用途；直接依赖 <code>@netlify/blobs</code> 及其传递依赖均为 MIT。</p>
  </div>
  <div class="faq-item">
    <h4>许可信息会变更吗？</h4>
    <p>以项目仓库最新提交为准；重大变更会在版本发布说明中标注，使用时请核对所用版本的 LICENSE 与 <code>data/LICENSE.md</code>。</p>
  </div>
</div>
