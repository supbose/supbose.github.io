<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import LayoutA from './layouts/LayoutA.vue'
import LayoutB from './layouts/LayoutB.vue'
import LayoutC from './layouts/LayoutC.vue'
import LayoutD from './layouts/LayoutD.vue'

const route = useRoute()
const router = useRouter()

// —— 风格切换：根据 URL query 渲染对应 layout ——
const styleMap = { a: LayoutA, b: LayoutB, c: LayoutC, d: LayoutD }
const currentLayout = computed(() => styleMap[route.query.style] || null)

const projects = ref([
  { id: 'qsm',        name: 'QSM · 聚合音乐',       short: '聚合多音源，一站式搜索 / 播放 / 下载',                     tags: ['桌面端', 'Windows', 'Tauri'],        accent: '#22d3ee' },
  { id: 'launcher',   name: '通用启动器 Launcher',   short: '下载安装 + 自更新 + 必要库检测',                           tags: ['桌面端', 'Windows', 'Rust'],         accent: '#4ade80' },
  { id: 'qsplayer',   name: 'qsPlayer',             short: '基于 libmpv 的播放器 · 转码 · 裁剪 · 加密',                tags: ['桌面端', 'Windows', 'Rust'],         accent: '#fbbf24' },
  { id: 'navpanel',   name: 'NavPanel',             short: '自建导航面板 · 多用户 · 访客只读 · Docker 一键部署',       tags: ['Web', 'Linux', 'Docker'],            accent: '#c084fc' },
  { id: 'innokit',    name: 'inno-kit',             short: '图形化 Windows 安装包制作 · 配置集中 · 一键打包',          tags: ['工具', 'Windows', '安装器'],         accent: '#fb923c' },
  { id: 'qsc',        name: '青数安全中心 qsc',     short: 'Android TOTP 验证器 · 应用锁 · 加密备份',                 tags: ['移动端', 'Android', '安全'],         accent: '#f87171' },
  { id: 'rbump',      name: 'rbump',                short: '企业级版本管理 · 零 Node 依赖 · Monorepo 支持',            tags: ['CLI', 'Rust', '工具'],               accent: '#93c5fd' },
  { id: 'uikit',      name: 'ui-kit',               short: '基于 egui 的 52 个 UI 组件 · 令牌化主题',                  tags: ['组件库', 'Rust', 'egui'],            accent: '#67e8f9' }
])

const keyword = ref('')
const mounted = ref(false)

const filtered = computed(() => {
  if (!keyword.value.trim()) return projects.value
  const kw = keyword.value.toLowerCase().trim()
  return projects.value.filter(p =>
    p.name.toLowerCase().includes(kw) ||
    p.short.toLowerCase().includes(kw) ||
    p.tags.some(t => t.toLowerCase().includes(kw))
  )
})

function go(id) {
  router.push(`/${id}`)
}

onMounted(() => { mounted.value = true })

// —— 使用场景速览（面向终端用户） ——
const scenes = [
  { icon: '🎵', title: '聚合音乐',       desc: '多音源搜索 · 一键下载 · 在线播放',            link: 'qsm' },
  { icon: '🎬', title: '播放器 + 转码',  desc: 'libmpv 硬解 · ffmpeg 转码压缩 · 视频裁剪',   link: 'qsplayer' },
  { icon: '🛡️', title: 'TOTP 验证器',   desc: 'Android 动态验证码 · 应用锁 · 加密备份',      link: 'qsc' },
  { icon: '🔖', title: '自建导航面板',  desc: '分组管理 · 访客只读 · Docker 一键部署',       link: 'navpanel' },
  { icon: '🚀', title: '通用启动器',    desc: '自更新 · 必要库检测 · 一键安装',              link: 'launcher' },
  { icon: '📦', title: 'Windows 安装包', desc: '图形化配置 · Inno Setup 打包',              link: 'innokit' },
  { icon: '🔢', title: '版本管理工具',  desc: '零 Node 依赖 · Monorepo 支持',               link: 'rbump' },
  { icon: '🧩', title: 'UI 组件库',     desc: 'egui · 52 组件 · 令牌化主题',                link: 'uikit' }
]

