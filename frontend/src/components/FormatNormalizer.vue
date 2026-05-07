<template>
  <div class="format-normalizer">
    <el-card>
      <template #header>
        <span>格式标准化</span>
      </template>
      <el-form>
        <el-form-item label="标准化类型">
          <el-select v-model="normalizeType" placeholder="选择类型">
            <el-option label="日期格式" value="date" />
            <el-option label="标签名称" value="label" />
          </el-option>
        </el-form-item>

        <el-form-item v-if="normalizeType === 'date'" label="目标格式">
          <el-input v-model="dateFormat" placeholder="%Y-%m-%dT%H:%M:%SZ" />
        </el-form-item>

        <el-form-item v-if="normalizeType === 'label'" label="标签映射">
          <el-input
            type="textarea"
            v-model="labelMappingText"
            placeholder="格式: 原标签->新标签, 每行一个"
            :rows="4"
          />
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const normalizeType = ref('date')
const dateFormat = ref('%Y-%m-%dT%H:%M:%SZ')
const labelMappingText = ref('')

const getMapping = () => {
  const mapping = {}
  const lines = labelMappingText.value.split('\n')
  for (const line of lines) {
    const parts = line.split('->')
    if (parts.length === 2) {
      mapping[parts[0].trim()] = parts[1].trim()
    }
  }
  return mapping
}

defineExpose({ normalizeType, dateFormat, getMapping })
</script>
