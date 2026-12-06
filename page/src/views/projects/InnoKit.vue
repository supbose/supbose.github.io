<script setup>
import ProjectDetail from '../ProjectDetail.vue'

const project = {
  name: 'Inno Setup 打包工具 (inno-kit)',
  icon: '📦',
  iconBg: 'linear-gradient(135deg, rgba(255,166,87,0.22), rgba(255,166,87,0.06))',
  tagline: '图形化 Windows 安装包制作工具，配置集中、打包一键完成',
  tags: ['工具', 'Windows', '安装器', 'Rust'],
  platform: 'Windows x64',
  version: 'v1.1.6',
  type: '开发者工具',
  lang: 'Rust + Wind UI'
}
</script>

<template>
  <ProjectDetail :project="project">
    <section class="section-card">
      <h2>项目简介</h2>
      <p>
        这是一个基于 Inno Setup 的 Windows 客户端安装包制作工具。
        它内置了 Inno Setup 编译器，提供图形化配置界面，让制作安装包变得简单直观。
      </p>
      <p>
        设计理念是「配置集中，模板不动」——所有可配置项都在 <code>build.json</code> 里，
        主安装脚本 <code>Main.iss</code> 是模板文件永不修改。每次打包时工具自动生成临时脚本，
        编译成功后才写回配置，失败不会污染原始配置。
      </p>
    </section>

    <section class="section-card">
      <h2>快速上手</h2>
      <ol class="steps">
        <li>解压后直接双击 <code>inno-build-gui.exe</code>（Rust 图形化配置台）</li>
        <li>在界面中填写应用名称、版本号、发布者信息</li>
        <li>设置主程序 exe 的路径（sourceMain 字段）</li>
        <li>如需携带其他文件（如 dll、配置），在「附加来源」里添加</li>
        <li>点击「开始打包」，等待编译完成</li>
        <li>产物自动输出到 <code>release/dist/</code> 目录</li>
      </ol>
    </section>

    <section class="section-card">
      <h2>配置项说明</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">应用名称</div>
          <div class="value">安装后在开始菜单、控制面板显示的名字</div>
        </div>
        <div class="info-item">
          <div class="label">应用唯一标识 (GUID)</div>
          <div class="value">换 GUID = 新应用，不覆盖旧版</div>
        </div>
        <div class="info-item">
          <div class="label">版本号</div>
          <div class="value">决定产物文件名和升级检测</div>
        </div>
        <div class="info-item">
          <div class="label">便携版</div>
          <div class="value">PortableBuild 开关，不写卸载注册表</div>
        </div>
        <div class="info-item">
          <div class="label">安装路径</div>
          <div class="value">默认 {localappdata}，每用户独立目录</div>
        </div>
        <div class="info-item">
          <div class="label">卸载前清理</div>
          <div class="value">安装前删除旧版本，实现真正升级</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>界面说明</h2>
      <div class="ui-guide">
        <div class="ui-item">
          <strong>项目管理</strong>
          <p>顶部工具栏切换不同项目配置，支持新建、重命名、删除</p>
        </div>
        <div class="ui-item">
          <strong>表单区</strong>
          <p>左侧填写应用信息、版本、编译开关，实时校验</p>
        </div>
        <div class="ui-item">
          <strong>配置摘要</strong>
          <p>右侧 JSON 格式预览，直观看到当前配置</p>
        </div>
        <div class="ui-item">
          <strong>日志与进度</strong>
          <p>底部实时显示编译日志和进度条，成功变绿、失败标红</p>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>进阶用法</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>如何携带额外文件？</h4>
          <p>在界面「附加来源」区域点击「添加文件」或「添加目录」，指定源路径和安装目标目录。支持多个文件/目录同时打包。</p>
        </div>
        <div class="faq-item">
          <h4>如何做便携版？</h4>
          <p>勾选编译开关中的「便携版」，打包产物名自动加 _Portable 后缀，不写卸载注册表，解压即能用。</p>
        </div>
        <div class="faq-item">
          <h4>需要调试安装问题怎么办？</h4>
          <p>运行安装包时加 <code>/LOG=install-debug.log</code> 参数，会生成详细的安装日志文件。</p>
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
