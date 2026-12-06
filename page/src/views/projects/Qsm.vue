<script setup>
import ProjectDetail from '../ProjectDetail.vue'

const project = {
  name: '聚合音乐 (QSM)',
  icon: '🎵',
  iconBg: 'linear-gradient(135deg, rgba(76,154,243,0.25), rgba(76,154,243,0.08))',
  tagline: '聚合多个音乐源，一站式搜索、播放与下载的桌面音乐客户端',
  tags: ['桌面端', 'Windows', 'Tauri', '音乐'],
  platform: 'Windows x64',
  version: '最新版',
  type: '桌面应用',
  lang: '前端 Vue3 / 后端 Rust + Python'
}
</script>

<template>
  <ProjectDetail :project="project">
    <section class="section-card">
      <h2>项目简介</h2>
      <p>
        QSM 是一款聚合音乐桌面客户端，通过本地 HTTP 服务聚合多个音乐音源，
        提供歌曲搜索、歌单解析、在线播放、批量下载、音源测速与视频转码等完整能力。
      </p>
      <p>
        整个应用由两部分组成：桌面客户端界面（基于 Tauri）和本机音乐下载服务（Python 实现）。
        服务端只监听本机回环地址，不会对外暴露，安全性有保障。
      </p>
    </section>

    <section class="section-card">
      <h2>功能特性</h2>
      <ul class="feature-list">
        <li>多音源聚合搜索，结果流式返回，边搜边看</li>
        <li>歌单链接解析，一键导入歌单全部歌曲</li>
        <li>在线播放 + 本地下载，支持多种音质选择</li>
        <li>音源测速，自动选择最快可用的下载源</li>
        <li>下载队列管理，支持暂停、继续、取消</li>
        <li>视频/音频转码压缩，基于 ffmpeg</li>
        <li>播放列表管理，支持收藏、历史记录</li>
        <li>设置面板自定义下载目录、默认音质等偏好</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>使用流程</h2>
      <ol class="steps">
        <li>启动应用后，在首页搜索框输入歌名或歌手名</li>
        <li>从搜索结果中选择想要的歌曲，可以试听或直接下载</li>
        <li>下载的歌曲自动保存到设置中指定的目录</li>
        <li>在「播放列表」中管理已下载的歌曲</li>
        <li>需要压缩或转换格式时，使用「转码」功能</li>
      </ol>
    </section>

    <section class="section-card">
      <h2>界面说明</h2>
      <div class="ui-guide">
        <div class="ui-item">
          <strong>首页</strong>
          <p>搜索歌曲、浏览推荐内容、快速访问歌单</p>
        </div>
        <div class="ui-item">
          <strong>播放列表</strong>
          <p>管理已下载的歌曲，支持按分组、标签过滤</p>
        </div>
        <div class="ui-item">
          <strong>下载管理</strong>
          <p>查看当前下载队列，控制下载进度</p>
        </div>
        <div class="ui-item">
          <strong>转码</strong>
          <p>视频/音频格式转换、压缩参数调整</p>
        </div>
        <div class="ui-item">
          <strong>设置</strong>
          <p>下载目录、音质偏好、接口地址等全局配置</p>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>常见问题</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>歌曲下载速度慢怎么办？</h4>
          <p>进入「设置」→「音源测速」，对当前可用音源进行测速，切换到更快的音源即可。</p>
        </div>
        <div class="faq-item">
          <h4>下载的歌曲保存在哪里？</h4>
          <p>默认保存到用户目录下的 Music 文件夹，可在「设置」中自定义路径。</p>
        </div>
        <div class="faq-item">
          <h4>如何添加自定义音乐源？</h4>
          <p>在「设置」→「自定义音源」中添加，支持通过 Git 仓库同步自定义音源脚本。</p>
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
