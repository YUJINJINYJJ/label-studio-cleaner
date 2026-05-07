<template>
  <div class="duplicate-detector">
    <el-card>
      <template #header>
        <span>重复数据检测</span>
      </template>
      <el-button type="primary" @click="detect" :loading="loading">
        检测重复
      </el-button>
      <div v-if="result" class="result">
        <el-alert
          :title="`发现 ${result.duplicate_count} 条重复记录`"
          :type="result.duplicate_count > 0 ? 'warning' : 'success'"
          show-icon
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useCleaningStore } from '../stores/cleaningStore'

const cleaningStore = useCleaningStore()
const result = ref(null)
const loading = ref(false)

const detect = async () => {
  loading.value = true
  try {
    result.value = await cleaningStore.detectDuplicates(['current'])
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.result {
  margin-top: 20px;
}
</style>
