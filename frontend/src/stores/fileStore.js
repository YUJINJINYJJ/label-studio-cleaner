import { defineStore } from 'pinia'
import { ref } from 'vue'
import { fileApi } from '../api/fileApi'

export const useFileStore = defineStore('file', () => {
  const files = ref([])
  const currentFile = ref(null)
  const previewData = ref(null)
  const uploadProgress = ref({})
  const loading = ref(false)
  const selectedFiles = ref([])

  const fetchFiles = async () => {
    loading.value = true
    try {
      const response = await fileApi.getFiles()
      files.value = response.data.files || []
    } catch (error) {
      console.error('Failed to fetch files:', error)
    } finally {
      loading.value = false
    }
  }

  const uploadFile = async (file) => {
    try {
      const response = await fileApi.uploadFile(file)
      files.value.unshift({
        id: response.data.id,
        filename: response.data.filename,
        size: response.data.size,
        status: response.data.status
      })
      return response.data
    } catch (error) {
      console.error('Failed to upload file:', error)
      throw error
    }
  }

  const uploadBatch = async (fileList) => {
    try {
      const response = await fileApi.uploadBatch(fileList)
      await fetchFiles()
      return response.data
    } catch (error) {
      console.error('Failed to upload files:', error)
      throw error
    }
  }

  const getPreview = async (fileId) => {
    try {
      const response = await fileApi.getFilePreview(fileId)
      previewData.value = response.data
      return response.data
    } catch (error) {
      console.error('Failed to get preview:', error)
      throw error
    }
  }

  const deleteFile = async (fileId) => {
    try {
      await fileApi.deleteFile(fileId)
      files.value = files.value.filter(f => f.id !== fileId)
      selectedFiles.value = selectedFiles.value.filter(id => id !== fileId)
    } catch (error) {
      console.error('Failed to delete file:', error)
      throw error
    }
  }

  const mergeFiles = async (fileIds, outputFilename) => {
    try {
      const response = await fileApi.mergeFiles(fileIds, outputFilename)
      await fetchFiles()
      return response.data
    } catch (error) {
      console.error('Failed to merge files:', error)
      throw error
    }
  }

  const toggleFileSelection = (fileId) => {
    const index = selectedFiles.value.indexOf(fileId)
    if (index === -1) {
      selectedFiles.value.push(fileId)
    } else {
      selectedFiles.value.splice(index, 1)
    }
  }

  const clearSelection = () => {
    selectedFiles.value = []
  }

  return {
    files,
    currentFile,
    previewData,
    uploadProgress,
    loading,
    selectedFiles,
    fetchFiles,
    uploadFile,
    uploadBatch,
    getPreview,
    deleteFile,
    mergeFiles,
    toggleFileSelection,
    clearSelection
  }
})
