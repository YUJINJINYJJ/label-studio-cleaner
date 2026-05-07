<template>
  <div class="search-results">
    <el-card>
      <template #header>
        <div class="header">
          <span>搜索结果 ({{ total }} 条)</span>
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pageSize"
            :total="total"
            layout="prev, pager, next"
            @current-change="handlePageChange"
          />
        </div>
      </template>

      <el-table :data="records" v-loading="loading" style="width: 100%">
        <el-table-column type="index" width="50" />
        <el-table-column
          v-for="col in displayColumns"
          :key="col"
          :prop="col"
          :label="col"
          min-width="120"
          show-overflow-tooltip
        />
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'

const props = defineProps({
  records: {
    type: Array,
    default: () => []
  },
  total: {
    type: Number,
    default: 0
  },
  loading: {
    type: Boolean,
    default: false
  },
  page: {
    type: Number,
    default: 1
  },
  pageSize: {
    type: Number,
    default: 50
  }
})

const emit = defineEmits(['page-change'])

const currentPage = computed({
  get: () => props.page,
  set: (val) => emit('page-change', val)
})

const displayColumns = computed(() => {
  if (props.records.length === 0) return []
  return Object.keys(props.records[0]).slice(0, 8)
})

const handlePageChange = (page) => {
  emit('page-change', page)
}
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
