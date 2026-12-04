<script>
// Mermaid 配置是全局状态，按顺序绘制以避免切换主题时相互覆盖。
let sequence = 0
let renderQueue = Promise.resolve()
</script>

<script setup>
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import { useData } from 'vitepress'

const props = defineProps({ code: { type: String, required: true } })
const { isDark } = useData()
const src = ref('')
const error = ref('')
let revision = 0
let mounted = false

function render() {
  if (!mounted) return
  const current = ++revision
  const code = props.code
  const dark = isDark.value
  error.value = ''
  renderQueue = renderQueue.then(async () => {
    if (current !== revision) return
    try {
      const mermaid = (await import('mermaid')).default
      mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', theme: dark ? 'dark' : 'default', htmlLabels: false, fontFamily: 'sans-serif' })
      const { svg } = await mermaid.render('book-mermaid-' + ++sequence, decodeURIComponent(code))
      // 给 SVG 明确的像素尺寸，让查看器的“实际大小”使用图本身的尺寸。
      const element = new DOMParser().parseFromString(svg, 'image/svg+xml').documentElement
      const { width, height } = element.viewBox.baseVal
      if (!(width > 0 && height > 0)) throw new Error('图示尺寸无效')
      element.setAttribute('width', String(width))
      element.setAttribute('height', String(height))
      if (current === revision) src.value = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(element))
    } catch {
      if (current === revision) { src.value = ''; error.value = '图示暂时无法显示，请刷新页面重试。' }
    }
  })
}
onMounted(() => { mounted = true; render() })
watch([isDark, () => props.code], render)
onBeforeUnmount(() => { mounted = false; revision++ })
</script>

<template>
  <figure class="mermaid-figure">
    <img v-if="src" :src="src" alt="章节知识结构图" role="button" tabindex="0" aria-label="放大章节知识结构图">
    <p v-else role="status">{{ error || '正在绘制知识结构图…' }}</p>
    <figcaption>章节知识结构 · 点击图示可放大</figcaption>
  </figure>
</template>
