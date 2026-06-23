<template>
  <div class="dashboard-page p-6">
    <h2 class="text-xl font-bold mb-6">仪表盘</h2>

    <!-- 统计卡片 -->
    <el-row :gutter="20" class="mb-6">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="flex-between">
            <div>
              <div class="text-gray-500 text-sm">文档总数</div>
              <div class="text-2xl font-bold mt-2">{{ stats.docCount }}</div>
            </div>
            <el-icon :size="40" color="#409eff"><Document /></el-icon>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="flex-between">
            <div>
              <div class="text-gray-500 text-sm">知识片段</div>
              <div class="text-2xl font-bold mt-2">{{ stats.chunkCount }}</div>
            </div>
            <el-icon :size="40" color="#67c23a"><Grid /></el-icon>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="flex-between">
            <div>
              <div class="text-gray-500 text-sm">今日问答</div>
              <div class="text-2xl font-bold mt-2">{{ stats.todayQueries }}</div>
            </div>
            <el-icon :size="40" color="#e6a23c"><ChatDotRound /></el-icon>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="flex-between">
            <div>
              <div class="text-gray-500 text-sm">活跃用户</div>
              <div class="text-2xl font-bold mt-2">{{ stats.activeUsers }}</div>
            </div>
            <el-icon :size="40" color="#f56c6c"><User /></el-icon>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20">
      <el-col :span="12">
        <el-card>
          <template #header>问答趋势 (近7天)</template>
          <div ref="chartRef" class="h-300px"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>文档分布</template>
          <div ref="pieChartRef" class="h-300px"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

const stats = ref({ docCount: 0, chunkCount: 0, todayQueries: 0, activeUsers: 0 })
const chartRef = ref<HTMLElement>()
const pieChartRef = ref<HTMLElement>()

onMounted(() => {
  // TODO: 初始化 ECharts
})
</script>
