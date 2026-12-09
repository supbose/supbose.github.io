<script setup>
import { withBase } from 'vitepress'
import { site, projects, homeCategories } from '../data/site.js'

// 使用场景速览：由 projects 派生，图标与文案统一走 site.js
const scenes = projects.map(p => ({ icon: p.icon, title: p.fullName, desc: p.desc, link: p.id }))

const href = id => withBase('/projects/' + id + '/')
</script>

<template>
  <div class="home-page">
    <!-- Hero -->
    <section class="hero fade-up">
      <div class="hero-meta mono">
        <span>// projects / home</span>
        <span class="dot">·</span>
        <span class="count">{{ projects.length }} projects</span>
        <span class="dot">·</span>
        <span class="accent">v{{ site.version }}</span>
      </div>
      <h1 class="hero-title">项目使用指南</h1>
      <p class="hero-sub">
        个人开发的工具与应用集合，涵盖桌面端、Web、移动端与命令行。
        面向终端用户的功能介绍、操作流程与使用示例。使用顶部搜索框可按项目名、描述与标签检索。
      </p>
    </section>

    <!-- 项目列表 -->
    <section class="list-section">
      <h2 class="section-title fade-up">ARCHITECTURE · 项目</h2>
      <div class="project-list">
        <a
          v-for="(p, i) in projects"
          :key="p.id"
          class="project-row fade-up"
          :href="href(p.id)"
        >
          <span class="row-num">{{ String(i + 1).padStart(2, '0') }}</span>
          <span class="row-icon" :style="{ background: p.accent + '1a' }">
            <ProjectIcon :icon="p.icon" :size="22" />
          </span>
          <span class="row-main">
            <span class="row-title">{{ p.name }} · {{ p.fullName }}</span>
            <span class="row-desc">{{ p.desc }}</span>
            <span class="row-tags">
              <span v-for="t in p.tags" :key="t" class="tag-chip">{{ t }}</span>
            </span>
          </span>
          <span class="row-action mono">view →</span>
        </a>
      </div>
    </section>

    <!-- 使用场景速览 -->
    <section class="scene-section">
      <h2 class="section-title">SCENES · 使用场景速览</h2>
      <div class="scene-grid">
        <a
          v-for="(s, i) in scenes"
          :key="s.title"
          class="scene-card fade-up"
          :href="href(s.link)"
        >
          <span class="scene-num mono">0{{ i + 1 }}</span>
          <span class="scene-icon"><ProjectIcon :icon="s.icon" :size="28" /></span>
          <span class="scene-title">{{ s.title }}</span>
          <span class="scene-desc">{{ s.desc }}</span>
          <span class="scene-link mono">view →</span>
        </a>
      </div>
    </section>

    <!-- 功能分类索引 -->
    <section class="cat-section">
      <h2 class="section-title">INDEX · 功能分类</h2>
      <div class="cat-list">
        <div v-for="cat in homeCategories" :key="cat.name" class="cat-row">
          <span class="cat-name mono">// {{ cat.name }}</span>
          <span class="cat-items">
            <a
              v-for="item in cat.items"
              :key="item.label"
              class="cat-chip mono"
              :class="{ clickable: item.id }"
              :href="item.id ? href(item.id) : undefined"
            >{{ item.label }}</a>
          </span>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.home-page {
  padding-top: 4px;
}

/* —— Hero —— */
.hero {
  padding: 40px 0 32px;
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
}
.hero-meta .dot { color: var(--border-strong); }
.hero-meta .count { color: var(--text-dim); }
.hero-meta .accent { color: var(--accent); }
.hero-title {
  font-size: 2.8em;
  font-weight: 700;
  letter-spacing: -0.025em;
  margin-bottom: 14px;
  line-height: 1.1;
  border: none;
  padding: 0;
}
.hero-sub {
  max-width: 640px;
  font-size: 14.5px;
  color: var(--text-dim);
  line-height: 1.7;
  margin: 0;
}

