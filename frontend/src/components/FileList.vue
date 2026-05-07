<template>
  <div class="file-list">
    <div class="file-actions" v-if="selectedFiles.length > 0">
      <el-button type="primary" @click="handleMerge" :disabled="selectedFiles.length < 2">
        合并选中 ({{ selectedFiles.length }})
      </el-button>
      <el-button type="danger" @click="handleDeleteSelected">
        删除选中
      </el-button>
    </div>

    <el-table
      :data="files"
      v-loading="loading"
      @selection-change="handleSelectionChange"
      style="width: 100%"
    >
      <el-table-column type="selection" width="55" />
      <el-table-column prop="filename" label="文件名" min-width="200" />
      <el-table-column prop="size" label="大小" width="120" formatter="formatSize" />
      <el-table-column prop="format" label="格式" width="100" />
      <el-table-column prop="uploaded_at" label="上传时间" width="180" formatter="formatDate" />
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button link type="primary" @click="handlePreview(row)">预览</el-button>
          <el-button link type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="mergeDialogVisible" title="合并文件" width="400px">
      <el-form @submit.prevent="confirmMerge">
        <el-form-item label="输出文件名">
          <el-input v-model="mergeOutputFilename" placeholder="请输入合并后的文件名" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="mergeDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmMerge">确认合并</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useFileStore } from '../stores/fileStore'

const fileStore = useFileStore()
const mergeDialogVisible = ref(false)
const mergeOutputFilename = ref('')

const files = computed(() => fileStore.files)
const loading = computed(() => fileStore.loading)
const selectedFiles = computed(() => fileStore.selectedFiles)

const emit = defineEmits(['preview'])

const handleSelectionChange = (selection) => {
  fileStore.selectedFiles = selection.map(f => f.id)
}

const handlePreview = (file) => {
  emit('preview', file)
}

const handleDelete = async (file) => {
  try {
    await ElMessageBox.confirm(`确定要删除文件 "${file.filename}" 吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await fileStore.deleteFile(file.id)
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const handleMerge = () => {
  mergeOutputFilename.value = 'merged_data'
  mergeDialogVisible.value = true
}

const confirmMerge = async () => {
  if (!mergeOutputFilename.value.trim()) {
    ElMessage.warning('请输入文件名')
    return
  }
  try {
    await fileStore.mergeFiles(selectedFiles.value, mergeOutputFilename.value)
    ElMessage.success('合并成功')
    mergeDialogVisible.value = false
  } catch (error) {
    ElMessage.error('合并失败')
  }
}

const handleDeleteSelected = async () => {
  try {
    await ElMessageBox.confirm(`确定要删除选中的 ${selectedFiles.value.length} 个文件吗？`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    for (const fileId of selectedFiles.value) {
      await fileStore.deleteFile(fileId)
    }
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const formatSize = (row) => {
  const size = row.size
  if (size < 1024) return size + ' B'
  if (size < 1024 * 1024) return (size / 1024).toFixed(2) + ' KB'
  return (size / (1024 * 1024)).toFixed(2) + ' MB'
}

const formatDate = (row) => {
  if (!row.uploaded_at) return '-'
  return new Date(row.uploaded_at).toLocaleString('zh-CN')
}
</script>

<style scoped>
.file-list {
  padding: 20px;
}

.file-actions {
  margin-bottom: 20px;
  display: flex;
  gap: 10px;
}
</style>
