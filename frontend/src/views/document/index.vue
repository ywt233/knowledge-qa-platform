<template>
  <div class="p-6">
    <div class="flex-between mb-6">
      <h2 class="text-xl font-bold">文档管理</h2>
      <el-upload multiple :before-upload="handleUpload" :show-file-list="false" :http-request="uploadFile">
        <el-button type="primary"><el-icon><Upload /></el-icon>上传文档</el-button>
      </el-upload>
    </div>
    <el-card class="mb-6">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="关键词"><el-input v-model="filterForm.keyword" placeholder="搜索文件名..." clearable /></el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filterForm.status" placeholder="全部" clearable>
            <el-option label="已上传" value="uploaded" /><el-option label="解析中" value="parsing" /><el-option label="已解析" value="parsed" /><el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        <el-form-item label="文件类型">
          <el-select v-model="filterForm.file_type" placeholder="全部" clearable>
            <el-option label="PDF" value=".pdf" /><el-option label="Word" value=".docx" /><el-option label="Excel" value=".xlsx" /><el-option label="Markdown" value=".md" />
          </el-select>
        </el-form-item>
        <el-form-item><el-button type="primary" @click="search">搜索</el-button><el-button @click="resetFilter">重置</el-button></el-form-item>
      </el-form>
    </el-card>
    <el-card>
      <el-table :data="documents" stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="original_name" label="文件名" min-width="200" />
        <el-table-column prop="file_type" label="类型" width="80" />
        <el-table-column label="大小" width="100"><template #default="{ row }">{{ formatFileSize(row.file_size) }}</template></el-table-column>
        <el-table-column label="状态" width="100"><template #default="{ row }"><el-tag :type="statusTag(row.status)">{{ statusLabel(row.status) }}</el-tag></template></el-table-column>
        <el-table-column prop="chunk_count" label="切片" width="70" />
        <el-table-column prop="created_at" label="上传时间" width="170" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row.id)">详情</el-button>
            <el-popconfirm title="确定删除？" @confirm="deleteDoc(row.id)"><template #reference><el-button size="small" type="danger">删除</el-button></template></el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination class="mt-4 flex justify-end" v-model:current-page="page" v-model:page-size="pageSize" :total="total" layout="total, sizes, prev, pager, next" @current-change="load" @size-change="load" />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { api } from '@/api'

const documents = ref<any[]>([]); const loading = ref(false)
const filterForm = ref<Record<string, string>>({ keyword: '', status: '', file_type: '' })
const page = ref(1); const pageSize = ref(20); const total = ref(0)

onMounted(() => load())

async function load() {
  loading.value = true
  try {
    const params: any = { page: page.value, page_size: pageSize.value }
    if (filterForm.value.keyword) params.keyword = filterForm.value.keyword
    if (filterForm.value.status) params.status = filterForm.value.status
    if (filterForm.value.file_type) params.file_type = filterForm.value.file_type
    const r = await api.get('/documents/', { params })
    documents.value = r.data.data.items; total.value = r.data.data.total
  } catch {} finally { loading.value = false }
}

async function uploadFile(options: any) {
  try {
    const fd = new FormData(); fd.append('file', options.file)
    await api.post('/documents/upload', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
    ElMessage.success('上传成功，后台解析中'); load()
  } catch (e: any) { ElMessage.error(e?.response?.data?.detail || '上传失败') }
}

function handleUpload(file: File) {
  const maxSize = 100 * 1024 * 1024
  if (file.size > maxSize) { ElMessage.error('文件不能超过100MB'); return false }
  return true
}

function search() { page.value = 1; load() }
function resetFilter() { filterForm.value = { keyword: '', status: '', file_type: '' }; page.value = 1; load() }
function viewDetail(id: number) { ElMessage.info(`文档ID: ${id}`) }

async function deleteDoc(id: number) {
  try { await api.delete(`/documents/${id}`); ElMessage.success('删除成功'); load() }
  catch (e: any) { ElMessage.error(e?.response?.data?.detail || '删除失败') }
}

function formatFileSize(bytes: number): string {
  if (!bytes) return '0 B'
  const i = Math.floor(Math.log(bytes) / Math.log(1024))
  return (bytes / Math.pow(1024, i)).toFixed(1) + ' ' + ['B', 'KB', 'MB', 'GB'][i]
}

function statusTag(s: string) { return { parsed: 'success', parsing: 'warning', failed: 'danger', uploaded: 'info' }[s] || 'info' }
function statusLabel(s: string) { return { uploaded: '已上传', parsing: '解析中', parsed: '已解析', failed: '失败' }[s] || s }
</script>
