<script setup>
import { projects } from '../../config/site'
import { ref } from 'vue'
import { useRouter } from 'vue-router'
const router = useRouter()
const kw = ref('')
const filtered = () => projects.filter(p => !kw.value || (p.name + p.fullName + p.desc).toLowerCase().includes(kw.value.toLowerCase()))
</script>

<template>
  <div class="page-container terminal-page fade-up">
    <div class="term-window">
      <div class="term-titlebar">
        <span class="dot r"></span><span class="dot y"></span><span class="dot g"></span>
        <span class="term-title mono">user@home: ~/projects — bash — 80×24</span>
      </div>
      <div class="term-body mono">
        <div class="term-prompt">user@home <span class="path">~/projects</span> $ <span class="cmd">ls</span> <span class="arg">--color=none</span></div>
        <div class="term-head">
          <span class="c-num">#</span><span class="c-name">NAME</span><span class="c-full">FULL NAME</span><span class="c-desc">DESCRIPTION</span><span class="c-tag">TAGS</span>
        </div>
        <div class="term-row" v-for="(p, i) in filtered()" :key="p.id" @click="router.push('/' + p.id)">
          <span class="c-num num">{{ String(i + 1).padStart(2, '0') }}</span>
          <span class="c-name cmd">{{ p.name.padEnd(14) }}</span>
          <span class="c-full">{{ p.fullName.padEnd(10) }}</span>
          <span class="c-dim">{{ p.desc }}</span>
          <span class="c-tag">{{ p.tags.map(t => '[' + t + ']').join(' ') }}</span>
        </div>
        <div v-if="filtered().length === 0" class="term-row term-empty"><span class="cmd-comment"># no match</span></div>
        <div class="term-prompt user-cursor">user@home <span class="path">~/projects</span> $ <span class="blink">▊</span></div>
        <div class="term-input-wrap">
          <div class="term-prompt">user@home <span class="path">~/projects</span> $ <span class="cmd">grep</span> <span class="arg">"{{ kw || '' }}"</span></div>
          <input v-model="kw" class="term-input" placeholder="输入搜索关键词 ..." autofocus />
        </div>
      </div>
    </div>
  </div>
</template>

<style lang="less" scoped>
.terminal-page { padding-top: 20px; padding-bottom: 80px; }
.term-window {
  background: var(--bg);
  border: 1px solid var(--border-strong);
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0,0,0,0.5);
}
.term-titlebar {
  background: var(--bg-elev);
  padding: 10px 14px;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}
.term-titlebar .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
.term-titlebar .r { background: #ff5f56; }
.term-titlebar .y { background: #ffbd2e; }
.term-titlebar .g { background: #27c93f; }
.term-title { color: var(--text-dim); margin-left: 8px; }
.term-body { padding: 16px 20px 20px; line-height: 1.75; font-size: 12.5px; min-height: 60vh; }
.term-prompt { color: var(--text-dim); margin-bottom: 4px; }
.term-prompt .path { color: var(--cmd); }
.term-prompt .cmd { color: var(--cmd); }
.term-prompt .arg { color: #93c5fd; }
.term-prompt .cmd-comment { color: var(--cmd-comment); font-style: italic; }
.term-head {
  color: var(--text-mute);
  font-size: 11px;
  border-bottom: 1px dashed var(--border);
  padding-bottom: 4px;
  margin: 10px 0 6px;
  letter-spacing: 0.06em;
}
.term-head > span { display: inline-block; }
.c-num { width: 36px; }
.c-name { width: 120px; }
.c-full { width: 110px; }
.c-desc { width: 260px; color: var(--text-dim); }
.c-tag { color: var(--text-mute); }
.term-row {
  cursor: pointer;
  transition: background 0.1s;
  white-space: pre;
  padding: 2px 4px;
  border-radius: 2px;

  &:hover {
    background: var(--bg-hover);
    .c-name { color: #67e8f9; text-decoration: underline; }
  }
}
.term-row.user-cursor { padding-top: 10px; }
.blink { animation: blink 1s step-end infinite; color: var(--accent); }
@keyframes blink { 50% { opacity: 0; } }
.term-input-wrap { padding-top: 6px; }
.term-input {
  font-family: "Cascadia Code", Consolas, monospace;
  font-size: 12.5px;
  background: transparent;
  border: none;
  outline: none;
  color: var(--text);
  width: 100%;
}
.term-empty { color: var(--cmd-comment); }
</style>
