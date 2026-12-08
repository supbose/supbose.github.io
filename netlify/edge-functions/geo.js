// Netlify Edge Function：GET /api/geo
// foreign 站（Netlify）没有 EdgeOne 边缘函数，用 Netlify 内置 context.geo 提供同格式接口。
// 返回字段与主站 edge-functions/api/geo.js 对齐，前端弹窗逻辑两站共用。

const CHINA_REGION_CODES = ['CN', 'HK', 'MO', 'TW']

export default function onRequest(request, context) {
  const geo = context.geo || {}
  const countryCode = (geo.country?.code || '').toUpperCase()

  return new Response(
    JSON.stringify({
      country: geo.country?.name || null,
      countryCode: countryCode || null,
      city: geo.city || null,
      continent: null,
      latitude: geo.latitude ?? null,
      longitude: geo.longitude ?? null,
      // 中国（含中国香港、中国澳门、中国台湾）
      isChina: CHINA_REGION_CODES.includes(countryCode),
      // 仅中国大陆
      isMainland: countryCode === 'CN',
      clientIp: context.ip || null,
    }),
    {
      status: 200,
      headers: {
        'Content-Type': 'application/json; charset=utf-8',
        // 地理位置跟访问者绑定，禁止 CDN 共享缓存串给其他访客
        'Cache-Control': 'no-store',
        // supbose.github.io 跨站调用本接口（GitHub Pages 跑不了边缘函数）
        'Access-Control-Allow-Origin': '*',
      },
    }
  )
}

// 绑定到 /api/geo，与主站路径一致
export const config = { path: '/api/geo' }