// —— 功能分类索引 ——
const categories = [
  {
    name: '播放 / 媒体',
    items: [
      { label: 'mpv 硬解播放器', id: 'qsplayer' },
      { label: '视频裁剪',      id: 'qsplayer' },
      { label: '视频转码压缩',  id: 'qsplayer' },
      { label: '加密视频容器',  id: 'qsplayer' }
    ]
  },
  {
    name: '音乐 / 下载',
    items: [
      { label: '多音源搜索',   id: 'qsm' },
      { label: '歌单解析',     id: 'qsm' },
      { label: '音源测速',     id: 'qsm' },
      { label: '批量下载',     id: 'qsm' }
    ]
  },
  {
    name: '安全 / 身份',
    items: [
      { label: 'TOTP 动态码',  id: 'qsc' },
      { label: '应用锁',       id: 'qsc' },
      { label: '加密备份',     id: 'qsc' },
      { label: '扫码确认登录', id: 'qsc' }
    ]
  },
  {
    name: '工具 / 自动化',
    items: [
      { label: '启动器自更新', id: 'launcher' },
      { label: '安装包制作',   id: 'innokit' },
      { label: '版本号管理',   id: 'rbump' },
      { label: 'Git Tag 发布', id: 'rbump' }
    ]
  }
]
</script>

<template>
  <!-- 选定风格 → 直接渲染对应 layout -->
  <component v-if="currentLayout" :is="currentLayout" />

  <!-- 默认风格：工业列表 -->
  <div v-else class="home" :class="{ ready: mounted }">
    <div class="page-container">

      <!-- Hero -->
      <section class="hero fade-up">
        <div class="hero-meta mono">
          <span>// supbose / home</span>
          <span class="dot">·</span>
          <span class="count">{{ projects.length }} projects</span>
          <span class="dot">·</span>
          <span class="accent">v0.1.0</span>
        </div>
        <h1 class="hero-title">项目使用指南</h1>
        <p class="hero-sub">
          个人开发的工具与应用集合，涵盖桌面端、Web、移动端与命令行。
          面向终端用户的功能介绍、操作流程与使用示例。
        </p>
      </section>

      <!-- 搜索 -->
      <section class="search fade-up">
        <div class="search-inner">
          <span class="mono search-prompt">λ</span>
          <input
            v-model="keyword"
            type="text"
            placeholder="搜索项目名 / 描述 / 标签 ..."
          />
          <span class="search-hint mono">ESC</span>
        </div>
      </section>

      <!-- 项目列表 -->
      <section class="list-section">
        <h2 class="section-title fade-up">ARCHITECTURE · 项目</h2>

        <TransitionGroup name="list">
          <div
            v-for="(p, i) in filtered"
            :key="p.id"
            class="project-row fade-up"
            :style="{ animationDelay: `${0.05 * (i + 3)}s` }"
            @click="go(p.id)"
          >
            <span class="row-num">{{ String(i + 1).padStart(2, '0') }}</span>
            <div class="row-main">
              <div class="row-title">{{ p.name }}</div>
              <div class="row-desc">{{ p.short }}</div>
              <div class="row-tags">
                <span v-for="t in p.tags" :key="t" class="tag-chip">{{ t }}</span>
              </div>
            </div>
            <span class="row-action mono">view →</span>
          </div>
        </TransitionGroup>

        <div v-if="filtered.length === 0" class="empty-row">
          <span class="mono text-mute">// no matches for "{{ keyword }}"</span>
        </div>
      </section>

      <!-- 使用场景速览 -->
      <section class="scene-section">
        <h2 class="section-title">SCENES · 使用场景速览</h2>
        <div class="scene-grid">
          <div
            v-for="(s, i) in scenes"
            :key="s.title"
            class="scene-card fade-up"
            :style="{ animationDelay: `${0.03 * i}s` }"
            @click="s.link && go(s.link)"
          >
            <div class="scene-num mono">0{{ i + 1 }}</div>
            <div class="scene-icon">{{ s.icon }}</div>
            <div class="scene-title">{{ s.title }}</div>
            <div class="scene-desc">{{ s.desc }}</div>
            <div v-if="s.link" class="scene-link mono">view →</div>
          </div>
        </div>
      </section>

      <!-- 功能分类索引 -->
      <section class="cat-section">
        <h2 class="section-title">INDEX · 功能分类</h2>
        <div class="cat-list">
          <div v-for="cat in categories" :key="cat.name" class="cat-row">
            <span class="cat-name mono">// {{ cat.name }}</span>
            <div class="cat-items">
              <span
                v-for="item in cat.items"
                :key="item.id"
                class="cat-chip mono"
                :class="{ clickable: item.id }"
                @click="item.id && go(item.id)"
              >{{ item.label }}</span>
            </div>
          </div>
        </div>
      </section>

    </div>
  </div>
</template>

<style lang="less" scoped>
.home { padding-top: 12px; }

