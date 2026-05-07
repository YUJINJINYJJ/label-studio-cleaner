<template>
  <div class="coordinate-converter">
    <el-card>
      <template #header>
        <span>坐标格式转换</span>
      </template>
      <el-form>
        <el-form-item label="源格式">
          <el-select v-model="sourceFormat" placeholder="选择源格式">
            <el-option label="YOLO" value="yolo" />
            <el-option label="COCO" value="coco" />
            <el-option label="VOC" value="voc" />
            <el-option label="Normalized" value="normalized" />
          </el-select>
        </el-form-item>

        <el-form-item label="目标格式">
          <el-select v-model="targetFormat" placeholder="选择目标格式">
            <el-option label="YOLO" value="yolo" />
            <el-option label="COCO" value="coco" />
            <el-option label="VOC" value="voc" />
            <el-option label="Normalized" value="normalized" />
          </el-select>
        </el-form-item>

        <el-form-item label="图像宽度">
          <el-input-number v-model="imageWidth" :min="1" />
        </el-form-item>

        <el-form-item label="图像高度">
          <el-input-number v-model="imageHeight" :min="1" />
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const sourceFormat = ref('yolo')
const targetFormat = ref('coco')
const imageWidth = ref(800)
const imageHeight = ref(600)

defineExpose({ sourceFormat, targetFormat, imageWidth, imageHeight })
</script>
