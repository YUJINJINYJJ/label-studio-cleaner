import apiClient from './index'

export const qualityApi = {
  getReport(fileIds) {
    return apiClient.get('/quality/report', {
      params: { file_ids: fileIds }
    })
  },

  getOverview(fileIds) {
    return apiClient.get('/quality/overview', {
      params: { file_ids: fileIds }
    })
  },

  getStats(fileIds) {
    return apiClient.get('/quality/stats', {
      params: { file_ids: fileIds }
    })
  }
}
