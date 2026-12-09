<script setup>
import { projects, navCategories } from '../../config/site'
import ProjectIcon from '../ProjectIcon.vue'
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
const router = useRouter()
const activeCat = ref(null)
const filteredProjects = computed(() => {
  if (!activeCat.value) return projects
  return projects.filter(p => activeCat.value.ids.includes(p.id))
})
</script>

<template>
  <div class="sider-layout fade-up">
    <!-- 侧边栏 -->
    <aside class="sider">
      <div class="sider-brand">
        <span class="dot">●</span>
        <div class="brand-text">
          <div class="brand-logo mono">projects</div>
          <div class="brand-sub mono">home / v0.1</div>
        </div>
      </div>

      <nav class="sider-nav">
        <div class="nav-item" :class="{active: !activeCat}" @click="activeCat = null">
          <span class="nav-ico">▦</span>
          <span class="nav-label">全部项目</span>
          <span class="nav-count mono">{{ projects.length }}</span>
        </div>
        <div
          v-for="cat in navCategories"
          :key="cat.name"
          class="nav-item"
          :class="{active: activeCat?.name === cat.name}"
          @click="activeCat = cat"
        >
          <span class="nav-ico">{{ cat.icon }}</span>
          <span class="nav-label">{{ cat.name }}</span>
          <span class="nav-count mono">{{ cat.ids.length }}</span>
        </div>
      </nav>

      <div class="sider-foot mono">
        <span>© projects</span>
      </div>
    </aside>

    <!-- 主区 -->
    <main class="sider-main">
      <div class="main-header">
        <div class="mono breadcrumb">
          <span>// projects</span>
          <span class="sep">›</span>
          <span>projects</span>
          <span class="sep">›</span>
          <span class="cur">{{ activeCat ? activeCat.name : '全部' }}</span>
        </div>
        <h1 class="main-title">{{ activeCat ? activeCat.name : '全部项目' }}</h1>
        <div class="main-sub">{{ filteredProjects.length }} 个项目 · 点击进入详情</div>
      </div>

      <div class="main-list">
        <div
          v-for="(p, i) in filteredProjects"
          :key="p.id"
          class="row-item"
          :style="{ '--row-accent': p.accent, animationDelay: `${i * 0.04}s` }"
          @click="router.push('/' + p.id)"
        >
          <div class="row-emoji" :style="{background: p.accent + '20', color: p.accent}"><ProjectIcon :icon="p.icon" :size="22" /></div>
          <div class="row-info">
            <div class="row-top">
              <span class="row-name">{{ p.name }}</span>
              <span class="row-full">· {{ p.fullName }}</span>
            </div>
            <div class="row-desc">{{ p.desc }}</div>
            <div class="row-tags mono">
              <span v-for="t in p.tags" :key="t">{{ t }}</span>
            </div>
          </div>
          <div class="row-arrow" :style="{color: p.accent}">→</div>
        </div>
      </div>
    </main>
  </div>
</template>

<style lang="less" scoped>
.sider-layout {
  display: flex;
  min-height: 100vh;
}

.sider {
  width: 220px;
  flex-shrink: 0;
  background: var(--bg-elev);
  border-right: 1px solid var(--border);
  padding: 20px 0;
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 0;
  height: 100vh;
  overflow-y: auto;
}

.sider-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 20px 20px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 12px;

  .dot { color: var(--accent); font-size: 18px; }
  .brand-logo { font-size: 14px; font-weight: 700; color: var(--text); letter-spacing: 0.02em; }
  .brand-sub { font-size: 10px; color: var(--text-mute); letter-spacing: 0.05em; }
}

.sider-nav { flex: 1; padding: 0 10px; }

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: 6px;
  font-size: 13px;
  color: var(--text-dim);
  cursor: pointer;
  transition: all 0.15s;
  margin-bottom: 2px;

  .nav-ico { width: 20px; text-align: center; font-size: 14px; }
  .nav-label { flex: 1; }
  .nav-count { font-size: 11px; color: var(--text-mute); }

  &:hover {
    background: var(--bg-hover);
    color: var(--text);
  }
  &.active {
    background: var(--accent-dim);
    color: var(--accent);
    .nav-count { color: var(--accent); }
  }
}

.sider-foot {
  padding: 14px 20px;
  border-top: 1px solid var(--border);
  font-size: 10.5px;
  color: var(--text-mute);
  letter-spacing: 0.05em;
}

.sider-main {
  flex: 1;
  padding: 32px 40px 100px;
}

.main-header {
  padding-bottom: 24px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 24px;
}

.breadcrumb { font-size: 11px; color: var(--text-mute); margin-bottom: 12px; letter-spacing: 0.05em; }
.breadcrumb .sep { margin: 0 6px; color: var(--border-strong); }
.breadcrumb .cur { color: var(--accent); }

.main-title { font-size: 2em; font-weight: 700; margin-bottom: 6px; letter-spacing: -0.02em; }
.main-sub { font-size: 13px; color: var(--text-dim); }

.main-list { display: flex; flex-direction: column; gap: 8px; }

.row-item {
  display: grid;
  grid-template-columns: 48px 1fr auto;
  gap: 18px;
  align-items: center;
  padding: 14px 18px;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.18s ease;
  animation: rowFade 0.4s ease both;
  position: relative;
  overflow: hidden;

  &::before {
    content: "";
    position: absolute; left: 0; top: 0; bottom: 0;
    width: 3px;
    background: var(--row-accent);
    transform: scaleY(0.4);
    transition: transform 0.2s;
  }

  &:hover {
    border-color: var(--row-accent);
    background: var(--bg-hover);
    transform: translateX(2px);
    &::before { transform: scaleY(1); }
  }
}

.row-emoji {
  width: 48px; height: 48px;
  display: flex; align-items: center; justify-content: center;
  border-radius: 8px;
  font-size: 22px;
}

.row-info { min-width: 0; }
.row-top { margin-bottom: 4px; }
.row-name { font-size: 14.5px; font-weight: 600; color: var(--text); }
.row-full { font-size: 13px; color: var(--text-dim); }
.row-desc { font-size: 12.5px; color: var(--text-dim); margin-bottom: 6px; }
.row-tags { font-size: 10.5px; color: var(--text-mute); display: flex; gap: 8px; }
.row-arrow { font-size: 18px; transition: transform 0.2s; }

@keyframes rowFade {
  from { opacity: 0; transform: translateY(10px); }
  to   { opacity: 1; transform: translateY(0); }
}

@media (max-width: 720px) {
  .sider { width: 60px; padding: 10px 0; }
  .sider-brand { flex-direction: column; padding: 0 8px 10px; }
  .brand-text { display: none; }
  .nav-label, .nav-count { display: none; }
  .nav-item { justify-content: center; padding: 10px; }
  .sider-foot { display: none; }
  .sider-main { padding: 20px; }
}
</style>
