<script setup>
import { computed, ref, watch, onMounted, onUnmounted, nextTick } from 'vue'
import DefaultTheme from 'vitepress/theme'
import { useData, useRoute, useRouter, withBase } from 'vitepress'
import { site, projects } from './data/site'
import { uiState, filters } from './data/ui-state'
import RegionPrompt from './components/RegionPrompt.vue'

const { Layout } = DefaultTheme
const route = useRoute()
const router = useRouter()
const { page } = useData()

// —— 公安备案查询链接：base URL 走 site.policeQueryUrl 真源，从备案号中提取数字部分 ——
const policeUrl = computed(() => {
  const code = (site.police || '').match(/\d+/)?.[0]
  const base = site.policeQueryUrl || ''
  return code ? `${base}/#/query/webSearch?code=${code}` : base
})

// —— 页脚版本号：统一 v 前缀，避免 package.json 带/不带 v 导致重复 ——
const versionLabel = computed(() => {
  const v = site.version || ''
  return v && !v.startsWith('v') ? `v${v}` : v
})

// —— 托管商标识 ——
// SSG 构建期无 window，hostname 必须等客户端挂载后取值并作为响应式，
// 否则 SSR 产物会固化成空串、水合后也不重渲染，页脚永远显示默认分支（EdgeOne）
const hostname = ref('')
const isForeignHost = computed(() => hostname.value === site.domains.foreign || hostname.value === site.domains.github)
const isGithubHost = computed(() => hostname.value === site.domains.github)

function toggleRegion() {
  const target = isForeignHost.value ? site.domains.cn : site.domains.foreign
  if (hostname.value === target) return
  window.location.href = `${window.location.protocol}//${target}${window.location.pathname}${window.location.search}${window.location.hash}`
}

// —— 是否在首页：详情页点分类需先跳回首页再筛选 ——
const isHome = computed(() => {
  const path = route.path.replace(/\.html$/, '').replace(/\/+$/, '')
  return path === '' || path === '/'
})

// —— 详情页面包屑（模版顶栏 `// projects / qsm / overview`）——
// 首页显示分类导航，文档页显示面包屑：项目 id + 页种类
const crumb = computed(() => {
  const path = route.path
  const m = path.match(/^\/projects\/([^/]+)(?:\/|$)/)
  if (!m) {
    // 非项目页（更新日志 / 404 等）：直接用文件名做面包屑，避免出现 `// projects /` 空尾段
    const name = (path.split('/').pop() || '').replace(/\.html$/, '') || 'index'
    return { isProject: false, project: '', page: name }
  }
  // SPA 导航到 /projects/<id>.html 时 m[1] 带 .html 后缀，需剥离才能显示纯项目 id
  const id = m[1].replace(/\.html$/, '')
  const seg = path.replace(/^\/projects\/[^/]+\/?/, '').replace(/\.html$/, '').replace(/\/$/, '')
  return { isProject: true, project: id, page: !seg || seg === 'index' ? 'overview' : seg }
})
// 点击顶栏分类后滚回项目屏（Hero 独占首屏，否则筛选结果看不到）
// 带重试：详情页跳回首页时首页组件异步挂载，nextTick 单次未必拿到元素
function scrollToProjects(tries = 0) {
  nextTick(() => {
    const el = document.getElementById('screen-projects')
    // 用 instant 而非 smooth：scroll-snap mandatory 下平滑滚动易被吸附打断，瞬时跳转更可靠
    if (el) el.scrollIntoView({ behavior: 'instant', block: 'start' })
    else if (tries < 20) setTimeout(() => scrollToProjects(tries + 1), 50)
  })
}
// 从内容页返回首页：VitePress 会按 history 里保存的详情页 scrollPosition 恢复滚动，
// 而首页总高度比详情页小，位置被浏览器钳制到底部（页脚屏）。这里在切回首页时强制回到 Hero 首屏。
function scrollHomeTop(tries = 0) {
  nextTick(() => {
    // 用 instant：scroll-snap mandatory 下 smooth 会被吸附打断
    window.scrollTo({ top: 0, left: 0, behavior: 'instant' })
    // scroll-snap / 异步渲染可能在随后把位置带走，短时重试校正（最多 ~0.5s）
    if (tries < 8) {
      setTimeout(() => {
        if (isHome.value && window.scrollY > 4) scrollHomeTop(tries + 1)
      }, 60)
    }
  })
}

