<script setup>
import { RouterView, RouterLink, useRoute, useRouter } from 'vue-router'
import { computed, ref, watch, onMounted } from 'vue'
import { site } from './config/site'

// 公安备案查询链接：从备案号中提取数字部分
const policeUrl = computed(() => {
  const code = (site.police || '').match(/\d+/)?.[0]
  return code ? `https://beian.mps.gov.cn/#/query/webSearch?code=${code}` : 'https://beian.mps.gov.cn'
})

const route = useRoute()
const router = useRouter()

// 托管商标识：仅 foreign.qingshu.work 显示 Netlify，其余域名显示 Tencent EdgeOne
const isForeignHost = window.location.hostname === site.domains.foreign

// 国内 / 国外站点切换：保留当前路径与 hash，跳转到对端域名
function toggleRegion() {
  const target = isForeignHost ? site.domains.cn : site.domains.foreign
  if (window.location.hostname === target) return
  window.location.href = `${window.location.protocol}//${target}${window.location.pathname}${window.location.search}${window.location.hash}`
}

// —— 主题管理 ——
const THEME_KEY = 'supbose-homepage-theme'
const theme = ref('dark')

function applyTheme(t) {
  document.documentElement.setAttribute('data-theme', t)
}
function toggleTheme() {
  theme.value = theme.value === 'dark' ? 'light' : 'dark'
}

onMounted(async () => {
  const saved = localStorage.getItem(THEME_KEY)
  if (saved && (saved === 'dark' || saved === 'light')) {
    theme.value = saved
  }
  // 没有 localStorage 时默认深色，不跟随系统
  applyTheme(theme.value)

  // 风格持久化：URL > localStorage > default（D Hero 增强）
  // 必须等初始导航完成，否则 route.path 还是 '/'，replace 会把项目页刷回首页
  await router.isReady()
  const savedStyle = localStorage.getItem('supbose-homepage-style') || 'd'
  if (!route.query.style) {
    router.replace({ path: route.path, query: { ...route.query, style: savedStyle } })
  }
})

watch(theme, (t) => {
  applyTheme(t)
  localStorage.setItem(THEME_KEY, t)
})

// —— 风格切换 ——
const STYLE_OPTIONS = [
  { value: 'default', label: '默认 · 工业列表' },
  { value: 'a',       label: 'A · 终端控制台' },
  { value: 'b',       label: 'B · 画廊大卡' },
  { value: 'c',       label: 'C · 侧边导航' },
  { value: 'd',       label: 'D · Hero 增强' }
]

const currentStyle = computed(() => route.query.style || 'default')

function onStyleChange(e) {
  const val = e.target.value
  localStorage.setItem('supbose-homepage-style', val)
  router.push({ path: '/', query: { ...route.query, style: val } })
}

// —— 导航 ——
const navItems = [
  { path: '/',          label: '全部' },
  { path: '/qsm',       label: '音乐',   match: '/qsm' },
  { path: '/qsplayer',  label: '播放器', match: '/qsplayer' },
  { path: '/navpanel',  label: '导航',   match: '/navpanel' },
  { path: '/qsc',       label: '安全',   match: '/qsc' }
]

const isActive = (path) => {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}

const barTitle = computed(() => {
  if (route.path === '/') return '// supbose / home'
  const match = route.path.match(/^\/([^/]+)/)
  return match ? `// supbose / ${match[1]}` : '// supbose'
})
</script>

