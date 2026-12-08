// Netlify Edge Function：GET /api/geo
// foreign 站（Netlify）没有 EdgeOne 边缘函数，用 Netlify 内置 context.geo 提供同格式接口。
// 返回字段与主站 edge-functions/api/geo.js 对齐，前端弹窗逻辑两站共用。
// 出于隐私与防滥用考虑，不返回访客 IP；跨站调用仅放行已知站点。

const CHINA_REGION_CODES = ['CN', 'HK', 'MO', 'TW']

// 允许跨站调用本接口的站点（GitHub Pages 只托管静态文件，需跨站取 geo）
const ALLOWED_ORIGINS = [
  'https://supbose.github.io',
  'https://www.qingshu.work',
  'https://foreign.qingshu.work',
]

export default function onRequest(request, context) {
  const geo = context.geo || {}
  const countryCode = (geo.country?.code || '').toUpperCase()
  const origin = request.headers.get('origin') || ''

  const headers = {
    'Content-Type': 'application/json; charset=utf-8',
    // 地理位置跟访问者绑定，禁止 CDN 共享缓存串给其他访客
    'Cache-Control': 'no-store',
  }
  // 只对白名单来源回显 CORS 头，不再对所有来源开放
  if (ALLOWED_ORIGINS.includes(origin)) {
    headers['Access-Control-Allow-Origin'] = origin
    headers['Vary'] = 'Origin'
  }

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
    }),
    { status: 200, headers }
  )
}

// 绑定到 /api/geo，与主站路径一致
export const config = { path: '/api/geo' }
