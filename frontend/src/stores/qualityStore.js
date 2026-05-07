import { defineStore } from 'pinia'
import { ref } from 'vue'
import { qualityApi } from '../api/qualityApi'

export const useQualityStore = defineStore('quality', () => {
  const report = ref(null)
  const loading = ref(false)

  const generateReport = async (fileIds) => {
    loading.value = true
    try {
      const response = await qualityApi.getReport(fileIds)
      report.value = response.data
      return response.data
    } finally {
      loading.value = false
    }
  }

  const getOverview = async (fileIds) => {
    try {
      const response = await qualityApi.getOverview(fileIds)
      return response.data
    } catch (error) {
      console.error('Failed to get overview:', error)
      throw error
    }
  }

  const getStats = async (fileIds) => {
    try {
      const response = await qualityApi.getStats(fileIds)
      return response.data
    } catch (error) {
      console.error('Failed to get stats:', error)
      throw error
    }
  }

  return {
    report,
    loading,
    generateReport,
    getOverview,
    getStats
  }
})
