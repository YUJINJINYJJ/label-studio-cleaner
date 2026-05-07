<template>
  <div class="home-view">
    <el-card class="welcome-card">
      <template #header>
        <h2>欢迎使用 Label Studio 数据处理工具</h2>
      </template>
      <el-space direction="vertical" :size="20" style="width: 100%">
        <el-alert
          title="功能模块"
          type="info"
          :closable="false"
          show-icon
        >
          <template #default>
            <ul style="margin: 10px 0; padding-left: 20px">
              <li><router-link to="/files">文件管理</router-link> - 批量上传和解析 CSV/JSON 文件</li>
              <li><router-link to="/cleaning">数据清洗</router-link> - 去重、缺失值处理、格式标准化</li>
              <li><router-link to="/search">查找筛选</router-link> - 多维度高级搜索</li>
              <li><router-link to="/export">数据导出</router-link> - 多种格式导出</li>
              <li><router-link to="/quality">质量报告</router-link> - 数据质量分析</li>
            </ul>
          </template>
        </el-alert>
        <el-button type="primary" size="large" @click="checkHealth">
          检查后端连接
        </el-button>
        <el-text v-if="healthStatus">{{ healthStatus }}</el-text>
      </el-space>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

const healthStatus = ref('')

const checkHealth = async () => {
  try {
    const response = await axios.get('/api/v1/health')
    healthStatus.value = `后端状态: ${response.data.status}`
  } catch (error) {
    healthStatus.value = `连接失败: ${error.message}`
  }
}
</script>

<style scoped>
.home-view {
  max-width: 800px;
  margin: 0 auto;
}

.welcome-card {
  margin-top: 20px;
}

ul li a {
  color: #409eff;
  text-decoration: none;
}

ul li a:hover {
  text-decoration: underline;
}
</style>
