<template>
  <div class="reader-view">
    <header class="reader-header">
      <div class="header-buttons">
        <button 
          class="btn" 
          @click="goToPrev"
          :disabled="!hasPrev"
        >
          上一章
        </button>
      </div>
      <h1 class="reader-title">{{ chapterTitle }}</h1>
      <div class="header-buttons">
        <template v-if="hasAudioLinks">
          <button 
            v-if="hasValidAudioUrls"
            class="btn btn-auto-play"
            :class="{ playing: isAutoPlaying }"
            @click="toggleAutoPlay"
          >
            {{ isAutoPlaying ? '停止自动播放' : '自动播放' }}
          </button>
          <button 
            v-else
            class="btn"
            :disabled="true"
            title="请先配置音频 API 链接"
          >
            自动播放 (需配置)
          </button>
        </template>
        <button 
          class="btn" 
          @click="goToNext"
          :disabled="!hasNext"
        >
          下一章
        </button>
      </div>
    </header>
    
    <div class="reader-content" v-if="!loading">
      <ChapterContent :content="currentChapter?.content" @audio-click="onAudioClick" />
    </div>
    
    <div class="loading" v-else>
      <p>加载中...</p>
    </div>
    
    <footer class="reader-footer" v-if="!loading">
      <div class="footer-info">
        {{ chapterInfo }}
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useReaderStore } from '../stores/reader'
import ChapterContent from '../components/ChapterContent.vue'

const route = useRoute()
const router = useRouter()
const readerStore = useReaderStore()

const loading = ref(false)

const currentChapter = computed(() => readerStore.currentChapter)
const hasAudioLinks = computed(() => readerStore.hasAudioLinks)
const hasValidAudioUrls = computed(() => readerStore.hasValidAudioUrls)
const isAutoPlaying = computed(() => readerStore.isAutoPlaying)
const apiLink = computed(() => readerStore.apiLink)

const chapterTitle = computed(() => {
  return currentChapter.value?.title || '未命名章节'
})

const hasPrev = computed(() => !!currentChapter.value?.prev_chapter)
const hasNext = computed(() => !!currentChapter.value?.next_chapter)

const chapterInfo = computed(() => {
  const parts = []
  if (hasPrev.value) parts.push('上一章')
  if (hasNext.value) parts.push('下一章')
  return parts.length > 0 ? `可切换：${parts.join('、')}` : '当前为单章节'
})

async function loadChapter(path) {
  loading.value = true
  try {
    await readerStore.fetchChapter(path)
    
    const pathParts = path.split('/')
    if (pathParts.length >= 2) {
      const bookPath = pathParts.slice(0, -1).join('/')
      if (!readerStore.isFolderExpanded(bookPath)) {
        readerStore.toggleFolder(bookPath)
      }
    }
  } catch (error) {
    console.error('加载章节失败:', error)
  } finally {
    loading.value = false
  }
}

function goToPrev() {
  if (currentChapter.value?.prev_chapter) {
    router.push(`/read/${currentChapter.value.prev_chapter}`)
  }
}

function goToNext() {
  if (currentChapter.value?.next_chapter) {
    router.push(`/read/${currentChapter.value.next_chapter}`)
  }
}

function toggleAutoPlay() {
  if (readerStore.isAutoPlaying) {
    readerStore.stopAutoPlay()
  } else {
    readerStore.startAutoPlay()
  }
}

function onAudioClick(index) {
  readerStore.setAudioIndex(index)
}

watch(
  () => route.params.path,
  (newPath) => {
    if (newPath) {
      const path = Array.isArray(newPath) ? newPath.join('/') : newPath
      loadChapter(path)
    }
  },
  { immediate: true }
)

onMounted(() => {
  readerStore.fetchSettings()
})
</script>

<style scoped>
.reader-view {
  display: flex;
  flex-direction: column;
  height: 100%;
}
</style>
