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
      <h2>项目定位</h2>
      <p>
        NavPanel 是一款自托管的导航面板应用（FastAPI + SQLite）。你可以把它部署在自己的服务器上，用来分类管理常用网站链接。
        后端用 FastAPI + SQLite，前端由 Vite 构建为面板 / 后台 / 数据库三个独立页面，支持 Docker 一键部署。
      </p>
    </section>

    <section class="section-card">
      <h2>背景与目标</h2>
      <p>
        灵感来自开源项目 Sun-Panel（其 1.3.0 之后版本已闭源），字段设计参考了它，但本项目是完全独立实现，不复用其代码。
      </p>
      <p>
        目标是提供一个清爽、功能完整、可自建的导航入口：既能给自己用，也能以访客只读模式对外分享，并支持多用户与用户组共享。
      </p>
    </section>

    <section class="section-card">
      <h2>主要功能</h2>
      <ul class="feature-list">
        <li>分组 + 卡片两级管理：分组增删改与排序，卡片增删改、排序与跨分组移动</li>
        <li>一键抓取网站 favicon，缩放为 64×64 PNG 后本地缓存，带 SSRF 防护</li>
        <li>卡片布局切换：图标居中 / 图标在左 / 纯文字；每行卡片数可选 2~6，移动端固定一行一张</li>
        <li>卡片支持标题、地址、内网地址、描述、打开方式（新窗口 / 当前窗口 / 页内弹窗）、置顶与标签</li>
        <li>访客只读模式：允许未登录用户浏览，访客不可见内网地址与「仅登录」的分组 / 卡片</li>
        <li>多用户支持：每个账号独立面板，可设用户组共享；书签一键导入导出（Netscape HTML / OPML）</li>
        <li>全局搜索过滤（/ 快捷聚焦）、明暗主题（跟随系统 / 浅色 / 深色）、移动端自适应</li>
        <li>外观令牌（颜色 / 字号 / 圆角 / 透明度）数据库统一配置；数据库管理页支持换库、备份与回滚</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>适用场景</h2>
      <ul class="feature-list">
        <li>个人 / 团队自建常用网站导航页，替代浏览器书签栏</li>
        <li>对客户或公众开放一个只读的链接索引（访客模式）</li>
        <li>把浏览器书签从 HTML / OPML 一键迁移到自建面板</li>
        <li>多账号共用一台服务器、各自独立面板并按用户组共享部分内容</li>
        <li>希望统一配置外观与主题、并可持续备份数据的场景</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>核心特点</h2>
      <ul class="feature-list">
        <li>首屏单请求（/api/bootstrap 或 /api/public/panel）完成渲染，搜索防抖后只切换显隐、不重建 DOM</li>
        <li>默认仅启用 SQLite，MySQL / PostgreSQL / Redis 可选按需启用</li>
        <li>口令用 PBKDF2-HMAC-SHA256 存储；提供安全响应头与 CSP、SVG 栅格化防 XSS</li>
        <li>启动自动迁移旧库（幂等），升级后无需手工改表</li>
        <li>配色 / 字号 / 圆角 / 透明度等外观令牌存数据库，管理员统一配置、全站生效</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>使用前提</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">运行环境</div>
          <div class="value">Python 3.11+；源码/systemd 模式端口 8000，Docker Compose 默认 10000</div>
        </div>
        <div class="info-item">
          <div class="label">前端构建</div>
          <div class="value">Node 环境执行 npm run build:html 生成前端产物；Docker 部署前也需先构建</div>
        </div>
        <div class="info-item">
          <div class="label">可选依赖</div>
          <div class="value">Redis / MySQL / PostgreSQL 按需启用，需另装对应驱动；默认不需要</div>
        </div>
        <div class="info-item">
          <div class="label">初始账号</div>
          <div class="value">首次安装设置管理员口令（如 NAVPANEL_ADMIN_PASSWORD），登录用 Bearer token</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>基本操作步骤</h2>
      <ol class="steps">
        <li>安装部署：Docker 用 docker compose up -d --build；Linux 用一键安装脚本；或源码模式配 venv + pip install -r requirements.txt 后启动</li>
        <li>首次访问用管理员账号登录</li>
        <li>点「+ 新建分组」创建分组（如"开发工具"、"生活服务"）</li>
        <li>在分组下点「+ 新建卡片」，填写标题与地址；图标自动抓取，也可手动上传</li>
        <li>需要对访客开放时，进入「面板设置 → 访客」开启站点与账号两层访客开关</li>
        <li>用 / 快捷聚焦搜索，按需切换主题与布局；改动前端源码后需重新构建产物</li>
      </ol>
    </section>

    <section class="section-card">
      <h2>典型应用示例</h2>
      <p>
        场景一：管理员建分组、加卡片并一键抓取 favicon → 在「面板设置 → 访客」开启访客访问，得到只读分享面板 →
        公开面板不会输出卡片的内网地址，也不会展示标记「仅登录」的分组与卡片。
      </p>
      <p>
        场景二：用「书签导入」把 Chrome 导出的 HTML 批量导入；随后在数据库管理页把数据从 SQLite 平滑迁移到 MySQL。
      </p>
    </section>

    <section class="section-card">
      <h2>注意事项</h2>
      <div class="deploy-option">
        <div class="deploy-label">部署方式速览</div>
        <pre><code># 方式一：Docker 一键起（推荐）
docker compose up -d --build      # 数据持久化在命名卷，端口 10000
# 方式二：Linux 脚本安装
curl -fsSL 安装脚本 | sudo bash   # 自动创建 systemd 服务并生成管理员密码
# 方式三：源码运行
pip install -r requirements.txt &amp;&amp; python scripts/start.py</code></pre>
      </div>
      <div class="faq" style="margin-top: 16px;">
        <div class="faq-item">
          <h4>访客只读默认开启吗？</h4>
          <p>默认关闭，需站点与账号两层开关都打开才生效。公开面板不输出内网地址，且不支持 ?username= 枚举账号、不提供公开注册入口。</p>
        </div>
        <div class="faq-item">
          <h4>升级前要备份什么？</h4>
          <p>SQLite 开启 WAL，必须用 sqlite3 .backup 备份（直接复制 db 文件会丢 WAL 内容），并同时备份 secret.key 与背景图目录。旧备份若缺新列（如 groups.login_required）不能直接导入新版本。</p>
        </div>
        <div class="faq-item">
          <h4>改了前端没生效？</h4>
          <p>必须重新执行 npm run build:html 生成前端产物，否则线上仍是旧资源。上线流程与细节见仓库内的 navpanel-deploy.md。</p>
        </div>
      </div>
    </section>
  </ProjectDetail>
</template>

<style lang="less" scoped>
.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 12px;
  margin-top: 8px;
}

.info-item {
  padding: 12px 14px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);

  .label {
    font-size: 12px;
    color: var(--text-mute);
    margin-bottom: 4px;
  }

  .value {
    font-size: 13px;
    color: var(--text-dim);
    line-height: 1.6;
  }
}

.deploy-option {
  margin-bottom: 16px;
}

.deploy-label {
  font-size: 14px;
  font-weight: 600;
  color: var(--text);
  margin-bottom: 8px;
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
