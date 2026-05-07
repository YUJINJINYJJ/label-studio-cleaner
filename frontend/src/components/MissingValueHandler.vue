<template>
  <div class="missing-value-handler">
    <el-card>
      <template #header>
        <span>缺失值处理</span>
      </template>
      <el-form>
        <el-form-item label="处理策略">
          <el-select v-model="strategy" placeholder="选择处理策略">
            <el-option label="删除包含缺失值的记录" value="delete" />
            <el-option label="填充空字符串" value="fill_empty" />
            <el-option label="填充 null" value="fill_null" />
          </el-select>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const strategy = ref('delete')

defineExpose({ strategy })
</script>
