<script setup>
import { projects } from '../../config/site'
import ProjectIcon from '../ProjectIcon.vue'
import { useRouter } from 'vue-router'
const router = useRouter()
</script>

<template>
  <div class="gallery-page fade-up">
    <div class="g-hero">
      <div class="g-meta mono"><span>//</span> <span>supbose / gallery</span> <span class="sep">·</span> <span>{{ projects.length }} projects</span></div>
      <h1 class="g-title">Project Index</h1>
      <p class="g-sub">8 个工具集合 · 桌面端 / Web / 移动端 / CLI</p>
    </div>

    <div class="g-grid">
      <div
        v-for="(p, i) in projects"
        :key="p.id"
        class="g-card"
        :style="{ '--card-accent': p.accent, animationDelay: `${i * 0.05}s` }"
        @click="router.push('/' + p.id)"
      >
        <div class="g-top-line"></div>
        <div class="g-num mono">0{{ i + 1 }}</div>
        <div class="g-emoji"><ProjectIcon :icon="p.emoji" :size="48" /></div>
        <div class="g-name">{{ p.name }}</div>
        <div class="g-full">{{ p.fullName }}</div>
        <div class="g-desc">{{ p.desc }}</div>
        <div class="g-tags">
          <span v-for="t in p.tags" :key="t" class="g-tag">{{ t }}</span>
        </div>
        <div class="g-link mono">view →</div>
      </div>
    </div>
  </div>
</template>

<style lang="less" scoped>
.gallery-page { padding: 20px 28px 100px; }
.g-hero {
  padding: 48px 0 36px;
  border-bottom: 1px solid var(--border);
  margin-bottom: 36px;
}
.g-meta {
  font-size: 11px;
  color: var(--text-mute);
  margin-bottom: 18px;
  letter-spacing: 0.05em;
  span { margin: 0 2px; }
  .sep { color: var(--border-strong); }
}
.g-title {
  font-size: 3.4em;
  font-weight: 800;
  letter-spacing: -0.03em;
  line-height: 1;
  margin-bottom: 12px;
  background: linear-gradient(135deg, var(--text) 0%, var(--accent) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.g-sub {
  font-size: 14px;
  color: var(--text-dim);
  letter-spacing: 0.01em;
}

.g-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
}
.g-card {
  background: var(--bg-elev);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 28px 22px 22px;
  position: relative;
  cursor: pointer;
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  animation: fadeUp 0.5s ease both;
  overflow: hidden;

  .g-top-line {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--card-accent);
    opacity: 0.6;
    transition: opacity 0.2s;
  }

  &:hover {
    transform: translateY(-6px);
    border-color: var(--card-accent);
    box-shadow: 0 16px 40px rgba(0,0,0,0.5), 0 0 0 1px var(--card-accent);
    background: var(--bg-hover);

    .g-top-line { opacity: 1; }
    .g-emoji { transform: scale(1.15); }
    .g-num { color: var(--card-accent); }
    .g-link { color: var(--card-accent); }
  }
}
.g-num { font-size: 11px; color: var(--text-mute); letter-spacing: 0.12em; margin-bottom: 14px; transition: color 0.2s; }
.g-emoji { font-size: 48px; margin-bottom: 14px; line-height: 1; transition: transform 0.25s; }
.g-name { font-size: 18px; font-weight: 700; color: var(--text); margin-bottom: 2px; }
.g-full { font-size: 12px; color: var(--accent); margin-bottom: 10px; letter-spacing: 0.02em; }
.g-desc { font-size: 12.5px; color: var(--text-dim); line-height: 1.6; margin-bottom: 14px; min-height: 40px; }
.g-tags { display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 12px; }
.g-tag {
  font-family: "Cascadia Code", Consolas, monospace;
  font-size: 10px;
  padding: 2px 7px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 2px;
  color: var(--text-mute);
}
.g-link { font-size: 11px; color: var(--text-mute); transition: color 0.2s; }

@keyframes fadeUp {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}

@media (max-width: 1100px) { .g-grid { grid-template-columns: repeat(3, 1fr); } }
@media (max-width: 800px)  { .g-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 500px)  { .g-grid { grid-template-columns: 1fr; } }
</style>
