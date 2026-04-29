<template>
  <div class="audio-player" v-if="showPlayer">
    <div class="audio-player-info">
      <div class="audio-player-title">
        {{ currentAudioTitle }}
      </div>
      <div class="audio-player-error" v-if="errorMessage">
        {{ errorMessage }}
      </div>
    </div>
    <div class="audio-progress" @click="seekAudio">
      <div 
        class="audio-progress-bar" 
        :style="{ width: `${progressPercent}%` }"
      ></div>
    </div>
    <div class="audio-player-controls">
      <button class="audio-player-btn" @click="playPrevious" :disabled="!hasPrevious">
        ⏮
      </button>
      <button class="audio-player-btn" @click="togglePlay">
        {{ isPlaying ? '⏸' : '▶' }}
      </button>
      <button class="audio-player-btn" @click="playNext" :disabled="!hasNext">
        ⏭
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onUnmounted, nextTick } from 'vue'
import { useReaderStore } from '../stores/reader'

const readerStore = useReaderStore()

const audioRef = ref(null)
const isPlaying = ref(false)
const currentTime = ref(0)
const duration = ref(0)
const errorMessage = ref('')

const audioUrls = computed(() => readerStore.audioUrls)
const currentAudioIndex = computed(() => readerStore.currentAudioIndex)
const isAutoPlaying = computed(() => readerStore.isAutoPlaying)
const hasValidAudioUrls = computed(() => readerStore.hasValidAudioUrls)

const showPlayer = computed(() => {
  return hasValidAudioUrls.value && currentAudioIndex.value >= 0 && currentAudioUrl.value
})

const currentAudioUrl = computed(() => {
  if (currentAudioIndex.value >= 0 && currentAudioIndex.value < audioUrls.value.length) {
    return audioUrls.value[currentAudioIndex.value]
  }
  return null
})

const currentAudioTitle = computed(() => {
  if (readerStore.currentChapter?.audio_links?.[currentAudioIndex.value]) {
    const link = readerStore.currentChapter.audio_links[currentAudioIndex.value]
    const parts = link.split('/')
    return parts[parts.length - 1] || `音频 ${currentAudioIndex.value + 1}/${audioUrls.value.length}`
  }
  return `音频 ${currentAudioIndex.value + 1}/${audioUrls.value.length}`
})

const progressPercent = computed(() => {
  if (duration.value > 0) {
    return (currentTime.value / duration.value) * 100
  }
  return 0
})

const hasPrevious = computed(() => currentAudioIndex.value > 0)
const hasNext = computed(() => currentAudioIndex.value < audioUrls.value.length - 1)

function cleanupAudio() {
  if (audioRef.value) {
    audioRef.value.pause()
    audioRef.value.removeEventListener('timeupdate', onTimeUpdate)
    audioRef.value.removeEventListener('loadedmetadata', onLoadedMetadata)
    audioRef.value.removeEventListener('ended', onEnded)
    audioRef.value.removeEventListener('error', onError)
    audioRef.value.removeEventListener('canplay', onCanPlay)
    audioRef.value = null
  }
}

function initAudio() {
  cleanupAudio()
  errorMessage.value = ''
  
  if (!currentAudioUrl.value) {
    console.log('[AudioPlayer] 没有有效的音频 URL')
    return
  }
  
  console.log('[AudioPlayer] 初始化音频:', currentAudioUrl.value)
  
  audioRef.value = new Audio(currentAudioUrl.value)
  audioRef.value.preload = 'auto'
  
  audioRef.value.addEventListener('timeupdate', onTimeUpdate)
  audioRef.value.addEventListener('loadedmetadata', onLoadedMetadata)
  audioRef.value.addEventListener('ended', onEnded)
  audioRef.value.addEventListener('error', onError)
  audioRef.value.addEventListener('canplay', onCanPlay)
}

function onTimeUpdate() {
  if (audioRef.value) {
    currentTime.value = audioRef.value.currentTime
  }
}

function onLoadedMetadata() {
  if (audioRef.value) {
    duration.value = audioRef.value.duration
    console.log('[AudioPlayer] 音频元数据加载完成, 时长:', duration.value)
  }
}

function onCanPlay() {
  console.log('[AudioPlayer] 音频可以播放了')
}

function onEnded() {
  console.log('[AudioPlayer] 音频播放结束')
  isPlaying.value = false
  
  if (isAutoPlaying.value) {
    playNext()
  }
}

function onError(event) {
  console.error('[AudioPlayer] 音频加载错误:', event)
  console.error('[AudioPlayer] 当前 URL:', currentAudioUrl.value)
  
  if (audioRef.value?.error) {
    const errorCode = audioRef.value.error.code
    let errorText = '未知错误'
    switch (errorCode) {
      case 1: errorText = '用户中止'; break
      case 2: errorText = '网络错误'; break
      case 3: errorText = '解码错误'; break
      case 4: errorText = '资源不支持'; break
    }
    errorMessage.value = `播放失败: ${errorText} (错误码: ${errorCode})`
    console.error('[AudioPlayer] 错误详情:', errorMessage.value)
  } else {
    errorMessage.value = '音频加载失败，请检查网络连接或 API 链接配置'
  }
  
  isPlaying.value = false
  
  if (isAutoPlaying.value) {
    setTimeout(() => playNext(), 500)
  }
}

