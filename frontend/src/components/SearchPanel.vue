<template>
  <div class="search-panel">
    <el-card>
      <template #header>
        <span>数据搜索</span>
      </template>
      <el-form>
        <el-form-item label="关键词搜索">
          <el-input
            v-model="searchQuery"
            placeholder="输入搜索关键词"
            clearable
          />
        </el-form-item>

        <el-form-item label="筛选条件">
          <div class="filters">
            <div
              v-for="(filter, index) in filters"
              :key="index"
              class="filter-item"
            >
              <el-select v-model="filter.field" placeholder="字段" style="width: 120px">
                <el-option
                  v-for="field in availableFields"
                  :key="field.name"
                  :label="field.label"
                  :value="field.name"
                />
              </el-select>
              <el-select v-model="filter.operator" placeholder="操作符" style="width: 100px">
                <el-option label="等于" value="eq" />
                <el-option label="包含" value="contains" />
                <el-option label="大于" value="gt" />
                <el-option label="小于" value="lt" />
              </el-select>
              <el-input v-model="filter.value" placeholder="值" style="width: 120px" />
              <el-button type="danger" link @click="removeFilter(index)">删除</el-button>
            </div>
            <el-button type="primary" link @click="addFilter">+ 添加条件</el-button>
          </div>
        </el-form-item>

        <el-form-item>
          <el-button type="primary" @click="handleSearch" :loading="loading">
            搜索
          </el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useSearchStore } from '../stores/searchStore'
import { useFileStore } from '../stores/fileStore'

const searchStore = useSearchStore()
const fileStore = useFileStore()

const searchQuery = ref('')
const filters = ref([])
const availableFields = ref([])
const loading = ref(false)

const emit = defineEmits(['search'])

onMounted(async () => {
  if (fileStore.files.length > 0) {
    const fileIds = fileStore.files.map(f => f.id)
    await searchStore.getAvailableFilters(fileIds)
    availableFields.value = searchStore.availableFilters.fields || []
  }
})

const addFilter = () => {
  filters.value.push({ field: '', operator: 'eq', value: '' })
}

const removeFilter = (index) => {
  filters.value.splice(index, 1)
}

const handleSearch = async () => {
  loading.value = true
  try {
    searchStore.setQuery(searchQuery.value)
    searchStore.clearFilters()
    for (const f of filters.value) {
      if (f.field) {
        searchStore.addFilter(f)
      }
    }
    const fileIds = fileStore.files.map(f => f.id)
    await searchStore.search(fileIds)
    emit('search', searchStore.results)
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchQuery.value = ''
  filters.value = []
  searchStore.setQuery('')
  searchStore.clearFilters()
}
</script>

<style scoped>
.filters {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.filter-item {
  display: flex;
  gap: 10px;
  align-items: center;
}
</style>