/* —— 通用区块标题（覆盖 VitePress 默认 h2 边框） —— */
.section-title {
  font-size: 15px;
  font-weight: 600;
  letter-spacing: 0.08em;
  color: var(--text);
  margin: 0 0 18px;
  padding: 0 0 10px;
  border-bottom: 1px solid var(--border);
}

/* —— 项目列表 —— */
.list-section { margin-bottom: 32px; }
.project-list { display: flex; flex-direction: column; gap: 2px; }
.project-row {
  display: grid;
  grid-template-columns: 34px 44px 1fr auto;
  gap: 16px;
  align-items: center;
  padding: 14px 18px;
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 6px;
  color: inherit;
  text-decoration: none;
  transition: all 0.18s;
}
.project-row:hover {
  background: var(--bg-hover);
  border-color: var(--border-strong);
  transform: translateX(3px);
}
.row-num {
  font-size: 11px;
  color: var(--text-mute);
  letter-spacing: 0.1em;
}
.row-icon {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
}
.row-main { display: flex; flex-direction: column; gap: 3px; min-width: 0; }
.row-title { font-size: 14px; font-weight: 600; color: var(--text); }
.row-desc { font-size: 12.5px; color: var(--text-dim); }
.row-tags { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }
.tag-chip {
  font-size: 10.5px;
  padding: 1px 8px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 3px;
  color: var(--text-mute);
}
.row-action { font-size: 11px; color: var(--text-mute); transition: color 0.18s; }
.project-row:hover .row-action { color: var(--accent); }

/* —— 场景速览 —— */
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
  color: inherit;
  text-decoration: none;
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
  position: relative;
  overflow: hidden;
}
.scene-card::before {
  content: "";
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 2px;
  background: var(--accent);
  opacity: 0.35;
  transition: opacity 0.2s;
}
.scene-card:hover {
  background: var(--bg-hover);
  border-color: var(--border-strong);
  transform: translateY(-3px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.35);
}
.scene-card:hover::before { opacity: 1; }
.scene-card:hover .scene-num,
.scene-card:hover .scene-link { color: var(--accent); }
.scene-num {
  display: block;
  font-size: 10.5px;
  color: var(--text-mute);
  margin-bottom: 12px;
  letter-spacing: 0.12em;
  transition: color 0.18s;
}
.scene-icon { display: block; font-size: 26px; margin-bottom: 8px; }
.scene-title { display: block; font-size: 15px; font-weight: 600; color: var(--text); margin-bottom: 5px; }
.scene-desc { display: block; font-size: 12.5px; color: var(--text-dim); line-height: 1.6; margin-bottom: 14px; }
.scene-link { display: block; font-size: 11px; color: var(--text-mute); transition: color 0.18s; }

/* —— 功能分类索引 —— */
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
}
.cat-row:last-child { border-bottom: none; }
.cat-name { color: var(--accent); font-size: 12px; letter-spacing: 0.05em; }
.cat-items { display: flex; flex-wrap: wrap; gap: 8px; }
.cat-chip {
  font-size: 12.5px;
  padding: 4px 14px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 14px;
  color: var(--text-dim);
  text-decoration: none;
  transition: all 0.18s;
}
.cat-chip.clickable { cursor: pointer; }
.cat-chip.clickable:hover {
  color: var(--accent);
  border-color: var(--accent);
  background: var(--accent-dim);
  transform: translateY(-1px);
}

/* —— 入场动画：SSR 首屏即显示，不依赖 JS —— */
.fade-up { animation: home-fade-up 0.5s ease both; }
@keyframes home-fade-up {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}

@media (max-width: 640px) {
  .hero { padding: 28px 0 20px; }
  .hero-title { font-size: 2em; }
  .project-row { grid-template-columns: 28px 36px 1fr; gap: 10px; padding: 12px; }
  .row-icon { width: 32px; height: 32px; }
  .row-action { display: none; }
  .cat-row { grid-template-columns: 1fr; gap: 10px; align-items: start; }
  .scene-grid { grid-template-columns: 1fr; }
}
</style>
