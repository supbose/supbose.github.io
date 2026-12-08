import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './style.less'

const FOREIGN_HOST = 'foreign.qingshu.work'

async function redirectIfOverseas() {
  // foreign 站不执行本跳转；国内用户从 foreign 返回主站由 Netlify Country 规则处理
  if (location.hostname === FOREIGN_HOST) return false
  try {
    const res = await fetch('/api/geo')
    if (!res.ok) return false
    const geo = await res.json()
    // isChina 已含 CN/HK/MO/TW（港澳台算国内）；严格 === false 避免字段缺失误判
    if (geo.isChina === false) {
      // hash 路由需保留 pathname / search / hash
      location.replace(
        `https://${FOREIGN_HOST}${location.pathname}${location.search}${location.hash}`
      )
      return true
    }
  } catch {
    // geo 接口不可用时不跳转，正常渲染
  }
  return false
}

redirectIfOverseas().then(redirected => {
  if (redirected) return
  createApp(App).use(router).mount('#app')
})
