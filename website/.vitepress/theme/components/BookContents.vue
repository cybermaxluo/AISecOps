<script setup>
import { withBase } from 'vitepress'
import book from '../../book.json'
</script>

<template>
  <main class="contents-page">
    <header class="contents-header"><p class="eyebrow">AISecOps · 阅读目录</p><h1>全书目录</h1><p>{{ book.counts.parts }} 个部分，{{ book.counts.chapters }} 章。从企业安全的基础问题，读到 AI 的应用与防护。</p></header>
    <section v-for="(part, index) in book.parts" :key="part.title" class="contents-part">
      <div class="contents-part-heading"><span>{{ String(index + 1).padStart(2, '0') }}</span><h2>{{ part.title }}</h2><a class="part-intro" :href="withBase(part.link)">部分导读</a></div>
      <div v-for="chapter in part.chapters" :key="chapter.number" class="contents-chapter">
        <a :href="withBase(chapter.link)" class="chapter-row">
          <span class="chapter-row-number">第 {{ chapter.number }} 章</span><strong>{{ chapter.title }}</strong><span class="chapter-destination available">阅读本章</span>
        </a>
        <details class="chapter-sections">
          <summary>查看 {{ chapter.sections.length - 1 }} 节内容</summary>
          <ol>
            <li v-for="section in chapter.sections.slice(1)" :key="section.link"><a :href="withBase(section.link)">{{ section.text }}</a></li>
          </ol>
        </details>
      </div>
    </section>
  </main>
</template>
