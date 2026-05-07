<template>
  <div class="search-view">
    <el-row :gutter="20">
      <el-col :span="8">
        <SearchPanel @search="handleSearch" />
      </el-col>
      <el-col :span="16">
        <SearchResults
          :records="searchStore.results"
          :total="searchStore.total"
          :loading="searchStore.loading"
          :page="searchStore.page"
          :page-size="searchStore.pageSize"
          @page-change="handlePageChange"
        />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useSearchStore } from '../stores/searchStore'
import { useFileStore } from '../stores/fileStore'
import SearchPanel from '../components/SearchPanel.vue'
import SearchResults from '../components/SearchResults.vue'

const searchStore = useSearchStore()
const fileStore = useFileStore()

onMounted(async () => {
  if (fileStore.files.length > 0) {
    const fileIds = fileStore.files.map(f => f.id)
    await searchStore.getAvailableFilters(fileIds)
  }
})

const handleSearch = (results) => {
  console.log('Search results:', results)
}

const handlePageChange = async (page) => {
  searchStore.setPage(page)
  const fileIds = fileStore.files.map(f => f.id)
  await searchStore.search(fileIds)
}
</script>

<style scoped>
.search-view {
  padding: 0;
}
</style>
