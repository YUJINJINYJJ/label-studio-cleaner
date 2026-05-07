import { defineStore } from 'pinia'
import { ref } from 'vue'
import { cleaningApi } from '../api/cleaningApi'
import { useFileStore } from './fileStore'

export const useCleaningStore = defineStore('cleaning', () => {
  const operations = ref([])
  const cleaningResult = ref(null)
  const loading = ref(false)
  const duplicateGroups = ref([])

  const addOperation = (op) => {
    operations.value.push(op)
  }

  const removeOperation = (index) => {
    operations.value.splice(index, 1)
  }

  const clearOperations = () => {
    operations.value = []
  }

  const applyCleaning = async (fileIds) => {
    if (operations.value.length === 0) {
      throw new Error('请先添加清洗操作')
    }

    loading.value = true
    try {
      const response = await cleaningApi.applyCleaning(fileIds, operations.value)
      cleaningResult.value = response.data
      await useFileStore().fetchFiles()
      return response.data
    } finally {
      loading.value = false
    }
  }

  const detectDuplicates = async (fileIds) => {
    loading.value = true
    try {
      const response = await cleaningApi.detectDuplicates(fileIds)
      duplicateGroups.value = response.data.groups || []
      return response.data
    } finally {
      loading.value = false
    }
  }

  return {
    operations,
    cleaningResult,
    loading,
    duplicateGroups,
    addOperation,
    removeOperation,
    clearOperations,
    applyCleaning,
    detectDuplicates
  }
})
