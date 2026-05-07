<template>
  <div class="quality-report-view">
    <el-card class="header-card">
      <template #header>
        <div class="card-header">
          <span>数据质量报告</span>
          <el-button
            type="primary"
            @click="generateReport"
            :loading="qualityStore.loading"
            :disabled="!hasFiles"
          >
            生成报告
          </el-button>
        </div>
      </template>

      <el-empty v-if="!qualityStore.report" description="请先上传文件，然后点击生成报告" />
    </el-card>

    <div v-if="qualityStore.report">
      <QualityChart
        :overview="qualityStore.report.overview"
        :stats="qualityStore.report.quality_stats"
        :label-distribution="qualityStore.report.label_distribution"
        :annotator-stats="qualityStore.report.annotator_stats"
        :issues="qualityStore.report.issues"
      />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useQualityStore } from '../stores/qualityStore'
import { useFileStore } from '../stores/fileStore'
import QualityChart from '../components/QualityChart.vue'

const qualityStore = useQualityStore()
const fileStore = useFileStore()

const hasFiles = computed(() => fileStore.files.length > 0)

const generateReport = async () => {
  const fileIds = fileStore.files.map(f => f.id)
  await qualityStore.generateReport(fileIds)
}
</script>

<style scoped>
.quality-report-view {
  max-width: 1200px;
  margin: 0 auto;
}

.header-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
