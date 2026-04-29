<template>
  <div class="settings-page">
    <router-link to="/" class="back-link">← 返回阅读</router-link>
    
    <h1 class="settings-title">设置</h1>
    
    <div class="settings-section">
      <h3>音频服务配置</h3>
      
      <div class="form-group">
        <label for="api-link">API 基础链接</label>
        <input 
          id="api-link"
          v-model="apiLink"
          type="text"
          placeholder="例如: https://example.com/audio"
        />
        <p class="form-hint">
          输入音频资源的基础链接。章节中的 [sanyueqi/xxx.wav] 标记会被转换为 {{ apiLink || 'apilink' }}/sanyueqi/xxx.wav
        </p>
      </div>
      
      <button class="btn" @click="saveSettings" :disabled="saving">
        {{ saving ? '保存中...' : '保存设置' }}
      </button>
      
      <div v-if="saveMessage" class="save-message" :class="saveMessageType">
        {{ saveMessage }}
      </div>
    </div>
    
    <div class="settings-section">
      <h3>使用说明</h3>
      <div style="color: var(--text-muted); line-height: 1.8;">
        <p><strong>1. 阅读章节：</strong>从左侧目录选择章节开始阅读。</p>
        <p><strong>2. 播放语音：</strong>当章节包含语音标记时，文字后会显示 [播放语音] 按钮，点击即可播放。</p>
        <p><strong>3. 自动播放：</strong>如果当前章节支持语音，标题栏会显示"自动播放"按钮，点击后会依次播放所有语音。</p>
        <p><strong>4. 上一章/下一章：</strong>使用阅读界面顶部的按钮切换章节。</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useReaderStore } from '../stores/reader'

const readerStore = useReaderStore()

const apiLink = ref('')
const saving = ref(false)
const saveMessage = ref('')
const saveMessageType = ref('success')

onMounted(() => {
  apiLink.value = readerStore.apiLink || ''
})

async function saveSettings() {
  saving.value = true
  saveMessage.value = ''
  
  try {
    await readerStore.saveSettings(apiLink.value)
    saveMessage.value = '设置保存成功！'
    saveMessageType.value = 'success'
    
    setTimeout(() => {
      saveMessage.value = ''
    }, 3000)
  } catch (error) {
    saveMessage.value = '保存失败，请重试'
    saveMessageType.value = 'error'
  } finally {
    saving.value = false
  }
}
</script>

<style scoped>
.save-message {
  margin-top: 16px;
  padding: 12px 16px;
  border-radius: 4px;
}

.save-message.success {
  background-color: rgba(46, 204, 113, 0.1);
  color: #2ecc71;
}

.save-message.error {
  background-color: rgba(231, 76, 60, 0.1);
  color: #e74c3c;
}
</style>
