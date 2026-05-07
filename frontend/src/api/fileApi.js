import apiClient from './index'

export const fileApi = {
  uploadFile(file) {
    const formData = new FormData()
    formData.append('file', file)
    return apiClient.post('/files/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },

  uploadBatch(files) {
    const formData = new FormData()
    files.forEach(file => formData.append('files', file))
    return apiClient.post('/files/upload/batch', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },

  getFiles() {
    return apiClient.get('/files')
  },

  getFilePreview(fileId, limit = 10) {
    return apiClient.get(`/files/${fileId}/preview`, { params: { limit } })
  },

  deleteFile(fileId) {
    return apiClient.delete(`/files/${fileId}`)
  },

  mergeFiles(fileIds, outputFilename) {
    return apiClient.post('/files/merge', {
      file_ids: fileIds,
      output_filename: outputFilename
    })
  }
}
