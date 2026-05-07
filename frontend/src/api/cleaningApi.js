import apiClient from './index'

export const cleaningApi = {
  applyCleaning(fileIds, operations) {
    return apiClient.post('/cleaning/apply', {
      file_ids: fileIds,
      operations: operations.map(op => ({
        type: op.type,
        config: op.config || {}
      }))
    })
  },

  getPreview(fileId) {
    return apiClient.get(`/cleaning/preview/${fileId}`)
  },

  detectDuplicates(fileIds) {
    return apiClient.post('/cleaning/duplicates', fileIds)
  },

  handleMissing(fileIds, strategy = 'delete') {
    return apiClient.post('/cleaning/missing', fileIds, {
      params: { strategy }
    })
  },

  convertCoordinates(fileId, sourceFormat, targetFormat, imageWidth, imageHeight) {
    return apiClient.post('/cleaning/coordinates', {
      file_id: fileId,
      source_format: sourceFormat,
      target_format: targetFormat,
      image_width: imageWidth,
      image_height: imageHeight
    })
  },

  normalizeLabels(fileId, mapping) {
    return apiClient.post('/cleaning/labels', {
      file_id: fileId,
      mapping: mapping
    })
  }
}