let pendingScroll = false
function setFilter(key) {
  uiState.filter = key
  if (!isHome.value) {
    // 详情页点分类：先跳回首页，待首页挂载后再滚到项目屏
    pendingScroll = true
    router.go(withBase('/'))
  } else {
    scrollToProjects()
  }
}
watch(isHome, (home) => {
  // 首页/详情页切换时立即校正返回顶部按钮（首页强制隐藏）
  if (home) showBackTop.value = false
  else onScrollForBackTop()
  if (!home) return
  if (pendingScroll) {
    pendingScroll = false
    scrollToProjects()
  } else {
    // 普通返回首页（back-link / 浏览器后退 / 顶栏 logo）→ 回到 Hero 首屏
    scrollHomeTop()
  }
})

// —— 移动端抽屉项目导航 ——
// 项目页链接（与首页项目卡一致）
const projectHref = id => withBase('/projects/' + id + '/')
// 插槽内容属于本组件作用域，inject 不到 VPNav.vue 内层 provide 的 close-screen；
// 点击项目后派发汉堡按钮 click 走 VitePress 自己的 toggle 来关闭抽屉
function closeMobileMenu() {
  const hamburger = document.querySelector('.VPNavBarHamburger')
  if (hamburger && hamburger.getAttribute('aria-expanded') === 'true') hamburger.click()
}

// —— 页脚巨型字标：按容器宽度自适应字号，底部裁切（全站共享页脚） ——
const wordmarkWrap = ref(null)
const wordmarkEl = ref(null)
// 字标进入视口时自动播放特效（滚动到底部触发，不依赖鼠标悬停）
const wordmarkInView = ref(false)
let wordmarkObserver = null
function observeWordmark() {
  const wrap = wordmarkWrap.value
  if (!wrap || typeof IntersectionObserver === 'undefined') return
  wordmarkObserver = new IntersectionObserver((entries) => {
    wordmarkInView.value = entries[0]?.isIntersecting ?? false
  }, { threshold: 0.35 })
  wordmarkObserver.observe(wrap)
}
function fitWordmark() {
  const wrap = wordmarkWrap.value
  const el = wordmarkEl.value
  if (!wrap || !el) return
  // 先用基准字号量出「qingshu」的实际宽度，再按比例缩放到略宽于容器
  el.style.fontSize = '100px'
  const unit = el.getBoundingClientRect().width
  if (!unit) return
  // 始终按容器宽度撑满（略溢出两端自然裁切），保证字标 100% 宽度。
  // 不再对字号设高度上限：宽屏下上限会把字标压小、两侧留白，违背撑满效果。
  // 极端宽屏下贴底大字标可能与居中信息块交叠，改由 CSS 提升信息块层级解决。
  const size = 100 * (wrap.clientWidth * 1.04) / unit
  el.style.fontSize = size + 'px'
  // 裁切高度取接近整行，让字形（含 q/g 的下伸部）完整露出，不再被截掉下半
  const wmH = size * 0.95
  wrap.style.height = wmH + 'px'
  // 首页大屏字标 absolute 贴底：字标过高会侵入中央备案信息块。
  // 动态给信息块加下内边距，使其在字标上方留白区居中；常规视口算得 0，保持整屏正中不变。
  const footer = wrap.parentElement
  if (footer) {
    const needPad = Math.max(0, 2 * wmH + 80 - window.innerHeight)
    footer.style.setProperty('--wm-pad', Math.min(needPad, window.innerHeight * 0.55) + 'px')
  }
}

// —— 文档页返回顶部：仅在非首页、滚动超过约一屏后淡入 ——
const showBackTop = ref(false)
function onScrollForBackTop() {
  // 首页是 scroll-snap 全屏结构，不需要返回顶部
  showBackTop.value = !isHome.value && window.scrollY > window.innerHeight * 0.9
}
function scrollBackToTop() {
  window.scrollTo({ top: 0, left: 0, behavior: 'smooth' })
}

// —— 主题管理：沿用原站 data-theme 机制与 localStorage 键 ——
const THEME_KEY = 'supbose-homepage-theme'
const theme = ref('dark')
// 三态循环：深色 → 浅色 → 暖色护眼 → 深色
const THEME_ORDER = ['dark', 'light', 'warm']

