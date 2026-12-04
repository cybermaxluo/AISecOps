import DefaultTheme from 'vitepress/theme'
import { h } from 'vue'
import BookHome from './components/BookHome.vue'
import BookContents from './components/BookContents.vue'
import ReaderTools from './components/ReaderTools.vue'
import BookPageHeader from './components/BookPageHeader.vue'
import MermaidFigure from './components/MermaidFigure.vue'
import './style.css'

export default {
  extends: DefaultTheme,
  Layout: () => h(DefaultTheme.Layout, null, {
    'doc-before': () => h(BookPageHeader),
    'layout-bottom': () => h(ReaderTools)
  }),
  enhanceApp({ app }) {
    app.component('BookHome', BookHome)
    app.component('BookContents', BookContents)
    app.component('MermaidFigure', MermaidFigure)
  }
}
