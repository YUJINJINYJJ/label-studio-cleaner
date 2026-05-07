import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { searchApi } from '../api/searchApi'

export const useSearchStore = defineStore('search', () => {
  const query = ref('')
  const filters = ref([])
  const results = ref([])
  const total = ref(0)
  const page = ref(1)
  const pageSize = ref(50)
  const totalPages = computed(() => Math.ceil(total.value / pageSize.value))
  const loading = ref(false)
  const availableFilters = ref({ fields: [], labels: [], annotators: [] })

  const setQuery = (q) => {
    query.value = q
  }

  const addFilter = (filter) => {
    filters.value.push(filter)
  }

  const removeFilter = (index) => {
    filters.value.splice(index, 1)
  }

  const clearFilters = () => {
    filters.value = []
  }

  const search = async (fileIds) => {
    loading.value = true
    try {
      const response = await searchApi.search(
        fileIds,
        query.value,
        filters.value,
        page.value,
        pageSize.value
      )
      results.value = response.data.records
      total.value = response.data.total
      page.value = response.data.page
      return response.data
    } finally {
      loading.value = false
    }
  }

  const getAvailableFilters = async (fileIds) => {
    try {
      const response = await searchApi.getAvailableFilters(fileIds)
      availableFilters.value = response.data
    } catch (error) {
      console.error('Failed to get filters:', error)
    }
  }

  const setPage = (p) => {
    page.value = p
  }

  return {
    query,
    filters,
    results,
    total,
    page,
    pageSize,
    totalPages,
    loading,
    availableFilters,
    setQuery,
    addFilter,
    removeFilter,
    clearFilters,
    search,
    getAvailableFilters,
    setPage
  }
})
