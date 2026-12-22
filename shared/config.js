// 跨运行时共享配置 —— 纯数据真源。
// 供三处引用（引用路径均为 ../../shared/config.js）：
//   1. 前端站点信息   theme/data/site.js
//   2. EdgeOne 边缘函数 edge-functions/api/geo.js
//   3. Netlify 边缘函数 netlify/edge-functions/geo.js
// 约束：本文件被边缘函数运行时直接 import，只能放字面量与纯派生值；
//       禁止 import 框架，禁止引用 __APP_VERSION__ 等构建期注入的全局。

// 站点部署域名（顶栏国内/国外跳转、CORS 白名单共用）
export const domains = {
  cn: 'www.qingshu.work',
  foreign: 'foreign.qingshu.work',
  github: 'supbose.github.io',
}

// 允许跨站调用 /api/geo 的来源：GitHub Pages 只托管静态文件，需跨站取 geo。
// 由 domains 派生，避免域名在 CORS 白名单里重复写一遍。
export const allowedOrigins = [
  `https://${domains.github}`,
  `https://${domains.cn}`,
  `https://${domains.foreign}`,
]

// ISO 3166 alpha2 地区码：CN 中国大陆，HK 中国香港，MO 中国澳门，TW 中国台湾。
// 两个边缘函数（EdgeOne / Netlify）的 isChina 判定共用同一份。
export const chinaRegionCodes = ['CN', 'HK', 'MO', 'TW']

// 备案查询入口（ICP 走工信部，公安备案走公安网），base URL 集中在此。
export const beianQuery = {
  icp: 'https://beian.miit.gov.cn',
  police: 'https://beian.mps.gov.cn',
}
