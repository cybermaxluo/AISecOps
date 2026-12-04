<script setup>
import { useData } from 'vitepress'
const { frontmatter } = useData()
</script>

<template>
  <div class="book-page-meta">
    <p>{{ frontmatter.bookPart }}<template v-if="frontmatter.bookChapter"> / {{ frontmatter.bookChapter }}</template></p>
    <a v-if="frontmatter.sourceUrl" :href="frontmatter.sourceUrl" target="_blank" rel="noopener noreferrer">GitHub 原文</a>
  </div>
</template>
