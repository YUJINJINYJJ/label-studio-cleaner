import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  const uploadedFiles = ref([])
  const currentDataset = ref(null)

  const addFile = (file) => {
    uploadedFiles.value.push(file)
  }

  const removeFile = (fileId) => {
    uploadedFiles.value = uploadedFiles.value.filter(f => f.id !== fileId)
  }

  const clearFiles = () => {
    uploadedFiles.value = []
  }

  return {
    uploadedFiles,
    currentDataset,
    addFile,
    removeFile,
    clearFiles,
  }
})
