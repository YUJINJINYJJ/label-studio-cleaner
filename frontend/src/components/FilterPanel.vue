<template>
  <div class="filter-panel">
    <el-card>
      <template #header>
        <span>快速筛选</span>
      </template>
      <el-form>
        <el-form-item label="标签筛选">
          <el-select
            v-model="selectedLabels"
            multiple
            placeholder="选择标签"
            style="width: 100%"
          >
            <el-option
              v-for="label in availableLabels"
              :key="label"
              :label="label"
              :value="label"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="标注者">
          <el-select
            v-model="selectedAnnotators"
            multiple
            placeholder="选择标注者"
            style="width: 100%"
          >
            <el-option
              v-for="annotator in availableAnnotators"
              :key="annotator"
              :label="`标注者 ${annotator}`"
              :value="annotator"
            />
          </el-select>
        </el-form-item>

        <el-form-item label="质量分数">
          <el-slider
            v-model="qualityRange"
            range
            :min="0"
            :max="100"
            :step="5"
          />
          <div class="quality-labels">
            <span>{{ qualityRange[0] }}</span>
            <span>{{ qualityRange[1] }}</span>
          </div>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useSearchStore } from '../stores/searchStore'
import { useFileStore } from '../stores/fileStore'

const searchStore = useSearchStore()
const fileStore = useFileStore()

const selectedLabels = ref([])
const selectedAnnotators = ref([])
const qualityRange = ref([0, 100])
const availableLabels = ref([])
const availableAnnotators = ref([])

onMounted(async () => {
  if (fileStore.files.length > 0) {
    const fileIds = fileStore.files.map(f => f.id)
    await searchStore.getAvailableFilters(fileIds)
    availableLabels.value = searchStore.availableFilters.labels || []
    availableAnnotators.value = searchStore.availableFilters.annotators || []
  }
})

defineExpose({ selectedLabels, selectedAnnotators, qualityRange })
</script>

<style scoped>
.quality-labels {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #666;
}
</style>
