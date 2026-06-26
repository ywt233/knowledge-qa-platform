<template>
  <div class="p-6">
    <h2 class="text-xl font-bold mb-6">审计日志</h2>
    <el-card class="mb-4">
      <el-form :inline="true" :model="filter">
        <el-form-item label="操作类型"><el-select v-model="filter.action" placeholder="全部" clearable><el-option label="登录" value="login" /><el-option label="上传" value="upload" /><el-option label="删除" value="delete" /><el-option label="查询" value="query" /></el-select></el-form-item>
        <el-form-item label="日期范围"><el-date-picker v-model="dateRange" type="daterange" range-separator="至" start-placeholder="开始" end-placeholder="结束" value-format="YYYY-MM-DD" @change="onDateChange" /></el-form-item>
        <el-form-item><el-button type="primary" @click="search">查询</el-button><el-button @click="reset">重置</el-button></el-form-item>
      </el-form>
    </el-card>
    <el-card>
      <el-table :data="items" stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户" width="120" />
        <el-table-column label="操作" width="100"><template #default="{row}"><el-tag size="small">{{ actionLabel(row.action) }}</el-tag></template></el-table-column>
        <el-table-column prop="resource" label="资源" width="150" />
        <el-table-column prop="ip_address" label="IP" width="140" />
        <el-table-column prop="created_at" label="时间" width="180" />
      </el-table>
      <el-pagination class="mt-4 flex justify-end" v-model:current-page="page" v-model:page-size="pageSize" :total="total" layout="total, prev, pager, next" @current-change="load" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { api } from '@/api'

const items = ref<any[]>([]); const loading = ref(false)
const page = ref(1); const pageSize = ref(50); const total = ref(0)
const filter = ref({ action: '' }); const dateRange = ref<any>(null)

onMounted(() => load())

async function load() {
  loading.value = true
  try {
    const params: any = { page: page.value, page_size: pageSize.value }
    if (filter.value.action) params.action = filter.value.action
    if (dateRange.value) { params.date_from = dateRange.value[0]; params.date_to = dateRange.value[1] }
    const r = await api.get('/system/audit-logs', { params })
    items.value = r.data.data.items; total.value = r.data.data.total
  } catch {} finally { loading.value = false }
}

function search() { page.value = 1; load() }
function reset() { filter.value.action = ''; dateRange.value = null; page.value = 1; load() }
function onDateChange() { search() }
function actionLabel(a: string) { const m: any = { login: '登录', upload: '上传', delete: '删除', query: '查询', create_kb: '创建知识库', delete_kb: '删除知识库' }; return m[a] || a }
</script>
