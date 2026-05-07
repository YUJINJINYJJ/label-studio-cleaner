<template>
  <div class="cleaning-view">
    <el-card class="operations-card">
      <template #header>
        <div class="card-header">
          <span>清洗操作</span>
          <el-button type="primary" @click="showAddDialog = true">+ 添加操作</el-button>
        </div>
      </template>

      <el-table :data="cleaningStore.operations" style="width: 100%">
        <el-table-column prop="type" label="操作类型" />
        <el-table-column prop="config" label="配置">
          <template #default="{ row }">
            {{ JSON.stringify(row.config) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ $index }">
            <el-button type="danger" link @click="removeOperation($index)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="actions" v-if="cleaningStore.operations.length > 0">
        <el-button
          type="primary"
          @click="applyCleaning"
          :loading="cleaningStore.loading"
          :disabled="!hasSelectedFiles"
        >
          应用清洗
        </el-button>
        <el-button @click="clearOperations">清空</el-button>
      </div>

      <el-result
        v-if="cleaningStore.cleaningResult"
        icon="success"
        title="清洗完成"
        class="result-card"
      >
        <template #sub-title>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="原始记录数">
              {{ cleaningStore.cleaningResult.original_count }}
            </el-descriptions-item>
            <el-descriptions-item label="清洗后记录数">
              {{ cleaningStore.cleaningResult.cleaned_count }}
            </el-descriptions-item>
            <el-descriptions-item label="删除重复">
              {{ cleaningStore.cleaningResult.removed_duplicates }}
            </el-descriptions-item>
            <el-descriptions-item label="处理缺失值">
              {{ cleaningStore.cleaningResult.filled_missing }}
            </el-descriptions-item>
          </el-descriptions>
        </template>
      </el-result>
    </el-card>

    <el-dialog v-model="showAddDialog" title="添加清洗操作" width="500px">
      <el-form>
        <el-form-item label="操作类型">
          <el-select v-model="newOperation.type" style="width: 100%">
            <el-option label="删除重复" value="duplicate_remove" />
            <el-option label="处理缺失值" value="missing_fill" />
            <el-option label="删除无效记录" value="invalid_filter" />
            <el-option label="日期标准化" value="date_normalize" />
            <el-option label="标签标准化" value="label_normalize" />
            <el-option label="坐标转换" value="coordinate_convert" />
            <el-option label="质量评分" value="quality_score" />
            <el-option label="批量更新" value="batch_update" />
          </el-select>
        </el-form-item>

        <el-form-item label="配置">
          <el-input
            type="textarea"
            v-model="configText"
            placeholder="JSON 格式配置"
            :rows="4"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="addOperation">添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { useCleaningStore } from '../stores/cleaningStore'
import { useFileStore } from '../stores/fileStore'

const cleaningStore = useCleaningStore()
const fileStore = useFileStore()

const showAddDialog = ref(false)
const newOperation = ref({ type: 'duplicate_remove', config: {} })
const configText = ref('{}')

const hasSelectedFiles = computed(() => fileStore.files.length > 0)

const addOperation = () => {
  try {
    const config = JSON.parse(configText.value)
    cleaningStore.addOperation({
      type: newOperation.value.type,
      config: config
    })
    showAddDialog.value = false
    configText.value = '{}'
    ElMessage.success('操作已添加')
  } catch (e) {
    ElMessage.error('配置格式错误，请输入有效 JSON')
  }
}

const removeOperation = (index) => {
  cleaningStore.removeOperation(index)
}

const clearOperations = () => {
  cleaningStore.clearOperations()
}

const applyCleaning = async () => {
  try {
    const fileIds = fileStore.files.map(f => f.id)
    await cleaningStore.applyCleaning(fileIds)
    ElMessage.success('清洗完成')
  } catch (error) {
    ElMessage.error('清洗失败: ' + error.message)
  }
}
</script>

<style scoped>
.cleaning-view {
  max-width: 1000px;
  margin: 0 auto;
}

.operations-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.actions {
  margin-top: 20px;
  display: flex;
  gap: 10px;
}

.result-card {
  margin-top: 20px;
}
</style>