async function togglePlay() {
  if (!audioRef.value) {
    console.log('[AudioPlayer] 没有音频实例，无法播放')
    return
  }
  
  if (isPlaying.value) {
    audioRef.value.pause()
    isPlaying.value = false
    console.log('[AudioPlayer] 暂停播放')
  } else {
    try {
      console.log('[AudioPlayer] 开始播放...')
      await audioRef.value.play()
      isPlaying.value = true
      errorMessage.value = ''
      console.log('[AudioPlayer] 播放成功')
    } catch (e) {
      console.error('[AudioPlayer] 播放失败:', e)
      errorMessage.value = `播放失败: ${e.message}`
      isPlaying.value = false
    }
  }
}

function playPrevious() {
  if (hasPrevious.value) {
    console.log('[AudioPlayer] 播放上一个音频')
    readerStore.setAudioIndex(currentAudioIndex.value - 1)
  }
}

function playNext() {
  if (hasNext.value) {
    console.log('[AudioPlayer] 播放下一个音频')
    readerStore.setAudioIndex(currentAudioIndex.value + 1)
  } else {
    console.log('[AudioPlayer] 已是最后一个音频，停止自动播放')
    readerStore.stopAutoPlay()
    isPlaying.value = false
  }
}

function seekAudio(event) {
  if (!audioRef.value || !duration.value) return
  
  const rect = event.currentTarget.getBoundingClientRect()
  const percent = (event.clientX - rect.left) / rect.width
  audioRef.value.currentTime = percent * duration.value
}

watch(currentAudioIndex, async (newIndex, oldIndex) => {
  console.log(`[AudioPlayer] 音频索引变化: ${oldIndex} -> ${newIndex}`)
  
  if (newIndex >= 0 && newIndex < audioUrls.value.length) {
    initAudio()
    
    await nextTick()
    
    if (isAutoPlaying.value || isPlaying.value) {
      if (audioRef.value) {
        try {
          console.log('[AudioPlayer] 自动播放新音频')
          await audioRef.value.play()
          isPlaying.value = true
          errorMessage.value = ''
        } catch (e) {
          console.error('[AudioPlayer] 自动播放失败:', e)
          errorMessage.value = `自动播放失败: ${e.message}`
          isPlaying.value = false
        }
      }
    }
  } else if (newIndex < 0) {
    cleanupAudio()
    isPlaying.value = false
  }
}, { immediate: false })

watch(isAutoPlaying, async (autoPlaying) => {
  console.log('[AudioPlayer] 自动播放状态变化:', autoPlaying)
  
  if (autoPlaying) {
    if (currentAudioIndex.value < 0 && audioUrls.value.length > 0) {
      console.log('[AudioPlayer] 自动播放开始，设置索引为 0')
      readerStore.setAudioIndex(0)
    } else if (audioRef.value && currentAudioIndex.value >= 0) {
      try {
        console.log('[AudioPlayer] 继续播放当前音频')
        await audioRef.value.play()
        isPlaying.value = true
      } catch (e) {
        console.error('[AudioPlayer] 自动播放失败:', e)
        errorMessage.value = `自动播放失败: ${e.message}`
      }
    }
  }
})

watch(hasValidAudioUrls, (valid) => {
  console.log('[AudioPlayer] 有效音频 URL 状态:', valid)
  if (!valid) {
    cleanupAudio()
    isPlaying.value = false
  }
})

onUnmounted(() => {
  console.log('[AudioPlayer] 组件卸载，清理音频资源')
  cleanupAudio()
})
</script>

<style scoped>
.audio-player {
  position: fixed;
  bottom: 0;
  left: var(--sidebar-width);
  right: 0;
  background-color: var(--secondary-color);
  border-top: 1px solid var(--border-color);
  padding: 12px 30px;
  display: flex;
  align-items: center;
  gap: 16px;
  z-index: 1000;
}

.audio-player-info {
  flex: 1;
  min-width: 0;
}

.audio-player-title {
  font-size: 14px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.audio-player-error {
  font-size: 12px;
  color: #e74c3c;
  margin-top: 4px;
}

.audio-progress {
  flex: 1;
  height: 4px;
  background-color: var(--border-color);
  border-radius: 2px;
  overflow: hidden;
  cursor: pointer;
  min-width: 100px;
}

.audio-progress-bar {
  height: 100%;
  background-color: var(--accent-color);
  transition: width 0.1s;
}

.audio-player-controls {
  display: flex;
  gap: 10px;
}

.audio-player-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: none;
  background-color: var(--accent-color);
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  font-size: 14px;
}

.audio-player-btn:hover:not(:disabled) {
  background-color: #c73e54;
}

.audio-player-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
