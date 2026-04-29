<template>
  <div class="chapter-content">
    <template v-for="(segment, index) in parsedContent" :key="index">
      <template v-if="segment.type === 'text'">
        <span>{{ segment.text }}</span>
      </template>
      <template v-else-if="segment.type === 'audio'">
        <span 
          class="audio-link"
          :class="{ playing: isCurrentAudio(segment.index) }"
          @click="playAudio(segment.index)"
        >
          [播放语音]
        </span>
      </template>
      <br v-if="segment.break" />
    </template>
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

const parsedContent = computed(() => {
  const result = []
  const audioPattern = /\[([^\]]+\.wav)\]/g
  let lastIndex = 0
  let match
  let audioIndex = 0
  
  const content = props.content || ''
  
  while ((match = audioPattern.exec(content)) !== null) {
    if (match.index > lastIndex) {
      const textBefore = content.slice(lastIndex, match.index)
      const lines = textBefore.split('\n')
      
      lines.forEach((line, lineIndex) => {
        if (lineIndex > 0) {
          result.push({ type: 'break', break: true })
        }
        if (line) {
          result.push({ type: 'text', text: line })
        }
      })
    }
    
    result.push({ 
      type: 'audio', 
      index: audioIndex,
      path: match[1]
    })
    
    audioIndex++
    lastIndex = match.index + match[0].length
  }
  
  if (lastIndex < content.length) {
    const remainingText = content.slice(lastIndex)
    const lines = remainingText.split('\n')
    
    lines.forEach((line, lineIndex) => {
      if (lineIndex > 0) {
        result.push({ type: 'break', break: true })
      }
      if (line) {
        result.push({ type: 'text', text: line })
      }
    })
  }
  
  return result
})

function isCurrentAudio(index) {
  return currentAudioIndex.value === index
}

function playAudio(index) {
  emit('audio-click', index)
}
</script>

<style scoped>
.chapter-content {
  white-space: pre-wrap;
  line-height: 2;
}

.audio-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 8px;
  background-color: rgba(52, 152, 219, 0.1);
  border-radius: 4px;
  border: 1px solid rgba(52, 152, 219, 0.3);
}

.audio-link:hover {
  background-color: rgba(52, 152, 219, 0.2);
}

.audio-link.playing {
  background-color: rgba(46, 204, 113, 0.2);
  border-color: rgba(46, 204, 113, 0.3);
  color: #2ecc71;
}
</style>
