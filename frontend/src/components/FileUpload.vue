<template>
  <div class="file-upload">
    <el-upload
      ref="uploadRef"
      class="upload-area"
      drag
      :auto-upload="false"
      :multiple="true"
      :limit="10"
      accept=".csv,.json"
      :on-change="handleFileChange"
      :on-remove="handleFileRemove"
    >
      <el-icon class="el-icon--upload"><upload-filled /></el-icon>
      <div class="el-upload__text">
        拖拽文件到此处或 <em>点击上传</em>
      </div>
      <template #tip>
        <div class="el-upload__tip">支持 CSV 和 JSON 格式，单个文件不超过 100MB</div>
      </template>
    </el-upload>
    <div class="upload-actions">
      <el-button type="primary" :loading="uploading" @click="handleUpload">
        上传文件
      </el-button>
      <el-button @click="handleClear">清空</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { UploadFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useFileStore } from '../stores/fileStore'

const fileStore = useFileStore()
const uploadRef = ref(null)
const uploading = ref(false)
const fileList = ref([])

const handleFileChange = (file, files) => {
  fileList.value = files
}

const handleFileRemove = (file, files) => {
  fileList.value = files
}

const handleUpload = async () => {
  if (fileList.value.length === 0) {
    ElMessage.warning('请先选择文件')
    return
  }

  uploading.value = true
  try {
    const files = fileList.value.map(f => f.raw)
    await fileStore.uploadBatch(files)
    ElMessage.success(`成功上传 ${files.length} 个文件`)
    fileList.value = []
    uploadRef.value?.clearFiles()
  } catch (error) {
    ElMessage.error('上传失败')
  } finally {
    uploading.value = false
  }
}

const handleClear = () => {
  fileList.value = []
  uploadRef.value?.clearFiles()
}
</script>

<style scoped>
.file-upload {
  padding: 20px;
}

.upload-area {
  margin-bottom: 20px;
}

.upload-actions {
  display: flex;
  gap: 10px;
}
</style>
