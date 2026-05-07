<template>
  <div class="file-manager">
    <el-card class="upload-card">
      <template #header>
        <div class="card-header">
          <span>文件上传</span>
        </div>
      </template>
      <FileUpload @uploaded="handleUploaded" />
    </el-card>

    <el-card class="list-card">
      <template #header>
        <div class="card-header">
          <span>文件列表</span>
          <el-button text type="primary" @click="fetchFiles">刷新</el-button>
        </div>
      </template>
      <FileList @preview="handlePreview" />
    </el-card>

    <DataPreview
      v-model="previewVisible"
      :filename="previewFilename"
      :data="previewData"
      :loading="previewLoading"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import FileUpload from '../components/FileUpload.vue'
import FileList from '../components/FileList.vue'
import DataPreview from '../components/DataPreview.vue'
import { useFileStore } from '../stores/fileStore'
import { ElMessage } from 'element-plus'

const fileStore = useFileStore()

const previewVisible = ref(false)
const previewFilename = ref('')
const previewData = ref(null)
const previewLoading = ref(false)

onMounted(() => {
  fetchFiles()
})

const fetchFiles = () => {
  fileStore.fetchFiles()
}

const handleUploaded = () => {
  ElMessage.success('文件上传成功')
}

const handlePreview = async (file) => {
  previewFilename.value = file.filename
  previewVisible.value = true
  previewLoading.value = true

  try {
    previewData.value = await fileStore.getPreview(file.id)
  } catch (error) {
    ElMessage.error('获取预览失败')
  } finally {
    previewLoading.value = false
  }
}
</script>

<style scoped>
.file-manager {
  max-width: 1200px;
  margin: 0 auto;
}

.upload-card {
  margin-bottom: 20px;
}

.list-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