function applyTheme(t) {
  if (typeof document === 'undefined') return
  document.documentElement.setAttribute('data-theme', t)
  // 浏览器/移动端地址栏主题色跟随当前主题（与 head 内联初始化脚本保持一致）
  const meta = document.querySelector('meta[name="theme-color"]')
  if (meta) {
    meta.setAttribute('content', t === 'dark' ? '#0b0f14' : t === 'warm' ? '#f4ecdc' : '#f3f4f5')
  }
}
function toggleTheme() {
  const next = THEME_ORDER[(THEME_ORDER.indexOf(theme.value) + 1) % THEME_ORDER.length]
  // View Transition 的伪元素树会让部分浏览器把滚动位置复位到 0，
  // 在快照更新前后都恢复到原位置，避免切换主题时页面跳回顶部。
  const scrollY = window.scrollY
  const restoreScroll = () => {
    if (Math.abs(window.scrollY - scrollY) > 1) {
      window.scrollTo({ top: scrollY, left: 0, behavior: 'instant' })
    }
  }
  const run = async () => {
    theme.value = next
    await nextTick()
    restoreScroll()
  }
  // 不支持 View Transition 或用户开启“减少动效”时直接切换
  const reduce =
    typeof window !== 'undefined' &&
    window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (typeof document === 'undefined' || typeof document.startViewTransition !== 'function' || reduce) {
    run()
    return
  }
  // 模糊溶解：旧主题渐糊，新主题由模糊转清晰并淡入覆盖
  const transition = document.startViewTransition(run)
  const timing = {
    duration: 900,
    easing: 'cubic-bezier(0.45, 0.05, 0.55, 0.95)'
  }
  transition.ready
    .then(() => {
      document.documentElement.animate(
        { filter: ['blur(0px)', 'blur(5px)'] },
        Object.assign({ pseudoElement: '::view-transition-old(root)' }, timing)
      )
      document.documentElement.animate(
        { filter: ['blur(8px)', 'blur(0px)'], opacity: [0, 1] },
        Object.assign({ pseudoElement: '::view-transition-new(root)' }, timing)
      )
    })
    .catch(() => {})
  transition.finished.then(restoreScroll).catch(() => {})
}

watch(theme, (t) => {
  applyTheme(t)
  localStorage.setItem(THEME_KEY, t)
})

onMounted(() => {
  // 客户端拿到真实域名，驱动页脚 Powered by / 地区按钮按站点切换
  hostname.value = window.location.hostname

  // 页脚字标：挂载后按真实宽度适配；窗口尺寸变化时重算
  fitWordmark()
  window.addEventListener('resize', fitWordmark)
  // 滚动到底部、字标进入视口时自动播放特效
  observeWordmark()

  // 返回顶部： passive 监听滚动，首次进入也计算一次（如从详情页中途刷新）
  window.addEventListener('scroll', onScrollForBackTop, { passive: true })
  onScrollForBackTop()

  // 还原用户偏好，默认深色不跟随系统
  const saved = localStorage.getItem(THEME_KEY)
  if (THEME_ORDER.includes(saved)) theme.value = saved
  applyTheme(theme.value)

  // 旧链接兼容：/#/qsm → /projects/qsm/（原 Hash 路由的已发布链接）
  // 只取 hash 内的路径与查询，忽略 location.search（hash 路由下 search 恒为空）
  if (window.location.hash.startsWith('#/')) {
    const raw = window.location.hash.slice(1)
    const [path, qs] = raw.split('?')
    if (/^\/[a-z0-9-]+$/.test(path)) {
      window.location.replace(withBase('/projects' + path + '/') + (qs ? '?' + qs : ''))
      return
    }
  }
})
onUnmounted(() => {
  window.removeEventListener('scroll', onScrollForBackTop)
  window.removeEventListener('resize', fitWordmark)
  wordmarkObserver?.disconnect()
})
</script>

