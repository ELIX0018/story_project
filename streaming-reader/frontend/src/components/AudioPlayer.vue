<template>
  <div class="audio-player" v-if="currentAudioUrl">
    <div class="audio-player-info">
      <div class="audio-player-title">
        {{ currentAudioTitle }}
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
import { ref, computed, watch, onUnmounted } from 'vue'
import { useReaderStore } from '../stores/reader'

const readerStore = useReaderStore()

const audioRef = ref(null)
const isPlaying = ref(false)
const currentTime = ref(0)
const duration = ref(0)

const audioUrls = computed(() => readerStore.audioUrls)
const currentAudioIndex = computed(() => readerStore.currentAudioIndex)
const isAutoPlaying = computed(() => readerStore.isAutoPlaying)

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
    return parts[parts.length - 1] || `音频 ${currentAudioIndex.value + 1}`
  }
  return `音频 ${currentAudioIndex.value + 1}`
})

const progressPercent = computed(() => {
  if (duration.value > 0) {
    return (currentTime.value / duration.value) * 100
  }
  return 0
})

const hasPrevious = computed(() => currentAudioIndex.value > 0)
const hasNext = computed(() => currentAudioIndex.value < audioUrls.value.length - 1)

function initAudio() {
  if (audioRef.value) {
    audioRef.value.pause()
  }
  
  if (currentAudioUrl.value) {
    audioRef.value = new Audio(currentAudioUrl.value)
    audioRef.value.addEventListener('timeupdate', onTimeUpdate)
    audioRef.value.addEventListener('loadedmetadata', onLoadedMetadata)
    audioRef.value.addEventListener('ended', onEnded)
    audioRef.value.addEventListener('error', onError)
  }
}

function onTimeUpdate() {
  if (audioRef.value) {
    currentTime.value = audioRef.value.currentTime
  }
}

function onLoadedMetadata() {
  if (audioRef.value) {
    duration.value = audioRef.value.duration
  }
}

function onEnded() {
  if (isAutoPlaying.value) {
    playNext()
  } else {
    isPlaying.value = false
  }
}

function onError() {
  console.error('音频加载失败:', currentAudioUrl.value)
  if (isAutoPlaying.value) {
    playNext()
  } else {
    isPlaying.value = false
  }
}

function togglePlay() {
  if (!audioRef.value) return
  
  if (isPlaying.value) {
    audioRef.value.pause()
    isPlaying.value = false
  } else {
    audioRef.value.play().catch(e => {
      console.error('播放失败:', e)
    })
    isPlaying.value = true
  }
}

function playPrevious() {
  if (hasPrevious.value) {
    readerStore.setAudioIndex(currentAudioIndex.value - 1)
  }
}

function playNext() {
  if (hasNext.value) {
    readerStore.setAudioIndex(currentAudioIndex.value + 1)
  } else {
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

watch(currentAudioIndex, (newIndex) => {
  if (newIndex >= 0 && newIndex < audioUrls.value.length) {
    initAudio()
    if (isAutoPlaying.value || isPlaying.value) {
      audioRef.value?.play().catch(e => {
        console.error('播放失败:', e)
      })
      isPlaying.value = true
    }
  }
}, { immediate: true })

watch(isAutoPlaying, (autoPlaying) => {
  if (autoPlaying && currentAudioIndex.value < 0 && audioUrls.value.length > 0) {
    readerStore.setAudioIndex(0)
  }
  if (autoPlaying && audioRef.value) {
    audioRef.value.play().catch(e => {
      console.error('播放失败:', e)
    })
    isPlaying.value = true
  }
})

onUnmounted(() => {
  if (audioRef.value) {
    audioRef.value.pause()
    audioRef.value = null
  }
})
</script>
