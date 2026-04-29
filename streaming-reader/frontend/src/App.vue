<template>
  <div class="layout">
    <aside class="sidebar">
      <div class="sidebar-header">
        <h1>流媒体读物</h1>
        <router-link to="/settings" class="settings-btn">
          <span>⚙️</span>
        </router-link>
      </div>
      <div class="sidebar-content">
        <BookTree />
      </div>
    </aside>
    <main class="main-content">
      <router-view />
    </main>
    <AudioPlayer v-if="hasAudioLinks || isAutoPlaying" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useReaderStore } from './stores/reader'
import BookTree from './components/BookTree.vue'
import AudioPlayer from './components/AudioPlayer.vue'

const readerStore = useReaderStore()

const hasAudioLinks = computed(() => readerStore.hasAudioLinks)
const isAutoPlaying = computed(() => readerStore.isAutoPlaying)
</script>
