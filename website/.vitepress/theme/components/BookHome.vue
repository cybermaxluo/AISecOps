<script setup>
import { withBase } from 'vitepress'
import book from '../../book.json'

function sectionCount(number) {
  const chapter = book.parts.flatMap(part => part.chapters).find(chapter => chapter.number === number)
  return (chapter.sections.length - 1) + ' 节正文与摘要'
}
const paths = [
  { label: '先建立全局认识', title: '企业架构基础', number: '01', link: '/read/ch01/', description: '从业务目标出发，理解企业架构与安全架构怎样衔接。', note: sectionCount(1) },
  { label: '直接进入 AI 专题', title: 'AI 驱动网络安全', number: '17', link: '/read/ch17/', description: '从智能体架构、自主等级，到各安全领域的应用与落地。', note: sectionCount(17) }
]
</script>

<template>
  <main class="book-home">
    <section class="book-hero" aria-labelledby="book-title">
      <div class="hero-copy">
        <p class="eyebrow">AISecOps · 开放阅读</p>
        <h1 id="book-title">AI 驱动的<br><span>安全体系</span></h1>
        <p class="hero-subtitle">给安全负责人、架构师与工程师的一本书。</p>
        <p class="hero-description">从治理与架构，到工程实践与 AI 智能体。理解该做什么、为什么做，以及方案在什么条件下会失效。</p>
        <div class="hero-actions">
          <a class="book-button primary" :href="withBase('/read/ch01/')">开始阅读</a>
          <a class="book-button secondary" :href="withBase('/contents.html')">浏览全书目录</a>
        </div>
        <p class="hero-author"><a :href="withBase('/authors.html')">Max Luo 主编 · 联合作者共同编写</a></p>
      </div>
      <aside class="book-cover" aria-label="AISecOps 书籍封面">
        <div class="cover-top"><span>AISecOps</span><span>OPEN BOOK</span></div>
        <div class="cover-title">AI 驱动的<br>安全体系</div>
        <p class="cover-subtitle">AI-Driven<br>Enterprise Security</p>
        <div class="cover-topics">
          <div><span>AI for Cybersecurity</span><strong>用 AI 做安全</strong></div>
          <div><span>Security for AI</span><strong>保护 AI 系统</strong></div>
        </div>
        <div class="cover-bottom"><span>战略 · 架构 · 工程 · 实践</span><span>Max Luo & Contributors</span></div>
      </aside>
    </section>

    <section class="book-facts" aria-label="全书规模">
      <div><strong>{{ book.counts.parts }}</strong><span>部分</span></div>
      <div><strong>{{ book.counts.chapters }}</strong><span>章</span></div>
      <div><strong>{{ book.counts.sections }}</strong><span>分节内容</span></div>
      <p>一套从企业安全基础<br>通向 AI 安全实践的知识结构。</p>
    </section>

    <section class="start-reading" aria-labelledby="start-title">
      <div class="section-intro"><div><p class="eyebrow">阅读入口</p><h2 id="start-title">选一个起点，读进去。</h2></div><p>可以顺序阅读，也可以从你正在面对的问题开始。</p></div>
      <div class="reading-paths">
        <a v-for="path in paths" :key="path.number" class="reading-path" :href="withBase(path.link)">
          <div class="path-top"><span>{{ path.label }}</span><span class="chapter-number">CHAPTER {{ path.number }}</span></div>
          <h3>{{ path.title }}</h3>
          <p>{{ path.description }}</p>
          <div class="path-bottom"><span>{{ path.note }}</span><strong>阅读本章</strong></div>
        </a>
      </div>
    </section>

    <section class="book-map" aria-labelledby="map-title">
      <div class="section-intro"><div><p class="eyebrow">全书结构</p><h2 id="map-title">从体系到实践。</h2></div><a class="text-link" :href="withBase('/contents.html')">查看全书目录</a></div>
      <ol class="parts-list">
        <li v-for="(part, index) in book.parts" :key="part.title">
          <span class="part-number">{{ String(index + 1).padStart(2, '0') }}</span>
          <h3>{{ part.title }}</h3>
          <span class="part-chapters">第 {{ part.chapters[0].number }}<template v-if="part.chapters.length > 1">—{{ part.chapters.at(-1).number }}</template> 章</span>
        </li>
      </ol>
    </section>

    <section class="book-note">
      <p class="eyebrow">关于这本书</p>
      <blockquote>给出判断，并说明判断的依据<br class="desktop-break">和它会在什么条件下失效。</blockquote>
      <div><p>阅读前言，了解本书的写法、阅读路径与适用范围。</p><a class="text-link" :href="withBase('/preface.html')">阅读前言</a></div>
    </section>
  </main>
</template>