<template>
  <Layout>
    <!-- 顶栏中部：首页显示分类导航；文档页显示模版式面包屑 -->
    <template #nav-bar-content-before>
      <nav v-if="isHome" class="gp-cats" aria-label="项目分类">
        <button
          v-for="f in filters"
          :key="f.key"
          class="gp-cat"
          :class="{ active: uiState.filter === f.key }"
          @click="setFilter(f.key)"
        >{{ f.label }}</button>
      </nav>
      <div v-else class="gp-crumb" aria-label="面包屑">
        <b>//</b>
        <template v-if="crumb.isProject">
          <span>projects</span>
          <span class="sep">/</span>
          <span>{{ crumb.project }}</span>
          <span v-if="crumb.page" class="sep">/</span>
          <span v-if="crumb.page">{{ crumb.page }}</span>
        </template>
        <span v-else>{{ crumb.page }}</span>
      </div>
    </template>

    <!-- 顶栏右侧：地区 / 主题切换（搜索按钮由 VitePress 默认提供，样式压成圆按钮） -->
    <template #nav-bar-content-after>
      <button
        class="gp-toggle region-toggle"
        @click="toggleRegion"
        :title="isForeignHost ? `切换到国内站点（${site.domains.cn}）` : '切换到国外站点'"
      >
        <svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true">
          <path d="M8 1a7 7 0 1 0 0 14A7 7 0 0 0 8 1Zm0 1.4c1.3 0 2.5 1.1 3.2 2.9H4.8C5.5 3.5 6.7 2.4 8 2.4ZM2.5 8c0-.5.1-1 .2-1.5h10.6c.1.5.2 1 .2 1.5a5.5 5.5 0 0 1-11 0Zm2.3 3.1h6.4C10.5 12.9 9.3 13.6 8 13.6s-2.5-.7-3.2-2.5Z" fill="currentColor"/>
        </svg>
      </button>
      <button
        class="gp-toggle"
        @click="toggleTheme"
        :title="theme === 'dark' ? '切换到浅色' : theme === 'light' ? '切换到暖色护眼' : '切换到深色'"
      >
        <span v-if="theme === 'dark'" class="icon sun">☀</span>
        <span v-else-if="theme === 'light'" class="icon warm">◐</span>
        <span v-else class="icon moon">☾</span>
      </button>
    </template>

    <!-- 移动端抽屉：VitePress nav/socialLinks 均为空，原生菜单是空白的；
         这里直接列出项目名，点击跳转对应项目页 -->
    <template #nav-screen-content-before>
      <nav class="gp-mobile-nav" aria-label="移动端项目导航">
        <div class="gp-mobile-nav-label">// 项目</div>
        <a
          v-for="p in projects"
          :key="p.id"
          class="gp-mobile-project"
          :href="projectHref(p.id)"
          @click="closeMobileMenu"
        >
          <span class="gp-mobile-project-name">{{ p.name }}</span>
          <span class="gp-mobile-project-full">{{ p.fullName }}</span>
        </a>
      </nav>
    </template>

    <!-- 页脚：C 方案居中两行布局 + 底部巨型字标（全站共享模板） -->
    <template #layout-bottom>
      <footer class="gp-footer">
        <div class="gp-foot-inner">
        <div class="gp-foot-line">
          <span>© {{ site.author }} &nbsp;·&nbsp; {{ site.name }}&nbsp;<a class="gp-foot-ver" :href="withBase('/changelog.html')" title="查看更新日志">{{ versionLabel }}</a></span>
          <span class="gp-foot-sep">·</span>
          <a v-if="site.icp" class="gp-link" :href="site.icpQueryUrl" target="_blank" rel="noopener">{{ site.icp }}</a>
          <span v-if="site.police" class="gp-foot-sep">·</span>
          <a v-if="site.police" class="gp-link" :href="policeUrl" target="_blank" rel="noopener">
            <img class="gp-beian-icon" src="/beian.png" alt="公安备案" width="15" height="15" loading="lazy" decoding="async" />
            {{ site.police }}
          </a>
        </div>
        <div class="gp-foot-line gp-foot-powered">
          <span>Powered by</span>
          <a v-if="hostname === site.domains.foreign" class="gp-link" href="https://www.netlify.com" target="_blank" rel="noopener" title="Powered by Netlify">
            <svg width="15" height="15" viewBox="0 0 38 38" fill="none" aria-hidden="true">
              <path d="M16.525 3.827 9.576 10.776h13.19l-6.24-6.95Zm-8.47 8.47L1.106 19.245h6.949v-6.948Zm2.545 18.876h14.73l-7.366-7.365-7.364 7.365ZM3.65 21.79l3.456 3.456 3.456-3.456H3.65Zm17.745 0 3.456 3.456 3.456-3.456H21.395Zm5.48-2.545 3.456-3.456h-6.949l3.493 3.456ZM22.766 3.827l-6.24 6.949h12.417l-6.177-6.95Z" fill="currentColor"/>
            </svg>
            <span>Netlify</span>
          </a>
          <a v-else-if="isGithubHost" class="gp-link" :href="site.githubUrl" target="_blank" rel="noopener" title="Powered by GitHub Pages">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
              <path d="M12 .297c-0.015 0-0.029 0.001-0.044 0.002-0.305 0.039-0.605 0.089-0.9 0.145-0.295-0.056-0.595-0.106-0.9-0.145-0.015-0.001-0.029-0.002-0.044-0.002C9.012.297 8.512.297 8 .297c-4.418 0-8 3.582-8 8 0 3.535 2.292 6.533 5.473 7.597 0.4 0.073 0.547-0.173 0.547-0.385 0-0.19-0.008-0.82-0.012-1.49-2.226 0.484-2.695-1.073-2.695-1.073-0.364-0.924-0.89-1.17-0.89-1.17-0.725-0.496 0.056-0.486 0.056-0.486 0.802 0.057 1.225 0.824 1.225 0.824 0.714 1.223 1.874 0.87 2.33 0.665 0.072-0.517 0.28-0.87 0.508-1.07-1.777-0.202-3.645-0.888-3.645-3.954 0-0.873 0.312-1.587 0.823-2.147-0.082-0.202-0.357-1.015 0.077-2.117 0 0 0.67-0.214 2.197 0.82 0.637-0.177 1.32-0.265 2.003-0.268 0.682 0.003 1.365 0.09 2.003 0.268 1.526-1.034 2.197-0.82 2.197-0.82 0.435 1.102 0.16 1.915 0.078 2.117 0.512 0.56 0.822 1.274 0.822 2.147 0 3.073-1.87 3.75-3.653 3.947 0.287 0.247 0.543 0.735 0.543 1.482 0 1.07-0.01 1.933-0.01 2.195 0 0.213 0.143 0.462 0.55 0.384 3.18-1.064 5.47-4.06 5.47-7.596 0-4.418-3.582-8-8-8z"/>
            </svg>
            <span>GitHub Pages</span>
          </a>
          <a v-else class="gp-link" href="https://cloud.tencent.com/product/teo" target="_blank" rel="noopener" title="Powered by Tencent EdgeOne">
            <svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true">
              <path d="M8 1a7 7 0 1 0 0 14A7 7 0 0 0 8 1Zm0 1.4c1.3 0 2.5 1.1 3.2 2.9H4.8C5.5 3.5 6.7 2.4 8 2.4ZM2.5 8c0-.5.1-1 .2-1.5h10.6c.1.5.2 1 .2 1.5a5.5 5.5 0 0 1-11 0Zm2.3 3.1h6.4C10.5 12.9 9.3 13.6 8 13.6s-2.5-.7-3.2-2.5Z" fill="currentColor"/>
            </svg>
            <span>EdgeOne</span>
          </a>
        </div>
        </div>
        <!-- 底部巨型渐变字标：装饰性，不参与语义；宽度由 fitWordmark 按容器自适应 -->
        <div class="gp-wordmark-wrap" :class="{ 'is-inview': wordmarkInView }" ref="wordmarkWrap" aria-hidden="true">
          <span class="gp-wordmark" ref="wordmarkEl" data-text="qingshu">qingshu</span>
        </div>
      </footer>
      <RegionPrompt />
      <!-- 文档页返回顶部：滚动超过一屏后淡入，首页不显示 -->
      <Transition name="gp-btt">
        <button
          v-if="showBackTop"
          class="gp-back-top"
          type="button"
          title="返回顶部"
          aria-label="返回顶部"
          @click="scrollBackToTop"
        >
          <svg width="18" height="18" viewBox="0 0 16 16" fill="none" aria-hidden="true">
            <path d="M8 3.5 3 8.5l.9.9L8 5.3l4.1 4.1.9-.9-5-5Z" fill="currentColor"/>
            <path d="M7.3 5.8h1.4v6.4H7.3V5.8Z" fill="currentColor"/>
          </svg>
        </button>
      </Transition>
    </template>
  </Layout>
