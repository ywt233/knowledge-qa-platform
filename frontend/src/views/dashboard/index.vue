<template>
  <div class="p-6">
    <h2 class="text-xl font-bold mb-6">仪表盘</h2>
    <el-row :gutter="20" class="mb-6">
      <el-col :span="6"><el-card shadow="hover"><div class="flex-between"><div><div class="text-gray-400 text-sm">文档总数</div><div class="text-2xl font-bold mt-2">{{ stats.documents?.total || 0 }}</div></div><el-icon :size="36" color="#409eff"><Document /></el-icon></div></el-card></el-col>
      <el-col :span="6"><el-card shadow="hover"><div class="flex-between"><div><div class="text-gray-400 text-sm">已解析</div><div class="text-2xl font-bold mt-2">{{ stats.documents?.parsed || 0 }}</div></div><el-icon :size="36" color="#67c23a"><CircleCheck /></el-icon></div></el-card></el-col>
      <el-col :span="6"><el-card shadow="hover"><div class="flex-between"><div><div class="text-gray-400 text-sm">知识库数</div><div class="text-2xl font-bold mt-2">{{ stats.knowledge_bases?.total || 0 }}</div></div><el-icon :size="36" color="#e6a23c"><Collection /></el-icon></div></el-card></el-col>
      <el-col :span="6"><el-card shadow="hover"><div class="flex-between"><div><div class="text-gray-400 text-sm">用户数</div><div class="text-2xl font-bold mt-2">{{ stats.users?.total || 0 }}</div></div><el-icon :size="36" color="#f56c6c"><User /></el-icon></div></el-card></el-col>
    </el-row>
    <el-row :gutter="20">
      <el-col :span="12"><el-card><template #header>问答统计</template><div class="flex-around py-4"><div class="text-center"><div class="text-3xl font-bold text-blue-500">{{ stats.queries?.today || 0 }}</div><div class="text-sm text-gray-400 mt-1">今日问答</div></div><div class="text-center"><div class="text-3xl font-bold text-green-500">{{ stats.queries?.total || 0 }}</div><div class="text-sm text-gray-400 mt-1">累计问答</div></div><div class="text-center"><div class="text-3xl font-bold text-orange-500">{{ stats.users?.active_today || 0 }}</div><div class="text-sm text-gray-400 mt-1">今日活跃用户</div></div></div></el-card></el-col>
      <el-col :span="12"><el-card><template #header>系统信息</template><el-descriptions :column="1" border><el-descriptions-item label="后端框架">FastAPI + Python 3.11</el-descriptions-item><el-descriptions-item label="向量引擎">bge-m3 + ChromaDB</el-descriptions-item><el-descriptions-item label="LLM 模型">DeepSeek-V3</el-descriptions-item><el-descriptions-item label="数据库">MySQL 8.0</el-descriptions-item></el-descriptions></el-card></el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { api } from '@/api'

const stats = ref<any>({})

onMounted(async () => {
  try { const r = await api.get('/system/stats'); stats.value = r.data.data }
  catch { /* 非管理员无权限 */ }
})
</script>
