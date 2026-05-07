import apiClient from './index'

export const searchApi = {
  search(fileIds, query = '', filters = [], page = 1, pageSize = 50) {
    return apiClient.post('/search', {
      file_ids: fileIds,
      query: query,
      filters: filters,
      page: page,
      page_size: pageSize
    })
  },

  getAvailableFilters(fileIds) {
    return apiClient.get('/search/filters', {
      params: { file_ids: fileIds }
    })
  }
}