</template>

<style scoped lang="scss">
/* —— 顶栏中部：分类导航（绝对定位居中，脱离 VitePress 的 flex-end 流） —— */
.gp-cats {
  position: absolute;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: var(--sp-4);
  padding: var(--sp-4);
  border-radius: var(--radius-2xl);
  background: var(--bg-elev);
  border: 1px solid var(--border);
}
.gp-cat {
  font-size: var(--fs-sm-2);
  color: var(--text-dim);
  background: transparent;
  border: none;
  padding: var(--sp-6) 15px;
  border-radius: 9px;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.2s;

  &:hover {
    color: var(--text);
  }

  &.active {
    background: var(--bg-hover);
    color: var(--accent);
    font-weight: 600;
  }
}
/* —— 顶栏中部：文档页面包屑（模版 .crumb：等宽小字 + 电青 // 与 / 分隔） —— */
.gp-crumb {
  display: flex;
  align-items: center;
  gap: var(--sp-8);
  margin-left: 14px;
  font-family: var(--font-mono, "Cascadia Code", Consolas, monospace);
  font-size: var(--fs-sm);
  letter-spacing: 0.04em;
  color: var(--text-mute);
  white-space: nowrap;
  overflow: hidden;

  b {
    color: var(--accent);
    font-weight: 500;
  }

  .sep {
    color: var(--border-strong);
  }
}
@media (max-width: 720px) {
  /* 项目详情页头部已有大标题，移动端顶栏不再重复显示面包屑 */
  .gp-crumb {
    display: none;
  }
}

