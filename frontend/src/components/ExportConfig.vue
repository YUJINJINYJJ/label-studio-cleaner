<template>
  <div class="export-config">
    <el-card>
      <template #header>
        <span>导出配置</span>
      </template>
      <el-form>
        <el-form-item label="导出格式">
          <el-select v-model="format" style="width: 100%">
            <el-option
              v-for="f in formats"
              :key="f.format"
              :label="f.label"
              :value="f.format"
            >
              <span>{{ f.label }}</span>
              <span class="format-desc"> - {{ f.description }}</span>
            </el-option>
          </el-select>
        </el-form-item>

        <el-form-item label="选项">
          <el-checkbox v-model="options.includePredictions">包含预测结果</el-checkbox>
          <el-checkbox v-model="options.includeMetadata">包含元数据</el-checkbox>
          <el-checkbox v-model="options.flattenAnnotations">展开标注</el-checkbox>
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            @click="handleExport"
            :loading="loading"
            :disabled="!hasFiles"
          >
            导出
          </el-button>
        </el-form-item>
      </el-form>

      <el-dialog v-model="showResult" title="导出完成" width="400px">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="文件名">
            {{ exportResult.filename }}
          </el-descriptions-item>
          <el-descriptions-item label="格式">
            {{ exportResult.format }}
          </el-descriptions-item>
          <el-descriptions-item label="记录数">
            {{ exportResult.record_count }}
          </el-descriptions-item>
          <el-descriptions-item label="文件大小">
            {{ formatSize(exportResult.size) }}
          </el-descriptions-item>
        </el-descriptions>
        <template #footer>
          <el-button @click="showResult = false">关闭</el-button>
          <el-button type="primary" @click="downloadFile">下载</el-button>
        </template>
      </el-dialog>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useExportStore } from '../stores/exportStore'
import { useFileStore } from '../stores/fileStore'

const exportStore = useExportStore()
const fileStore = useFileStore()

const format = ref('labelstudio_json')
const options = ref({
  includePredictions: true,
  includeMetadata: true,
  flattenAnnotations: false
})
const formats = ref([])
const loading = ref(false)
const showResult = ref(false)
const exportResult = ref(null)

const hasFiles = ref(false)

onMounted(async () => {
  await exportStore.fetchFormats()
  formats.value = exportStore.formats
  hasFiles.value = fileStore.files.length > 0
})

const handleExport = async () => {
  if (fileStore.files.length === 0) return

  loading.value = true
  try {
    exportStore.setFormat(format.value)
    exportStore.setOptions(options.value)
    const fileIds = fileStore.files.map(f => f.id)
    exportResult.value = await exportStore.exportData(fileIds)
    showResult.value = true
  } finally {
    loading.value = false
  }
}

const downloadFile = () => {
  ElMessage.info('下载功能需要实现文件下载逻辑')
}

const formatSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
}
</script>

<style scoped>
.format-desc {
  color: #999;
  font-size: 12px;
}
</style>
