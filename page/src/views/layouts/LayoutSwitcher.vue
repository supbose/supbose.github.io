<script setup>
import { useRoute, useRouter } from 'vue-router'
const route = useRoute()
const router = useRouter()

const layouts = [
  { path: '/layout-a', label: 'A', name: '终端控制台' },
  { path: '/layout-b', label: 'B', name: '画廊式' },
  { path: '/layout-c', label: 'C', name: '侧边导航' },
  { path: '/layout-d', label: 'D', name: 'Hero 增强' }
]

const isOnLayout = layouts.some(l => l.path === route.path)
const isActive = (path) => route.path === path
</script>

<template>
  <div v-if="isOnLayout" class="layout-switcher" :class="{ open: true }">
    <div class="switcher-label mono">首页布局预览</div>
    <div class="switcher-btns">
      <button
        v-for="l in layouts"
        :key="l.path"
        class="sw-btn"
        :class="{ active: isActive(l.path) }"
        @click="router.push(l.path)"
        :title="l.name"
      >
        <span class="sw-letter">{{ l.label }}</span>
        <span class="sw-name">{{ l.name }}</span>
      </button>
    </div>
    <button class="sw-back mono" @click="router.push('/')">← 回到当前</button>
  </div>
</template>

<style lang="less" scoped>
.layout-switcher {
  position: fixed;
  bottom: 24px;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(17, 21, 25, 0.92);
  backdrop-filter: blur(20px) saturate(1.2);
  -webkit-backdrop-filter: blur(20px) saturate(1.2);
  border: 1px solid var(--border-strong);
  border-radius: 12px;
  padding: 10px 14px;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 12px 40px rgba(0,0,0,0.6);
  z-index: 100;
  animation: slideUp 0.35s cubic-bezier(0.4, 0, 0.2, 1);
}
@keyframes slideUp {
  from { opacity: 0; transform: translate(-50%, 20px); }
  to { opacity: 1; transform: translate(-50%, 0); }
}

.switcher-label {
  font-size: 10.5px;
  color: var(--text-mute);
  letter-spacing: 0.12em;
  padding: 0 8px;
  border-right: 1px solid var(--border);
  margin-right: 4px;
  white-space: nowrap;
}

.switcher-btns { display: flex; gap: 6px; }

.sw-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 6px 12px;
  background: transparent;
  border: 1px solid var(--border);
  border-radius: 6px;
  cursor: pointer;
  color: var(--text-dim);
  transition: all 0.18s;
  min-width: 68px;

  &:hover {
    border-color: var(--accent);
    color: var(--text);
    background: var(--accent-dim);
  }
  &.active {
    background: var(--accent-dim);
    border-color: var(--accent);
    color: var(--accent);
    box-shadow: 0 0 0 1px var(--accent);
  }

  .sw-letter {
    font-family: "Cascadia Code", Consolas, monospace;
    font-size: 14px;
    font-weight: 700;
    line-height: 1;
  }
  .sw-name {
    font-size: 9.5px;
    margin-top: 3px;
    letter-spacing: 0.04em;
    white-space: nowrap;
  }
}

.sw-back {
  font-family: "Cascadia Code", Consolas, monospace;
  font-size: 11px;
  color: var(--text-dim);
  background: transparent;
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 8px 12px;
  cursor: pointer;
  margin-left: 4px;
  transition: all 0.18s;

  &:hover { border-color: var(--accent); color: var(--accent); }
}

@media (max-width: 700px) {
  .layout-switcher {
    flex-wrap: wrap;
    gap: 8px;
    bottom: 12px;
    padding: 8px 10px;
  }
  .switcher-label { display: none; }
  .sw-btn { padding: 5px 8px; min-width: 56px; }
  .sw-name { display: none; }
}
</style>