@media (max-width: 960px) {
  .gp-cats {
    display: none;
  }
}

/* —— 搜索按钮归位到右侧按钮组（设计稿：搜索 / 地区 / 主题 三枚圆按钮并排）——
   VitePress 默认给 .VPNavBarSearch 加了 flex-grow:1 + padding-left，
   会把搜索按钮顶到右侧区域最左端；清掉后它自然收拢到 after 插槽按钮左侧。 */
:global(.VPNavBar .VPNavBarSearch.search) {
  flex-grow: 0;
  padding-left: 0;
}

/* —— 搜索按钮压成圆形图标按钮（对齐设计稿右侧） —— */
:global(.VPNavBar .VPNavBarSearch .DocSearch-Button) {
  width: 34px;
  height: 34px;
  min-width: 34px;
  margin: 0 0 0 4px;
  padding: 0;
  border: 1px solid var(--border);
  border-radius: var(--radius-full);
  background: var(--bg-elev);
  justify-content: center;
}
:global(.VPNavBar .DocSearch-Button-Placeholder),
:global(.VPNavBar .DocSearch-Button-Keys) {
  display: none;
}
/* VitePress 在 ≥768px 给图标加了 top:1px + margin-right:8px（本为旁边的 Search 文字留位），
   文字/快捷键隐藏后这 8px 会把图标顶离圆心，归零并改回 16px 保证真正居中 */
:global(.VPNavBar .DocSearch-Button .DocSearch-Search-Icon) {
  top: 0;
  margin-right: 0;
  width: 16px;
  height: 16px;
  color: var(--text-dim);
}
:global(.VPNavBar .DocSearch-Button:hover) {
  border-color: var(--accent);
  box-shadow: none;
  background: var(--accent-dim);
}

.gp-toggle {
  width: 32px;
  height: 32px;
  border-radius: var(--radius-full);
  border: 1px solid var(--border);
  background: var(--bg-elev);
  color: var(--text-dim);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  transition: all 0.18s;
  flex-shrink: 0;
  margin-left: 8px;
  vertical-align: middle;

  .icon {
    font-size: var(--fs-lg);
    line-height: 1;
    display: block;
  }

  .sun {
    color: var(--warn);
  }

  .moon {
    color: var(--icon-moon);
  }

  &:hover {
    border-color: var(--accent);
    color: var(--accent);
    background: var(--accent-dim);
  }

  &:active {
    transform: scale(0.92);
  }
}

/* —— 移动端抽屉项目导航：装进 VitePress 空白的 nav-screen —— */
.gp-mobile-nav {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding-top: 4px;
}
.gp-mobile-nav-label {
  font-family: var(--font-mono);
  font-size: var(--fs-xs);
  letter-spacing: 0.08em;
  color: var(--text-mute);
  padding: 0 12px 10px;
}
.gp-mobile-project {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  min-height: 44px;
  padding: 10px 12px;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  color: var(--text);
  text-decoration: none;
  transition: background 0.18s, border-color 0.18s;

  &:hover {
    background: var(--bg-elev);
    border-color: var(--border);
  }
}
.gp-mobile-project-name {
  font-size: var(--fs-base);
  font-weight: 600;
}
.gp-mobile-project-full {
  font-size: var(--fs-sm-2);
  color: var(--text-mute);
  white-space: nowrap;
}

/* —— 页脚：两行居中备案信息 + 底部巨型渐变字标 ——
   信息块 flex:1 吸收剩余高度并居中，字标带固定在最底；首页 100vh 吸附屏与文档页矮页脚都适用 */
.gp-footer {
  position: relative;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  /* 用 text-dim 而非 text-mute：12px 小字在深色底上需要更高对比度 */
  color: var(--text-dim);
  font-size: var(--fs-xs-2);
  line-height: 1.9;
  letter-spacing: 0;
}
.gp-foot-inner {
  position: relative;
  z-index: 1;
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--sp-28) 24px var(--sp-16);
}
/* 首页大屏：页脚独占一屏（100vh 吸附屏），备案信息块需在整屏垂直水平居中；
   让字标脱离流贴底，信息块 flex:1 占满整屏即自然居中。
   条件与 06-components.scss 的 min-height:100vh 一致：矮屏/窄屏页脚非整屏，
   字标须回到流式，否则 absolute 脱离流后底部被 overflow:hidden 裁掉、信息块重叠 */