// —— Hero ——
.hero {
  padding: 48px 0 32px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 32px;
}

.hero-meta {
  font-size: 12px;
  color: var(--text-mute);
  letter-spacing: 0.04em;
  margin-bottom: 20px;
  display: flex;
  gap: 10px;
  align-items: center;

  .dot { color: var(--border-strong); }
  .count { color: var(--text-dim); }
  .accent { color: var(--accent); }
}

.hero-title {
  font-size: 2.8em;
  font-weight: 700;
  letter-spacing: -0.025em;
  margin-bottom: 14px;
  line-height: 1.1;
}

.hero-sub {
  max-width: 640px;
  font-size: 14.5px;
  color: var(--text-dim);
  line-height: 1.7;
}

// —— 搜索：更突出的容器 + 与 Hero 之间加分节 ——
.search { margin-bottom: 28px; }
.search-inner {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 20px;
  background: var(--bg-elev-2);
  border: 1px solid var(--border);
  border-radius: 6px;
  transition: all 0.2s;

  &:focus-within {
    border-color: var(--accent);
    box-shadow: 0 0 0 2px var(--accent-dim);
  }

  .search-prompt { color: var(--accent); font-size: 16px; font-weight: 700; }
  .search-hint {
    color: var(--text-mute);
    font-size: 10.5px;
    padding: 1px 6px;
    border: 1px solid var(--border);
    border-radius: 3px;
  }

  input {
    flex: 1;
    background: transparent;
    border: none;
    outline: none;
    color: var(--text);
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 13.5px;

    &::placeholder { color: var(--text-mute); }
  }
}

// —— 列表 ——
.list-section { margin-bottom: 32px; }

.empty-row {
  padding: 40px;
  text-align: center;
  background: var(--bg-elev);
  border: 1px dashed var(--border);
  border-radius: var(--radius-sm);
}

// —— 场景速览卡片 ——
.scene-section { margin-bottom: 32px; }
.scene-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
}
.scene-card {
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 22px 22px 18px;
  cursor: pointer;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;

  // 默认就有一条淡色顶边，区分不同项目
  &::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: var(--accent);
    opacity: 0.35;
    transition: opacity 0.2s;
  }

  &:hover {
    background: var(--bg-hover);
    border-color: var(--border-strong);
    transform: translateY(-3px);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);

    &::before { opacity: 1; }
    .scene-num { color: var(--accent); }
    .scene-link { color: var(--accent); transform: translateX(4px); }
  }

  .scene-num {
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 10.5px;
    color: var(--text-mute);
    margin-bottom: 12px;
    letter-spacing: 0.12em;
    transition: color 0.18s;
  }
  .scene-icon { font-size: 26px; margin-bottom: 8px; }
  .scene-title { font-size: 15px; font-weight: 600; color: var(--text); margin-bottom: 5px; letter-spacing: 0.01em; }
  .scene-desc { font-size: 12.5px; color: var(--text-dim); line-height: 1.6; margin-bottom: 14px; }
  .scene-link {
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 11px;
    color: var(--text-mute);
    transition: all 0.18s;
  }
}

// —— 功能分类索引 ——
.cat-section { margin-bottom: 32px; }
.cat-list {
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 6px;
  overflow: hidden;
}
.cat-row {
  display: grid;
  grid-template-columns: 160px 1fr;
  gap: 16px;
  align-items: center;
  padding: 14px 22px;
  border-bottom: 1px solid var(--border);

  &:last-child { border-bottom: none; }

  .cat-name { color: var(--accent); font-size: 12px; letter-spacing: 0.05em; }
  .cat-items { display: flex; flex-wrap: wrap; gap: 8px; }
}
.cat-chip {
  font-size: 12.5px;
  padding: 4px 14px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 14px;  // pill 形状
  color: var(--text-dim);
  transition: all 0.18s;

  &.clickable {
    cursor: pointer;
    &:hover {
      color: var(--accent);
      border-color: var(--accent);
      background: var(--accent-dim);
      transform: translateY(-1px);
    }
  }
}

.list-enter-active,
.list-leave-active { transition: all 0.25s ease; }
.list-enter-from { opacity: 0; transform: translateY(8px); }
.list-leave-to   { opacity: 0; transform: translateY(-6px); }

@media (max-width: 640px) {
  .hero { padding: 32px 0 20px; }
  .hero-title { font-size: 2em; }
  .cat-row { grid-template-columns: 1fr; gap: 10px; align-items: start; }
  .scene-grid { grid-template-columns: 1fr; }
}
</style>
