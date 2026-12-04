<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vitepress'

const route = useRoute()
const dialog = ref(null)
const activeImage = ref({ src: '', alt: '' })
const actualSize = ref(false)
let trigger = null

function showImage(event) {
  if (event.type === 'keydown' && !['Enter', ' '].includes(event.key)) return
  const image = event.target instanceof Element && event.target.closest('.vp-doc img')
  if (!image || image.closest('a')) return
  event.preventDefault()
  trigger = image
  actualSize.value = false
  activeImage.value = { src: image.currentSrc || image.src, alt: image.alt || '书中图示' }
  dialog.value.showModal()
}
function closeImage() { dialog.value?.close() }
function restoreFocus() { trigger?.isConnected && trigger.focus({ preventScroll: true }) }
watch(() => route.path, closeImage)
onMounted(() => {
  document.addEventListener('click', showImage)
  document.addEventListener('keydown', showImage)
})
onUnmounted(() => {
  document.removeEventListener('click', showImage)
  document.removeEventListener('keydown', showImage)
})
</script>

<template>
  <Teleport to="body">
    <dialog ref="dialog" class="image-dialog" aria-label="图示放大查看" @close="restoreFocus" @click="event => event.target === dialog && closeImage()">
      <div class="image-dialog-bar"><p>{{ activeImage.alt }}</p><button type="button" :aria-pressed="actualSize" @click="actualSize = !actualSize">{{ actualSize ? '适应窗口' : '实际大小' }}</button><button type="button" autofocus @click="closeImage">关闭 <kbd>Esc</kbd></button></div>
      <div :class="['image-dialog-body', { 'actual-size': actualSize }]"><img v-if="activeImage.src" :src="activeImage.src" :alt="activeImage.alt"></div>
    </dialog>
  </Teleport>
</template>