@media (min-width: 961px) and (min-height: 721px) {
  html:has(.Layout.home-bento) .gp-wordmark-wrap {
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
  }
  /* 字标贴底过高时，信息块上移到字标上方留白区（--wm-pad 由 fitWordmark 按字标高度算） */
  html:has(.Layout.home-bento) .gp-foot-inner {
    padding-bottom: var(--wm-pad, 0px);
  }
}
.gp-foot-line {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
  gap: 0 6px;
}
.gp-foot-sep {
  color: var(--text-dim);
}
.gp-foot-ver {
  font-family: var(--font-mono, ui-monospace, SFMono-Regular, Menlo, monospace);
  color: inherit;
  text-decoration: none;
}
.gp-link {
  display: inline-flex;
  align-items: center;
  gap: var(--sp-5);
  color: var(--text-dim);
  text-decoration: none;
  transition: color 0.18s;

  svg {
    display: block;
    flex: none;
  }

  /* 公安备案图标：PNG 徽标，深色底上保持清晰，垂直居中不挤压行高 */
  .gp-beian-icon {
    display: block;
    flex: none;
    width: 15px;
    height: 15px;
    object-fit: contain;
  }

  &:hover {
    color: var(--accent);
  }
}

/* —— 页脚巨型字标：青→蓝→紫横向渐变 + 颗粒质感 + 底部裁切 ——
   站点电青配色，装饰性（aria-hidden），不随主题切换；字号/裁切高度由 fitWordmark 按容器宽度设定 */
