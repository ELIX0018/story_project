<template>
  <div class="chapter-content">
    <template v-for="(segment, index) in parsedContent" :key="index">
      <template v-if="segment.type === 'break'">
        <br />
      </template>
      <template v-else-if="segment.type === 'audio-line'">
        <span 
          class="audio-sentence"
          :class="{ 
            playing: isCurrentAudio(segment.audioIndex),
            disabled: !hasApiLink
          }"
          @click="playAudio(segment.audioIndex)"
        >
          {{ segment.text }}
          <span class="audio-indicator">
            {{ isCurrentAudio(segment.audioIndex) ? '🔊' : '🔈' }}
          </span>
        </span>
        <br />
      </template>
      <template v-else>
        <span>{{ segment.text }}</span>
        <br v-if="segment.break" />
      </template>
    </template>
    
    <div v-if="hasAudioMarkers && !hasApiLink" class="api-hint">
      <span class="hint-icon">💡</span>
      <span>检测到语音标记，请先在设置页面配置音频 API 链接后才能播放。</span>
      <router-link to="/settings" class="hint-link">前往设置</router-link>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useReaderStore } from '../stores/reader'

const props = defineProps({
  content: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['audio-click'])

const readerStore = useReaderStore()

const currentAudioIndex = computed(() => readerStore.currentAudioIndex)
const isAutoPlaying = computed(() => readerStore.isAutoPlaying)
const apiLink = computed(() => readerStore.apiLink)

const hasApiLink = computed(() => !!apiLink.value)

const parsedContent = computed(() => {
  const result = []
  const audioPattern = /\[([^\]]+\.wav)\]/g
  const content = props.content || ''
  
  const lines = content.split('\n')
  let globalAudioIndex = 0
  
  lines.forEach((line) => {
    const matches = []
    let match
    
    audioPattern.lastIndex = 0
    while ((match = audioPattern.exec(line)) !== null) {
      matches.push({
        index: match.index,
        length: match[0].length,
        path: match[1]
      })
    }
    
    if (matches.length === 0) {
      if (line) {
        result.push({ type: 'text', text: line, break: false })
      }
      result.push({ type: 'break' })
      return
    }
    
    const audioIndices = []
    let processedLine = line
    let offset = 0
    
    matches.forEach((match, localIndex) => {
      const startPos = match.index - offset
      const endPos = startPos + match.length
      
      processedLine = processedLine.slice(0, startPos) + processedLine.slice(endPos)
      offset += match.length
      
      audioIndices.push(globalAudioIndex)
      globalAudioIndex++
    })
    
    processedLine = processedLine.trim()
    
    if (processedLine) {
      result.push({
        type: 'audio-line',
        text: processedLine,
        audioIndex: audioIndices[0],
        allAudioIndices: audioIndices
      })
    } else {
      result.push({ type: 'break' })
    }
  })
  
  return result
})

const hasAudioMarkers = computed(() => {
  return parsedContent.value.some(seg => seg.type === 'audio-line')
})

function isCurrentAudio(index) {
  return currentAudioIndex.value === index
}

function playAudio(index) {
  if (!hasApiLink.value) {
    return
  }
  emit('audio-click', index)
}
</script>

<style scoped>
.chapter-content {
  white-space: normal;
  line-height: 2;
  position: relative;
}

.audio-sentence {
  display: inline;
  padding: 2px 6px;
  margin: 0 2px;
  background-color: rgba(52, 152, 219, 0.1);
  border-radius: 4px;
  border: 1px solid rgba(52, 152, 219, 0.3);
  cursor: pointer;
  transition: all 0.2s;
  color: var(--text-color);
}

.audio-sentence:hover:not(.disabled) {
  background-color: rgba(52, 152, 219, 0.2);
  border-color: rgba(52, 152, 219, 0.5);
}

.audio-sentence.playing {
  background-color: rgba(46, 204, 113, 0.15);
  border-color: rgba(46, 204, 113, 0.4);
  color: #2ecc71;
}

.audio-sentence.disabled {
  opacity: 0.7;
  cursor: not-allowed;
  background-color: rgba(150, 150, 150, 0.1);
  border-color: rgba(150, 150, 150, 0.2);
}

.audio-indicator {
  margin-left: 6px;
  font-size: 14px;
  opacity: 0.8;
}

.api-hint {
  position: fixed;
  bottom: 80px;
  left: 50%;
  transform: translateX(-50%);
  background-color: var(--secondary-color);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  padding: 12px 20px;
  display: flex;
  align-items: center;
  gap: 10px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  z-index: 100;
  font-size: 14px;
}

.hint-icon {
  font-size: 18px;
}

.hint-link {
  color: var(--accent-color);
  text-decoration: none;
  margin-left: 8px;
}

.hint-link:hover {
  text-decoration: underline;
}
</style>
