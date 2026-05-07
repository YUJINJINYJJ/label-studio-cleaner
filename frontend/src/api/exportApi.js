import apiClient from './index'

export const exportApi = {
  exportData(fileIds, format, options = {}) {
    return apiClient.post('/export', {
      file_ids: fileIds,
      format: format,
      options: {
        include_predictions: options.includePredictions ?? true,
        include_metadata: options.includeMetadata ?? true,
        flatten_annotations: options.flattenAnnotations ?? false,
        selected_fields: options.selectedFields ?? null
      },
      search_query: options.searchQuery ?? null,
      filters: options.filters ?? null
    })
  },

  getFormats() {
    return apiClient.get('/export/formats')
  }
}
