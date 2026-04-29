import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

export const useReaderStore = defineStore('reader', () => {
  const books = ref([])
  const currentChapter = ref(null)
  const currentPath = ref('')
  const expandedFolders = ref(new Set())
  const apiLink = ref('')
  const isAutoPlaying = ref(false)
  const currentAudioIndex = ref(-1)
  
  const hasAudioLinks = computed(() => {
    return currentChapter.value?.audio_links?.length > 0
  })
  
  const hasValidAudioUrls = computed(() => {
    return apiLink.value && currentChapter.value?.audio_links?.length > 0
  })
  
  const audioUrls = computed(() => {
    if (!apiLink.value || !currentChapter.value?.audio_links) {
      return []
    }
    const baseUrl = apiLink.value.replace(/\/$/, '')
    return currentChapter.value.audio_links.map(link => 
      `${baseUrl}/${link}`
    )
  })
  
  async function fetchBooks() {
    try {
      const response = await axios.get('/api/books')
      books.value = response.data.books
    } catch (error) {
      console.error('Failed to fetch books:', error)
    }
  }
  
  async function fetchChapter(path) {
    try {
      const response = await axios.get(`/api/chapter/${encodeURIComponent(path)}`)
      currentChapter.value = response.data
      currentPath.value = path
      currentAudioIndex.value = -1
      isAutoPlaying.value = false
    } catch (error) {
      console.error('Failed to fetch chapter:', error)
      throw error
    }
  }
  
  async function fetchSettings() {
    try {
      const response = await axios.get('/api/settings')
      apiLink.value = response.data.api_link || ''
    } catch (error) {
      console.error('Failed to fetch settings:', error)
    }
  }
  
  async function saveSettings(newApiLink) {
    try {
      await axios.post('/api/settings', { api_link: newApiLink })
      apiLink.value = newApiLink
    } catch (error) {
      console.error('Failed to save settings:', error)
      throw error
    }
  }
  
  function toggleFolder(path) {
    if (expandedFolders.value.has(path)) {
      expandedFolders.value.delete(path)
    } else {
      expandedFolders.value.add(path)
    }
  }
  
  function isFolderExpanded(path) {
    return expandedFolders.value.has(path)
  }
  
  function startAutoPlay() {
    if (audioUrls.value.length > 0) {
      isAutoPlaying.value = true
      currentAudioIndex.value = 0
    }
  }
  
  function stopAutoPlay() {
    isAutoPlaying.value = false
    currentAudioIndex.value = -1
  }
  
  function nextAudio() {
    if (currentAudioIndex.value < audioUrls.value.length - 1) {
      currentAudioIndex.value++
      return true
    }
    isAutoPlaying.value = false
    return false
  }
  
  function setAudioIndex(index) {
    currentAudioIndex.value = index
  }

  return {
    books,
    currentChapter,
    currentPath,
    expandedFolders,
    apiLink,
    isAutoPlaying,
    currentAudioIndex,
    hasAudioLinks,
    hasValidAudioUrls,
    audioUrls,
    fetchBooks,
    fetchChapter,
    fetchSettings,
    saveSettings,
    toggleFolder,
    isFolderExpanded,
    startAutoPlay,
    stopAutoPlay,
    nextAudio,
    setAudioIndex
  }
})
