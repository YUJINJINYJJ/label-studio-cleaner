<template>
  <div class="export-view">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>数据导出</span>
          </template>
          <ExportConfig />
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <span>已上传文件</span>
          </template>
          <el-table :data="fileStore.files" style="width: 100%">
            <el-table-column prop="filename" label="文件名" />
            <el-table-column prop="size" label="大小" width="100">
              <template #default="{ row }">
                {{ formatSize(row.size) }}
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { useFileStore } from '../stores/fileStore'
import ExportConfig from '../components/ExportConfig.vue'

const fileStore = useFileStore()

const formatSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
}
</script>

<style scoped>
.export-view {
  max-width: 1200px;
  margin: 0 auto;
}
</style>