<template>
  <div class="app-root">
    <header class="glass-bar">
      <RouterLink to="/" class="glass-bar-brand">
        <span class="dot">●</span>
        <span>{{ barTitle }}</span>
      </RouterLink>
      <div class="glass-bar-right">
        <nav class="glass-bar-nav">
          <RouterLink
            v-for="item in navItems"
            :key="item.path"
            :to="item.path"
            :class="{ active: item.match ? new RegExp(item.match).test(route.path) : isActive(item.path) }"
          >
            {{ item.label }}
          </RouterLink>
        </nav>

        <!-- 风格切换（仅首页） -->
        <div v-if="route.path === '/'" class="style-picker">
          <span class="sp-label mono">风格</span>
          <select class="sp-select" :value="currentStyle" @change="onStyleChange">
            <option v-for="s in STYLE_OPTIONS" :key="s.value" :value="s.value">{{ s.label }}</option>
          </select>
        </div>

        <!-- 国内 / 国外站点切换 -->
        <button class="theme-toggle region-toggle" @click="toggleRegion" :title="isForeignHost ? '切换到国内站点（www.qingshu.work）' : '切换到国外站点（foreign.qingshu.work）'">
          <svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true">
            <path d="M8 1a7 7 0 1 0 0 14A7 7 0 0 0 8 1Zm0 1.4c1.3 0 2.5 1.1 3.2 2.9H4.8C5.5 3.5 6.7 2.4 8 2.4ZM2.5 8c0-.5.1-1 .2-1.5h10.6c.1.5.2 1 .2 1.5a5.5 5.5 0 0 1-11 0Zm2.3 3.1h6.4C10.5 12.9 9.3 13.6 8 13.6s-2.5-.7-3.2-2.5Z" fill="currentColor"/>
          </svg>
        </button>

        <button class="theme-toggle" @click="toggleTheme" :title="theme === 'dark' ? '切换到浅色' : '切换到深色'">
          <span v-if="theme === 'dark'" class="icon sun">☀</span>
          <span v-else class="icon moon">☾</span>
        </button>
      </div>
    </header>

    <main class="app-main">
      <RouterView v-slot="{ Component }">
        <transition name="fadeUp" mode="out-in">
          <component :is="Component" />
        </transition>
      </RouterView>
    </main>

    <div class="scroll-hint" v-if="route.path === '/'">
      <span class="arrow">↓</span>
      <span>SCROLL</span>
    </div>

    <footer class="site-footer">
      <span class="mono">© {{ site.name }} &nbsp;·&nbsp; home {{ site.version }}</span>
      <a v-if="site.icp" class="icp-link mono" :href="site.icpQueryUrl" target="_blank" rel="noopener">{{ site.icp }}</a>
      <a v-if="site.police" class="icp-link mono" :href="policeUrl" target="_blank" rel="noopener">
        <svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
          <path d="M8 0 1 3v5c0 4 3 7 7 8 4-1 7-4 7-8V3L8 0Zm0 2.2 5 2.1V8c0 3-2.3 5.5-5 6.4-2.7-.9-5-3.4-5-6.4V4.3l5-2.1Z"/>
          <path d="M8 4.5 5.5 6v2.2c0 1.6 1.1 2.9 2.5 3.3 1.4-.4 2.5-1.7 2.5-3.3V6L8 4.5Z"/>
        </svg>
        {{ site.police }}
      </a>
      <a v-if="isForeignHost" class="netlify-badge" href="https://www.netlify.com" target="_blank" rel="noopener" title="Powered by Netlify">
        <svg width="16" height="16" viewBox="0 0 38 38" fill="none" aria-hidden="true">
          <path d="M16.525 3.827 9.576 10.776h13.19l-6.24-6.95Zm-8.47 8.47L1.106 19.245h6.949v-6.948Zm2.545 18.876h14.73l-7.366-7.365-7.364 7.365ZM3.65 21.79l3.456 3.456 3.456-3.456H3.65Zm17.745 0 3.456 3.456 3.456-3.456H21.395Zm5.48-2.545 3.456-3.456h-6.949l3.493 3.456ZM22.766 3.827l-6.24 6.949h12.417l-6.177-6.95Z" fill="currentColor"/>
        </svg>
        <span class="mono">Netlify</span>
      </a>
      <a v-else class="netlify-badge" href="https://cloud.tencent.com/product/teo" target="_blank" rel="noopener" title="Powered by Tencent EdgeOne">
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
          <path d="M8 1a7 7 0 1 0 0 14A7 7 0 0 0 8 1Zm0 1.4c1.3 0 2.5 1.1 3.2 2.9H4.8C5.5 3.5 6.7 2.4 8 2.4ZM2.5 8c0-.5.1-1 .2-1.5h10.6c.1.5.2 1 .2 1.5a5.5 5.5 0 0 1-11 0Zm2.3 3.1h6.4C10.5 12.9 9.3 13.6 8 13.6s-2.5-.7-3.2-2.5Z" fill="currentColor"/>
        </svg>
        <span class="mono">EdgeOne</span>
      </a>
    </footer>
  </div>
</template>

<style lang="less" scoped>
.app-root {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  position: relative;
  z-index: 1;
}
.app-main { flex: 1; }
.site-footer {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 6px 0;
  padding: 28px 24px;
  border-top: 1px solid var(--border);
  color: var(--text-mute);
  font-size: 12px;
  line-height: 1;
  letter-spacing: 0.08em;
  margin-top: 48px;
}

.icp-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  margin-left: 14px;
  color: var(--text-mute);
  font-size: 12px;
  line-height: 1;
  text-decoration: none;
  transition: color .18s;

  svg { display: block; }

  &:hover { color: var(--accent); }
}

.netlify-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  margin-left: 14px;
  padding: 0;
  color: var(--text-mute);
  font-size: 12px;
  line-height: 1;
  text-decoration: none;
  transition: color .18s;

  svg { display: block; }

  &:hover {
    color: var(--accent);
  }
}

// —— 风格切换 ——
.style-picker {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: 8px;
  padding: 4px 8px;
  border: 1px solid var(--border);
  border-radius: 4px;
  background: var(--bg-elev);
  transition: border-color 0.18s;

  &:hover { border-color: var(--accent); }

  .sp-label {
    font-size: 10.5px;
    color: var(--text-mute);
    letter-spacing: 0.08em;
  }
  .sp-select {
    background: transparent;
    border: none;
    outline: none;
    color: var(--text);
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 12px;
    cursor: pointer;
    padding-right: 4px;

    option {
      background: var(--bg-elev);
      color: var(--text);
    }
  }
}

// —— 主题按钮 ——
.theme-toggle {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 1px solid var(--border);
  background: var(--bg-elev);
  color: var(--text-dim);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.18s;
  flex-shrink: 0;
  margin-left: 8px;

  .icon { font-size: 15px; line-height: 1; display: block; }
  .sun { color: #fbbf24; }
  .moon { color: #94a3b8; }

  &:hover {
    border-color: var(--accent);
    color: var(--accent);
    background: var(--accent-dim);
  }
  &:active { transform: scale(0.92); }
}

.fadeUp-enter-active,
.fadeUp-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}
.fadeUp-enter-from { opacity: 0; transform: translateY(8px); }
.fadeUp-leave-to { opacity: 0; transform: translateY(-6px); }

@media (max-width: 680px) {
  .style-picker { display: none; }
}
</style>