.gp-wordmark-wrap {
  position: relative;
  flex: none;
  width: 100%;
  overflow: hidden;
  line-height: 0.95;
  /* 淡出只作用于最底部一小段，不再吃掉字母主体 */
  -webkit-mask-image: linear-gradient(to bottom, #000 86%, transparent 100%);
  mask-image: linear-gradient(to bottom, #000 86%, transparent 100%);
}
.gp-wordmark {
  position: relative;
  display: block;
  width: max-content;
  max-width: none;
  white-space: nowrap;
  font-family: Impact, "Arial Narrow Bold", sans-serif;
  font-weight: 900;
  letter-spacing: -0.02em;
  /* 方案13 暗涌擦亮：暗色字身（全暗调，不刺眼），静态即为最终色调 */
  background: linear-gradient(96deg, #223c45 0%, #2c4553 50%, #333d52 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  user-select: none;

  /* 暗冷微光擦亮层：比字身略亮的暗青，从左往右缓缓擦过后归零；默认收起不显示 */
  &::before {
    content: attr(data-text);
    position: absolute;
    inset: 0;
    background-image: linear-gradient(96deg, #476673 0%, #54657f 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    clip-path: inset(0 100% 0 0);
    pointer-events: none;
  }

  /* 颗粒层：同文字形状裁切噪点，overlay 混入渐变，制造磨砂质感 */
  &::after {
    content: attr(data-text);
    position: absolute;
    inset: 0;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='180' height='180'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.72'/%3E%3C/svg%3E");
    background-size: 180px 180px;
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    opacity: 0.5;
    mix-blend-mode: overlay;
    pointer-events: none;
  }
}

/* 方案13 暗涌擦亮：滚动到底部（字标进入视口）时三层动画叠加——
   ① 字身整体明度极慢呼吸；② 暗冷微光从左缓缓擦亮；③ 颗粒流动活化磨砂质感。
   静态时三层不动、外观与暗色字身一致；hover 作补充 */
.gp-wordmark-wrap.is-inview .gp-wordmark,
.gp-wordmark-wrap:hover .gp-wordmark {
  animation: gp-wordmark-breath 4.2s ease-in-out infinite;
}
/* 浅色 / 暖色主题：字身与擦亮层加深，避免浅底上过淡难辨。
   注意 Vue scoped 下 :global() 只包首段会截断后续选择器，须整体包裹；
   同理，嵌套在 .gp-wordmark 内的 `html[...] &` 会被编译成裸 html 选择器，
   把渐变刷到整个 html 上，因此这些覆盖必须写成顶层全路径选择器。 */
:global(html[data-theme="light"] .gp-wordmark) {
  /* 只能覆写 background-image：用 background 简写会把基础样式的
     background-clip: text 重置为 border-box，渐变会铺满整个字标盒子形成深青底带 */
  background-image: linear-gradient(96deg, #16323c 0%, #1d3644 50%, #222c3d 100%);
}
:global(html[data-theme="light"] .gp-wordmark::before) {
  background-image: linear-gradient(96deg, #2a4a57 0%, #33485c 100%);
}
:global(html[data-theme="warm"] .gp-wordmark) {
  background-image: linear-gradient(96deg, #3d3427 0%, #46392a 50%, #3e3a30 100%);
}
:global(html[data-theme="warm"] .gp-wordmark::before) {
  background-image: linear-gradient(96deg, #5a4c37 0%, #63513c 100%);
}

/* 浅色 / 暖色：浅底上抬高低谷透明度，避免呼吸到 0.2 时淡到看不见。
   注意 Vue scoped 下 :global() 只包首段会截断后续类选择器，须整体包裹。 */
:global(html[data-theme="light"] .gp-wordmark-wrap.is-inview .gp-wordmark),
:global(html[data-theme="light"] .gp-wordmark-wrap:hover .gp-wordmark),
:global(html[data-theme="warm"] .gp-wordmark-wrap.is-inview .gp-wordmark),
:global(html[data-theme="warm"] .gp-wordmark-wrap:hover .gp-wordmark) {
  animation-name: gp-wordmark-breath-light;
}
.gp-wordmark-wrap.is-inview .gp-wordmark::before,
.gp-wordmark-wrap:hover .gp-wordmark::before {
  animation: gp-wordmark-wipe 3.4s ease-in-out infinite;
}
.gp-wordmark-wrap.is-inview .gp-wordmark::after,
.gp-wordmark-wrap:hover .gp-wordmark::after {
  animation: gp-wordmark-grain 2.4s steps(5) infinite;
}
/* 明度缓慢起伏：亮 → 半隐 → 亮，营造忽隐忽现的沉静感 */
@keyframes gp-wordmark-breath {
  0%, 100% { opacity: 0.6; }
  50%      { opacity: 0.2; }
}
/* 浅色 / 暖色主题：浅底上字标不能淡到看不见，抬高呼吸区间下限 */
@keyframes gp-wordmark-breath-light {
  0%, 100% { opacity: 0.85; }
  50%      { opacity: 0.5; }
}
/* 暗冷微光从左侧擦亮到整行，停一拍后归零重来 */
@keyframes gp-wordmark-wipe {
  0%       { clip-path: inset(0 100% 0 0); }
  55%, 100% { clip-path: inset(0 0 0 0); }
}
@keyframes gp-wordmark-grain {
  0%   { background-position: 0 0; }
  100% { background-position: 180px 180px; }
}

/* 尊重系统「减少动态效果」偏好：不播放动画，保持静态字标 */
@media (prefers-reduced-motion: reduce) {
  .gp-wordmark-wrap.is-inview .gp-wordmark,
  .gp-wordmark-wrap:hover .gp-wordmark,
  .gp-wordmark-wrap.is-inview .gp-wordmark::before,
  .gp-wordmark-wrap:hover .gp-wordmark::before,
  .gp-wordmark-wrap.is-inview .gp-wordmark::after,
  .gp-wordmark-wrap:hover .gp-wordmark::after {
    animation: none;
  }
}

/* —— 文档页返回顶部：右下角固定圆钮，沿用顶栏 gp-toggle 工业风 —— */
.gp-back-top {
  position: fixed;
  right: 24px;
  bottom: 28px;
  z-index: 40;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  padding: 0;
  border: 1px solid var(--border-strong);
  border-radius: 50%;
  background: var(--bg-elev);
  color: var(--accent);
  cursor: pointer;
  box-shadow: 0 4px 18px var(--shadow-modal, rgba(0, 0, 0, 0.35));
  transition: background 0.18s, border-color 0.18s, color 0.18s, transform 0.18s;

  svg {
    display: block;
    flex: none;
  }

  &:hover {
    background: var(--accent-dim);
    border-color: var(--accent);
    transform: translateY(-2px);
  }

  &:active {
    transform: translateY(0);
  }

  &:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 3px;
  }
}
/* 淡入淡出 + 轻微上浮 */
.gp-btt-enter-active,
.gp-btt-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}
.gp-btt-enter-from,
.gp-btt-leave-to {
  opacity: 0;
  transform: translateY(8px);
}

@media (max-width: 720px) {
  .gp-back-top {
    right: 16px;
    bottom: 20px;
    width: 40px;
    height: 40px;
  }
}
</style>
