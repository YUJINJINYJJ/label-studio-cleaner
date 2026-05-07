<template>
  <div id="app">
    <el-container>
      <el-header>
        <div class="header-content">
          <h1>Label Studio 数据处理工具</h1>
          <el-menu
            mode="horizontal"
            :default-active="activeMenu"
            background-color="transparent"
            text-color="white"
            active-text-color="white"
            router
          >
            <el-menu-item index="/">首页</el-menu-item>
            <el-menu-item index="/files">文件管理</el-menu-item>
            <el-menu-item index="/cleaning">数据清洗</el-menu-item>
            <el-menu-item index="/search">查找筛选</el-menu-item>
            <el-menu-item index="/export">数据导出</el-menu-item>
            <el-menu-item index="/quality">质量报告</el-menu-item>
          </el-menu>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const activeMenu = computed(() => route.path)
</script>

<style>
#app {
  height: 100vh;
}

.el-header {
  background-color: #409eff;
  color: white;
  padding: 0 20px;
}

.header-content {
  display: flex;
  align-items: center;
  height: 100%;
  gap: 40px;
}

.header-content h1 {
  margin: 0;
  font-size: 20px;
}

.el-menu {
  border: none;
}

.el-main {
  padding: 20px;
  background-color: #f5f7fa;
}
</style>
