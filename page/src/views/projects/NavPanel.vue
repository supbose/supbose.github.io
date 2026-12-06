<script setup>
import ProjectDetail from '../ProjectDetail.vue'

const project = {
  name: '导航网站 (NavPanel)',
  icon: '🔖',
  iconBg: 'linear-gradient(135deg, rgba(188,140,255,0.22), rgba(188,140,255,0.06))',
  tagline: '自建导航面板，分组管理常用网站，支持访客只读访问和多用户',
  tags: ['Web', 'Linux', 'Docker', '导航'],
  platform: 'Linux / 自建服务器',
  version: '最新版',
  type: 'Web 应用',
  lang: 'Python FastAPI + TypeScript'
}
</script>

<template>
  <ProjectDetail :project="project">
    <section class="section-card">
      <h2>项目简介</h2>
      <p>
        NavPanel 是一款自托管的导航面板应用。你可以把它部署在自己的服务器上，
        用来分类管理常用网站链接。界面清爽、功能完整，支持登录权限和访客只读模式。
      </p>
      <p>
        灵感来自 Sun-Panel 项目，但做了完全独立的实现，不复用其代码。
        后端用 FastAPI + SQLite，前端用 TypeScript 构建，支持 Docker 一键部署。
      </p>
    </section>

    <section class="section-card">
      <h2>核心功能</h2>
      <ul class="feature-list">
        <li>分组 + 卡片两级管理：先建分组、再往分组里加卡片</li>
        <li>一键抓取网站 favicon，自动缓存到本地</li>
        <li>卡片布局自由切换：图标居中 / 图标在左 / 纯文字</li>
        <li>每行卡片数可选 2~6，移动端自动适配</li>
        <li>访客只读模式：允许未登录用户浏览，编辑入口隐藏</li>
        <li>多用户支持：每个账号独立面板，可设用户组共享</li>
        <li>书签一键导入导出：支持 Netscape HTML / OPML 格式</li>
        <li>明暗主题切换，支持跟随系统偏好</li>
        <li>全局搜索过滤，按标题或标签快速定位</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>基础用法</h2>
      <ol class="steps">
        <li>安装部署后首次访问，用默认管理员账号登录</li>
        <li>点击「+ 新建分组」，创建第一个分组（如"开发工具"、"生活服务"）</li>
        <li>在分组下点击「+ 新建卡片」，填写网站标题和地址</li>
        <li>图标会自动从目标网站抓取，也可手动上传</li>
        <li>需要对访客开放时，进入「设置」→「访客」开启访客模式</li>
      </ol>
    </section>

    <section class="section-card">
      <h2>卡片高级设置</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">打开方式</div>
          <div class="value">新窗口 / 当前窗口 / 页内弹窗</div>
        </div>
        <div class="info-item">
          <div class="label">内网地址</div>
          <div class="value">访客不可见，仅登录后显示</div>
        </div>
        <div class="info-item">
          <div class="label">置顶</div>
          <div class="value">在分组内排最前</div>
        </div>
        <div class="info-item">
          <div class="label">标签</div>
          <div class="value">逗号分隔，最多 10 个</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>部署方式</h2>
      <div class="deploy-option">
        <div class="deploy-label">方式一：Docker 一键起（推荐）</div>
        <pre><code># docker-compose up -d
# 数据持久化在命名卷</code></pre>
      </div>
      <div class="deploy-option">
        <div class="deploy-label">方式二：Linux 脚本安装</div>
        <pre><code># curl -fsSL 安装脚本 | sudo bash
# 自动创建 systemd 服务并生成管理员密码</code></pre>
      </div>
      <div class="deploy-option">
        <div class="deploy-label">方式三：源码运行</div>
        <pre><code># pip install -r requirements.txt
# scripts/start.py</code></pre>
      </div>
    </section>
  </ProjectDetail>
</template>

<style lang="less" scoped>
.deploy-option {
  margin-bottom: 16px;

  &:last-child {
    margin-bottom: 0;
  }
}

.deploy-label {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 8px;
}
</style>
