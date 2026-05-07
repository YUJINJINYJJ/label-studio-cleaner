<template>
  <div class="quality-chart">
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>数据概览</span>
          </template>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="总任务数">
              {{ overview.total_tasks }}
            </el-descriptions-item>
            <el-descriptions-item label="总标注数">
              {{ overview.total_annotations }}
            </el-descriptions-item>
            <el-descriptions-item label="总预测数">
              {{ overview.total_predictions }}
            </el-descriptions-item>
            <el-descriptions-item label="标注者数量">
              {{ overview.annotator_count }}
            </el-descriptions-item>
            <el-descriptions-item label="标签数量">
              {{ overview.label_count }}
            </el-descriptions-item>
            <el-descriptions-item label="文件数量">
              {{ overview.file_count }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <span>质量统计</span>
          </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="缺失值比例">
              {{ (stats.missing_value_ratio * 100).toFixed(2) }}%
            </el-descriptions-item>
            <el-descriptions-item label="重复数据比例">
              {{ (stats.duplicate_ratio * 100).toFixed(2) }}%
            </el-descriptions-item>
            <el-descriptions-item label="无效标注比例">
              {{ (stats.invalid_annotation_ratio * 100).toFixed(2) }}%
            </el-descriptions-item>
            <el-descriptions-item label="平均质量分数">
              {{ stats.average_quality_score.toFixed(2) }}
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>标签分布</span>
          </template>
          <div class="label-distribution">
            <div
              v-for="item in labelDistribution"
              :key="item.label"
              class="label-item"
            >
              <span class="label-name">{{ item.label }}</span>
              <el-progress
                :percentage="item.percentage"
                :stroke-width="12"
              />
              <span class="label-count">{{ item.count }}</span>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card>
          <template #header>
            <span>标注者统计</span>
          </template>
          <el-table :data="annotatorStats" style="width: 100%">
            <el-table-column prop="annotator_id" label="标注者ID" />
            <el-table-column prop="annotation_count" label="标注数量" />
            <el-table-column prop="quality_score" label="质量分数" />
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <el-card style="margin-top: 20px" v-if="issues.length > 0">
      <template #header>
        <span>数据问题 ({{ issues.length }})</span>
      </template>
      <el-table :data="issues" style="width: 100%">
        <el-table-column prop="issue_type" label="问题类型" width="150" />
        <el-table-column prop="task_id" label="任务ID" width="100" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="severity" label="严重程度" width="100">
          <template #default="{ row }">
            <el-tag :type="getSeverityType(row.severity)">
              {{ row.severity }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
defineProps({
  overview: {
    type: Object,
    default: () => ({
      total_tasks: 0,
      total_annotations: 0,
      total_predictions: 0,
      annotator_count: 0,
      label_count: 0,
      file_count: 0
    })
  },
  stats: {
    type: Object,
    default: () => ({
      missing_value_ratio: 0,
      duplicate_ratio: 0,
      invalid_annotation_ratio: 0,
      average_quality_score: 100
    })
  },
  labelDistribution: {
    type: Array,
    default: () => []
  },
  annotatorStats: {
    type: Array,
    default: () => []
  },
  issues: {
    type: Array,
    default: () => []
  }
})

const getSeverityType = (severity) => {
  const types = { low: 'info', medium: 'warning', high: 'danger' }
  return types[severity] || 'info'
}
</script>

<style scoped>
.label-distribution {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.label-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.label-name {
  width: 100px;
  font-size: 14px;
}

.label-count {
  width: 60px;
  text-align: right;
  color: #666;
}
</style>
