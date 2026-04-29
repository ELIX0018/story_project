<template>
  <div class="book-tree">
    <template v-for="node in books" :key="node.path">
      <TreeNode :node="node" :current-path="currentPath" />
    </template>
  </div>
</template>

<script setup>
import { onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useReaderStore } from '../stores/reader'
import TreeNode from './TreeNode.vue'

const route = useRoute()
const readerStore = useReaderStore()

const books = computed(() => readerStore.books)

const currentPath = computed(() => {
  if (route.name === 'reader' && route.params.path) {
    return Array.isArray(route.params.path) 
      ? route.params.path.join('/') 
      : route.params.path
  }
  return ''
})

onMounted(() => {
  readerStore.fetchBooks()
})
</script>

<style scoped>
.book-tree {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
</style>
