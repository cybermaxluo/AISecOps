import { defineConfig } from 'vitepress'
import book from './book.json'
import { slug } from 'github-slugger'
import footnote from 'markdown-it-footnote'

export default defineConfig({
  lang: 'zh-CN',
  title: 'AISecOps',
  description: 'AI 驱动的安全体系。面向安全负责人、架构师与工程师的开放阅读书籍。',
  base: '/AISecOps/',
  srcDir: '.generated',
  sitemap: { hostname: 'https://cybermaxluo.github.io/AISecOps/' },
  appearance: true,
  cleanUrls: false,
  head: [ ['meta', { name: 'theme-color', content: '#6251b5' }]],
  markdown: {
    anchor: { slugify: slug },
    headers: { slugify: slug },
    theme: { light: 'github-light', dark: 'github-dark' },
    config(md) {
      md.use(footnote)
      // 行内代码中的 GitHub Actions / 模板表达式按原文显示。
      md.renderer.rules.code_inline = (tokens, index) => `<code v-pre>${md.utils.escapeHtml(tokens[index].content)}</code>`
      const fence = md.renderer.rules.fence!
      md.renderer.rules.fence = (tokens, index, options, env, self) => {
        if (tokens[index].info.trim() === 'mermaid') {
          return `<MermaidFigure code="${encodeURIComponent(tokens[index].content)}" />`
        }
        return fence(tokens, index, options, env, self)
      }
      const image = md.renderer.rules.image!
      md.renderer.rules.image = (tokens, index, options, env, self) => {
        const token = tokens[index]
        token.attrSet('loading', 'lazy')
        token.attrSet('decoding', 'async')
        let linkDepth = 0
        for (const before of tokens.slice(0, index)) {
          if (before.type === 'link_open') linkDepth++
          if (before.type === 'link_close') linkDepth--
        }
        if (!linkDepth) {
          token.attrSet('tabindex', '0')
          token.attrSet('role', 'button')
          token.attrSet('aria-label', '放大图示：' + token.content)
        }
        return image(tokens, index, options, env, self)
      }
    }
  },
  themeConfig: {
    siteTitle: 'AISecOps',
    nav: [
      { text: '全书目录', link: '/contents' },
      { text: '阅读指南', link: '/preface' },
      { text: '术语表', link: '/glossary' },
      { text: '作者团队', link: '/authors' }
    ],
    sidebar: [
      { text: '开始阅读', items: [{ text: '阅读指南', link: '/preface' }, { text: '全书目录', link: '/contents' }] },
      ...book.parts.map(part => ({
        text: '第 ' + part.number + ' 部分 · ' + part.title,
        link: part.link,
        collapsed: true,
        items: part.chapters.map(chapter => ({
          text: '第 ' + chapter.number + ' 章 · ' + chapter.title,
          link: chapter.link,
          collapsed: true,
          items: chapter.sections
        }))
      })),
      { text: '查阅', items: [{ text: '术语表', link: '/glossary' }, { text: '安全框架与标准映射', link: '/frameworks' }, { text: '作者团队', link: '/authors' }, { text: '参与贡献', link: '/contributing' }, { text: '关于本书', link: '/about-book' }] }
    ],
    outline: { level: [2, 3], label: '本页目录' },
    sidebarMenuLabel: '章节目录',
    returnToTopLabel: '返回顶部',
    darkModeSwitchLabel: '切换深浅色',
    lightModeSwitchTitle: '切换浅色模式',
    darkModeSwitchTitle: '切换深色模式',
    docFooter: { prev: '上一节', next: '下一节' },
    socialLinks: [{ icon: 'github', link: 'https://github.com/cybermaxluo/AISecOps' }],
    search: { provider: 'local', options: {
      miniSearch: { options: { tokenize: (text) => Array.from(new Intl.Segmenter('zh-CN', { granularity: 'word' }).segment(text)).filter(part => part.isWordLike).map(part => part.segment) } },
      locales: { root: { translations: {
        button: { buttonText: '搜索书中内容', buttonAriaLabel: '搜索书中内容' },
        modal: { displayDetails: '显示详情', resetButtonTitle: '清空搜索', backButtonTitle: '关闭搜索', noResultsText: '未找到相关内容', footer: { selectText: '选择', navigateText: '切换', closeText: '关闭' } }
      } } }
    } },
    footer: {
      message: '<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/">CC BY-NC-SA 4.0</a>',
      copyright: '© 2026 Max Luo 与 AISecOps 联合作者'
    }
  }
})
