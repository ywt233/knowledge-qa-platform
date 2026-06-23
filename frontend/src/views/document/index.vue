<template>
  <div class="document-page p-6">
    <div class="flex-between mb-6">
      <h2 class="text-xl font-bold">文档管理</h2>
      <el-upload
        multiple
        :before-upload="handleUpload"
        :show-file-list="false"
      >
        <el-button type="primary">
          <el-icon><Upload /></el-icon>
          上传文档
        </el-button>
      </el-upload>
    </div>

    <!-- 搜索筛选 -->
    <el-card class="mb-6">
      <el-form :inline="true" :model="filterForm">
        <el-form-item label="关键词">
          <el-input v-model="filterForm.keyword" placeholder="搜索文件名..." clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filterForm.status" placeholder="全部" clearable>
            <el-option label="已上传" value="uploaded" />
            <el-option label="解析中" value="parsing" />
            <el-option label="已解析" value="parsed" />
            <el-option label="失败" value="failed" />
          </el-select>
        </el-form-item>
        <el-form-item label="文件类型">
          <el-select v-model="filterForm.fileType" placeholder="全部" clearable>
            <el-option label="PDF" value=".pdf" />
            <el-option label="Word" value=".docx" />
            <el-option label="Excel" value=".xlsx" />
            <el-option label="Markdown" value=".md" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">搜索</el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 文档表格 -->
    <el-card>
      <el-table :data="documents" stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="originalName" label="文件名" min-width="200" />
        <el-table-column prop="fileType" label="类型" width="80" />
        <el-table-column label="大小" width="100">
          <template #default="{ row }">
            {{ formatFileSize(row.fileSize) }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)">
              {{ statusLabel(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="chunkCount" label="切片数" width="80" />
        <el-table-column prop="createdAt" label="上传时间" width="160" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row.id)">详情</el-button>
            <el-button size="small" type="warning" @click="reparse(row.id)">重解析</el-button>
            <el-button size="small" type="danger" @click="deleteDoc(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        class="mt-4 flex justify-end"
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        layout="total, sizes, prev, pager, next"
      />
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const documents = ref<any[]>([])
const loading = ref(false)
const filterForm = ref({ keyword: '', status: '', fileType: '' })
const pagination = ref({ page: 1, pageSize: 20, total: 0 })

function handleUpload(file: File) { return false }
function search() {}
function resetFilter() {}
function viewDetail(id: number) {}
function reparse(id: number) {}
function deleteDoc(id: number) {}
function formatFileSize(bytes: number): string {
  if (!bytes) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(1024))
  return (bytes / Math.pow(1024, i)).toFixed(1) + ' ' + units[i]
}
function statusTagType(status: string) {
  const map: Record<string, string> = { parsed: 'success', parsing: 'warning', failed: 'danger', uploaded: 'info' }
  return map[status] || 'info'
}
function statusLabel(status: string) {
  const map: Record<string, string> = { uploaded: '已上传', parsing: '解析中', parsed: '已解析', failed: '失败' }
  return map[status] || status
}
</script>
