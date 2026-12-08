// EdgeOne Makers 边缘函数：GET /api/geo
// 返回访问者的地理位置信息，用于判断国内/国外访问。
// 数据来源：context.request.eo.geo（EdgeOne 官方 IncomingRequestEoProperties）

// ISO 3166 alpha2：CN 中国大陆，HK 中国香港，MO 中国澳门，TW 中国台湾
const CHINA_REGION_CODES = ['CN', 'HK', 'MO', 'TW'];

export default function onRequest(context) {
  const eo = context.request.eo || {};
  const geo = eo.geo || {};
  const countryCode = geo.countryCodeAlpha2 || '';

  return new Response(
    JSON.stringify({
      country: geo.countryName || null,
      countryCode: countryCode || null,
      city: geo.cityName || null,
      continent: geo.continent || null,
      latitude: geo.latitude ?? null,
      longitude: geo.longitude ?? null,
      // 中国（含中国香港、中国澳门、中国台湾）
      isChina: CHINA_REGION_CODES.includes(countryCode),
      // 仅中国大陆
      isMainland: countryCode === 'CN',
      clientIp: eo.clientIp || null,
    }),
    {
      status: 200,
      headers: {
        'Content-Type': 'application/json; charset=utf-8',
        // 地理位置与访问者 IP 绑定，禁止节点间共享缓存
        'Cache-Control': 'no-store',
      },
    }
  );
}
