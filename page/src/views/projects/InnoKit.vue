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
      <h2>项目定位</h2>
      <p>
        inno-kit 是基于 Inno Setup 6.7.3（Unicode）的 Windows 客户端安装包制作模板。它内置 Inno Setup 编译器，
        提供 Rust / windui 图形化配置台，让制作安装包变得简单直观、开箱即用。
      </p>
    </section>

    <section class="section-card">
      <h2>背景与目标</h2>
      <p>
        设计理念是「配置集中，模板不动」——所有可配置项集中在 <code>build.json</code>，主安装脚本 <code>Main.iss</code> 是模板文件、永不修改。
      </p>
      <p>
        目标是让打包可复现且安全：每次打包生成临时脚本，编译成功后才写回配置，失败或超时保持原值，不会污染原始配置；发布目录自包含，拷走即可用。
      </p>
    </section>

    <section class="section-card">
      <h2>主要功能</h2>
      <ul class="feature-list">
        <li>应用信息 / 版本 / GUID 配置，支持主版本、次版本、修订号 +1 与生成新 GUID</li>
        <li>编译开关：x64 构建、安装前清理旧版、文件关联、便携版、仅装新版本等</li>
        <li>附加来源 extraSources：主程序之外追加文件或目录，可指定目标子目录与是否递归</li>
        <li>多项目配置：profiles 目录管理多个项目，支持切换 / 另存为 / 重命名 / 删除</li>
        <li>图形化配置台：左侧表单、右侧配置摘要、底部实时日志与进度条，后台线程打包不卡顿</li>
        <li>编译器路径自动探测：随包 ISCC.exe → 环境变量 ISCC_PATH → 常见安装目录 → PATH</li>
        <li>产物按版本命名，便携版自动加 _Portable 后缀；支持打开 dist 与 /LOG 调试安装</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>适用场景</h2>
      <ul class="feature-list">
        <li>把 Windows 客户端 exe 打成标准安装包，供终端用户安装</li>
        <li>同一套模板为多个产品 / 多个版本出包，配置彼此独立</li>
        <li>制作便携版（不写卸载注册表、解压即用）与常规安装版</li>
        <li>需要在安装包中附带 dll、配置、文档等额外文件的场景</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>核心特点</h2>
      <ul class="feature-list">
        <li><code>build.json</code> 是唯一数据源，<code>Main.iss</code> 永不改写；临时脚本编译后自动清理</li>
        <li>只有编译成功才写回配置，失败 / 超时保持原值，配置不被污染</li>
        <li>Inno Setup 编译器随包携带（release/Inno Setup/，约 12 MB 最小集），目标机器无需另装</li>
        <li>打包在后台线程执行，进度条按 ISCC 编译阶段推进，成功变绿、失败标红并停在失败阶段</li>
        <li>release/ 目录自包含：exe + 配置 + 编译器 + 产物，拷走即可使用</li>
      </ul>
    </section>

    <section class="section-card">
      <h2>使用前提</h2>
      <div class="info-grid">
        <div class="info-item">
          <div class="label">使用方式</div>
          <div class="value">直接运行 release/inno-build-gui.exe，无需 Python / Node 环境</div>
        </div>
        <div class="info-item">
          <div class="label">编译器</div>
          <div class="value">随包携带 Inno Setup 6.7.3 Unicode，确认 release/Inno Setup/ISCC.exe 存在即可</div>
        </div>
        <div class="info-item">
          <div class="label">目标系统</div>
          <div class="value">默认 x64，安装到 {localappdata}（每用户目录）；无其它运行时依赖</div>
        </div>
        <div class="info-item">
          <div class="label">重建配置台</div>
          <div class="value">改了 gui-rust/ 源码后需 Rust 工具链，运行 py -3 scripts/build_gui_rust.py 重新构建</div>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>基本操作步骤</h2>
      <ol class="steps">
        <li>解压后直接双击 <code>release/inno-build-gui.exe</code> 打开配置台</li>
        <li>在界面中填写应用名称 / 中文名、版本号、发布者信息与 GUID</li>
        <li>设置主程序 exe 路径（sourceMain 字段），确认文件存在</li>
        <li>如需携带其他文件（dll、配置、文档），在「附加来源」里添加文件 / 目录</li>
        <li>点「开始打包」（或「修订号 +1 并打包」），等待编译完成</li>
        <li>产物自动输出到 <code>release/dist/</code>，命名为 launcherclient_&lt;version&gt;.exe</li>
      </ol>
      <div class="ui-guide">
        <div class="ui-item">
          <strong>项目管理</strong>
          <p>顶部工具栏切换不同项目配置，支持新建、重命名、删除。</p>
        </div>
        <div class="ui-item">
          <strong>表单区</strong>
          <p>左侧填写应用信息、版本、编译开关，实时校验。</p>
        </div>
        <div class="ui-item">
          <strong>日志与进度</strong>
          <p>底部实时显示编译日志和进度条，成功变绿、失败标红。</p>
        </div>
      </div>
    </section>

    <section class="section-card">
      <h2>典型应用示例</h2>
      <p>
        场景一：为「音乐聚合」客户端出包——把 nameZh 设为「音乐聚合」、version 设为 1.1.6、sourceMain 指向 qsmlauncherclient.exe，
        勾选「安装前清理旧版」，点「开始打包」得到 launcherclient_1.1.6.exe，升级安装时自动清理旧目录。
      </p>
      <p>
        场景二：制作便携版——在编译开关中勾选「便携版」，产物名自动加 _Portable 后缀，不写卸载注册表、解压即用。
      </p>
    </section>

    <section class="section-card">
      <h2>注意事项</h2>
      <div class="faq">
        <div class="faq-item">
          <h4>升级版本时要同步改什么？</h4>
          <p>递增 version 不会自动改 sourceMain 里的版本号（如 dist\1.1.4\），升级时记得同步修改，否则会打到旧客户端。更换 GUID 等于新应用、与旧版共存，不是升级覆盖。</p>
        </div>
        <div class="faq-item">
          <h4>附加来源有哪些限制？</h4>
          <p>主程序只由 sourceMain 指定；extraSources 的路径不支持通配符，非法目标目录（如 ..\evil）会被拒绝。目录按内容复制，recursive 控制是否含子目录。</p>
        </div>
        <div class="faq-item">
          <h4>如何调试安装问题？</h4>
          <p>运行安装包时加 <code>/LOG=install-debug.log</code> 参数生成详细安装日志。安装器运行时行为（进程检测、旧版清理、卸载界面）需在测试机实测，静态编译无法验证。</p>
        </div>
        <div class="faq-item">
          <h4>旧版 Python 工具还能用吗？</h4>
          <p>scripts/build.py 与 build_gui.py 的路径仍写死为项目根，当前配置已迁移到 release/inno/，因此无法直接使用；日常打包请用 Rust 配置台。</p>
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
