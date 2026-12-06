<script setup>
import { RouterView, RouterLink, useRoute, useRouter } from 'vue-router'
import { computed, ref, watch, onMounted } from 'vue'

const route = useRoute()
const router = useRouter()

// —— 主题管理 ——
const THEME_KEY = 'supbose-homepage-theme'
const theme = ref('dark')

function applyTheme(t) {
  document.documentElement.setAttribute('data-theme', t)
}
function toggleTheme() {
  theme.value = theme.value === 'dark' ? 'light' : 'dark'
}

onMounted(() => {
  const saved = localStorage.getItem(THEME_KEY)
  if (saved && (saved === 'dark' || saved === 'light')) {
    theme.value = saved
  }
  // 没有 localStorage 时默认深色，不跟随系统
  applyTheme(theme.value)

  // 风格持久化：URL > localStorage > default（D Hero 增强）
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
      <span class="mono">© supbose &nbsp;·&nbsp; home 0.1.0</span>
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
  text-align: center;
  padding: 28px 24px;
  border-top: 1px solid var(--border);
  color: var(--text-mute);
  font-size: 12px;
  letter-spacing: 0.08em;
  margin-top: 48px;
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
