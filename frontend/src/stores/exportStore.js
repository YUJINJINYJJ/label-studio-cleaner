import { defineStore } from 'pinia'
import { ref } from 'vue'
import { exportApi } from '../api/exportApi'

export const useExportStore = defineStore('export', () => {
  const selectedFormat = ref('labelstudio_json')
  const options = ref({
    includePredictions: true,
    includeMetadata: true,
    flattenAnnotations: false
  })
  const formats = ref([])
  const exportResult = ref(null)
  const loading = ref(false)

  const fetchFormats = async () => {
    try {
      const response = await exportApi.getFormats()
      formats.value = response.data.formats || []
    } catch (error) {
      console.error('Failed to fetch formats:', error)
    }
  }

  const setFormat = (format) => {
    selectedFormat.value = format
  }

  const setOptions = (newOptions) => {
    options.value = { ...options.value, ...newOptions }
  }

  const exportData = async (fileIds) => {
    loading.value = true
    try {
      const response = await exportApi.exportData(fileIds, selectedFormat.value, options.value)
      exportResult.value = response.data
      return response.data
    } finally {
      loading.value = false
    }
  }

  return {
    selectedFormat,
    options,
    formats,
    exportResult,
    loading,
    fetchFormats,
    setFormat,
    setOptions,
    exportData
  }
})
