<script setup>
import ProjectDetail from '../ProjectDetail.vue'

const project = {
  name: '通用启动器 (Launcher)',
  icon: '🚀',
  iconBg: 'linear-gradient(135deg, rgba(126,231,135,0.22), rgba(126,231,135,0.06))',
  tagline: '通用程序下载安装器，支持自更新、必要库检测与离线安装',
  tags: ['桌面端', 'Windows', 'Rust', '启动器'],
  platform: 'Windows x64',
  version: 'v1.1.4',
  type: '桌面应用',
  lang: 'Rust + Wind UI'
}
</script>

<template>
  <ProjectDetail :project="project">
    <section class="section-card">
      <h2>项目简介</h2>
      <p>
        通用启动器是一款面向 Windows 的程序分发与安装工具。
        它可以从指定的更新源下载客户端程序，自动检测并安装必要的运行库，
        完成安装后还能自更新到最新版本。
      </p>
      <p>
        设计目标是让最终用户"一键安装、自动更新"——不需要手动下载安装包，
        不需要关心 VC++ 运行时或 WebView2 等依赖，启动器会在后台自动处理好一切。
      </p>
    </section>

    <section class="section-card">
      <h2>核心功能</h2>
      <ul class="feature-list">
        <li>自动检测系统缺少的必要运行库（如 WebView2、VC++ Runtime）并提示安装</li>
        <li>从更新源下载最新版本客户端，支持断点续传</li>
        <li>一键安装客户端到用户目录，自动创建桌面快捷方式</li>
        <li>内置自更新机制，静默检查后台更新</li>
        <li>离线安装模式：携带完整安装包，无需联网</li>
        <li>进程守护：检测到旧版本运行中会提示关闭</li>
        <li>日志记录：完整记录下载、安装、更新过程，便于排查问题</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>使用流程</h2>
      <ol class="steps">
        <li>首次运行启动器，自动检测系统环境和必要库</li>
        <li>如有缺失组件，按提示完成安装</li>
        <li>选择要安装的程序版本（默认最新稳定版）</li>
        <li>点击「开始安装」，等待下载并自动安装完成</li>
        <li>后续启动时自动检查更新，有新版本会提示升级</li>
      </ol>
    </section>

    <section class="section-card">
      <h2>界面说明</h2>
      <div class="ui-guide">
        <div class="ui-item">
          <strong>主界面</strong>
          <p>显示当前版本、目标版本、安装状态和进度条</p>
        </div>
        <div class="ui-item">
          <strong>必要库检测</strong>
          <p>启动时自动运行，显示哪些组件已就绪、哪些需要安装</p>
        </div>
        <div class="ui-item">
          <strong>日志面板</strong>
          <p>实时显示下载和安装的详细日志，便于诊断异常</p>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>常见问题</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>启动器需要管理员权限吗？</h4>
          <p>不需要，所有操作都在当前用户目录下进行，不会请求 UAC 弹窗。仅当安装必要库（如 WebView2）时，Windows 会弹出系统提示。</p>
        </div>
        <div class="faq-item">
          <h4>下载的安装缓存在哪里？</h4>
          <p>缓存文件保存在 <code>%APPDATA%/Launcher/cache/</code>，安装完成后会自动清理。可以在设置中手动清空释放空间。</p>
        </div>
        <div class="faq-item">
          <h4>如何使用离线安装包？</h4>
          <p>从发布页下载完整的「离线版」，运行时选择「离线模式」，启动器会从本地安装包安装，不需要联网。</p>
        </div>
        <div class="faq-item">
          <h4>安装时提示"旧版本正在运行"怎么办？</h4>
          <p>关闭旧版本程序窗口，或在任务管理器结束对应进程后重试。启动器会自动检测 5 秒等待窗口。</p>
        </div>
      </div>
    </section>
  </ProjectDetail>
</template>

<style lang="less" scoped>
.ui-guide {
  display: grid;
  gap: 12px;
  margin-top: 8px;
}

.ui-item {
  padding: 12px 16px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);

  strong {
    color: var(--text);
    display: block;
    margin-bottom: 4px;
    font-size: 14px;
  }

  p {
    margin: 0;
    font-size: 13px;
    color: var(--text-dim);
  }
}

.faq {
  .faq-item {
    padding: 14px 0;
    border-bottom: 1px solid var(--border);

    &:last-child { border-bottom: none; }

    h4 {
      font-size: 14px;
      color: var(--text);
      margin: 0 0 6px 0;
    }

    p {
      margin: 0;
      font-size: 14px;
      color: var(--text-dim);
      line-height: 1.6;
    }
  }
}
</style>
