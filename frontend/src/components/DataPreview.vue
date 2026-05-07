<template>
  <div class="data-preview">
    <el-dialog
      v-model="visible"
      :title="`数据预览 - ${filename}`"
      width="90%"
      top="5vh"
    >
      <div class="preview-info">
        <el-descriptions :column="3" border>
          <el-descriptions-item label="总记录数">{{ totalRecords }}</el-descriptions-item>
          <el-descriptions-item label="列数">{{ columns.length }}</el-descriptions-item>
          <el-descriptions-item label="显示条数">{{ sampleData.length }}</el-descriptions-item>
        </el-descriptions>
      </div>

      <el-table
        :data="sampleData"
        height="60vh"
        style="width: 100%"
        v-loading="loading"
      >
        <el-table-column
          v-for="col in displayColumns"
          :key="col"
          :prop="col"
          :label="col"
          min-width="150"
          show-overflow-tooltip
        />
      </el-table>

      <div class="preview-columns" v-if="hiddenColumns.length > 0">
        <span class="label">其他列:</span>
        <el-tag v-for="col in hiddenColumns" :key="col" size="small" class="column-tag">
          {{ col }}
        </el-tag>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'

const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  filename: {
    type: String,
    default: ''
  },
  data: {
    type: Object,
    default: null
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue'])

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

const totalRecords = computed(() => props.data?.total_records || 0)
const columns = computed(() => props.data?.columns || [])
const sampleData = computed(() => props.data?.sample_data || [])

const displayColumns = computed(() => columns.value.slice(0, 10))
const hiddenColumns = computed(() => columns.value.slice(10))
</script>

<style scoped>
.preview-info {
  margin-bottom: 20px;
}

.preview-columns {
  margin-top: 15px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.preview-columns .label {
  font-weight: 500;
}

.column-tag {
  margin: 0;
}
</style>
