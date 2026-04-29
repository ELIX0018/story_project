<template>
  <div class="tree-node">
    <div 
      v-if="node.type === 'directory'"
      class="tree-node-folder"
      @click="toggleFolder"
    >
      <span class="folder-icon">{{ isExpanded ? '▼' : '▶' }}</span>
      <span>{{ node.name }}</span>
    </div>
    <div 
      v-else
      class="tree-node-file"
      :class="{ active: node.path === currentPath }"
      @click="selectFile"
    >
      <span>📄</span>
      <span>{{ node.name }}</span>
    </div>
    <div v-if="node.type === 'directory' && isExpanded && node.children" class="tree-children">
      <TreeNode 
        v-for="child in node.children" 
        :key="child.path"
        :node="child"
        :current-path="currentPath"
      />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useReaderStore } from '../stores/reader'

const props = defineProps({
  node: {
    type: Object,
    required: true
  },
  currentPath: {
    type: String,
    default: ''
  }
})

const router = useRouter()
const readerStore = useReaderStore()

const isExpanded = computed(() => readerStore.isFolderExpanded(props.node.path))

function toggleFolder() {
  readerStore.toggleFolder(props.node.path)
}

function selectFile() {
  router.push(`/read/${props.node.path}`)
}
</script>
