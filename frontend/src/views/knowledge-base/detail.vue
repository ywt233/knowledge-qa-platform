<template>
  <div class="p-6">
    <div class="flex-between mb-4">
      <div class="flex-center gap-3">
        <el-page-header @back="$router.push('/knowledge-base')">
          <template #content><span class="text-lg font-bold">{{ kb?.name || '知识库详情' }}</span></template>
        </el-page-header>
      </div>
      <div class="flex gap-2">
        <el-upload multiple :show-file-list="false" :http-request="uploadFile" :before-upload="checkFile">
          <el-button type="primary"><el-icon><Upload /></el-icon>上传文档</el-button>
        </el-upload>
        <el-button @click="openAddDialog"><el-icon><Plus /></el-icon>添加已有文档</el-button>
      </div>
    </div>

    <el-descriptions :column="3" border class="mb-6" v-if="kb">
      <el-descriptions-item label="描述">{{ kb.description || '-' }}</el-descriptions-item>
      <el-descriptions-item label="文档数">{{ kb.doc_count }}</el-descriptions-item>
      <el-descriptions-item label="切片数">{{ kb.chunk_count }}</el-descriptions-item>
      <el-descriptions-item label="向量模型">{{ kb.embedding_model }}</el-descriptions-item>
      <el-descriptions-item label="可见性">{{ kb.is_public ? '公开' : '私有' }}</el-descriptions-item>
      <el-descriptions-item label="创建时间">{{ kb.created_at?.slice(0,10) }}</el-descriptions-item>
    </el-descriptions>

    <el-card>
      <template #header><span class="font-bold">文档列表</span></template>
      <el-table :data="documents" stripe v-loading="loading">
        <template v-if="loading" #empty><el-skeleton :rows="5" animated /></template>
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="original_name" label="文件名" min-width="200" />
        <el-table-column prop="file_type" label="类型" width="80" />
        <el-table-column label="大小" width="100"><template #default="{row}">{{ formatSize(row.file_size) }}</template></el-table-column>
        <el-table-column label="状态" width="90"><template #default="{row}"><el-tag :type="statusT(row.status)" size="small">{{ statusL(row.status) }}</el-tag></template></el-table-column>
        <el-table-column prop="created_at" label="上传时间" width="170" />
        <el-table-column label="操作" width="160">
          <template #default="{row}">
            <el-popconfirm title="从此KB移除？" @confirm="removeDoc(row.id)"><template #reference><el-button size="small" type="warning" text>移除</el-button></template></el-popconfirm>
            <el-popconfirm title="彻底删除？" @confirm="deleteDoc(row.id)"><template #reference><el-button size="small" type="danger" text>删除</el-button></template></el-popconfirm>
            <el-button size="small" text @click="reparseDoc(row.id)">重解析</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="addDialogVisible" title="添加已有文档" width="650px">
      <el-table :data="availableDocs" stripe @selection-change="onSelect" v-loading="loadingAll">
        <el-table-column type="selection" width="50" />
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="original_name" label="文件名" />
        <el-table-column label="状态" width="90"><template #default="{row}"><el-tag :type="row.status==='parsed'?'success':'info'" size="small">{{ row.status }}</el-tag></template></el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="addDialogVisible = false">取消</el-button>
        <el-button type="primary" :disabled="!selectedDocs.length" @click="addSelected">{{ selectedDocs.length ? `添加(${selectedDocs.length})` : '添加' }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '@/api'
import { useKnowledgeBaseStore } from '@/pinia'

const route = useRoute()
const store = useKnowledgeBaseStore()
const kb = ref<any>(null)
const documents = ref<any[]>([])
const loading = ref(false)
let pollTimer: any = null

onMounted(async () => {
  const id = Number(route.params.id)
  kb.value = await store.fetchDetail(id)
  await loadDocs()
})
onUnmounted(() => { if (pollTimer) clearInterval(pollTimer) })

async function loadDocs() {
  loading.value = true
  try {
    const r = await api.get('/documents/', { params: { knowledge_base_id: kb.value?.id, page_size: 100, _t: Date.now() } })
    documents.value = r.data.data.items || []
  } catch (e) { console.error('loadDocs failed', e) } finally { loading.value = false }
}

function startPolling() {
  let count = 0
  if (pollTimer) clearInterval(pollTimer)
  pollTimer = setInterval(async () => {
    await loadDocs()
    await store.fetchDetail(kb.value.id)
    count++
    const allDone = documents.value.every((d: any) => d.status === 'parsed' || d.status === 'failed')
    if (allDone || count > 15) { clearInterval(pollTimer); pollTimer = null }
  }, 2000)
}

async function uploadFile(options: any) {
  try {
    const fd = new FormData(); fd.append('file', options.file)
    fd.append('knowledge_base_id', String(kb.value.id))
    await api.post('/documents/upload', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
    ElMessage.success('上传成功，后台解析中')
    startPolling()
  } catch (e: any) { ElMessage.error(e?.response?.data?.detail || '上传失败') }
}

function checkFile(file: File) {
  if (file.size > 100 * 1024 * 1024) { ElMessage.error('文件不能超过100MB'); return false }
  return true
}

const addDialogVisible = ref(false)
const availableDocs = ref<any[]>([])
const selectedDocs = ref<any[]>([])
const loadingAll = ref(false)

async function openAddDialog() {
  addDialogVisible.value = true; loadingAll.value = true; selectedDocs.value = []
  try {
    const r = await api.get('/documents/', { params: { page_size: 100, _t: Date.now() } })
    const currentIds = new Set(kb.value?.document_ids || [])
    availableDocs.value = (r.data.data.items || []).filter((d: any) => !currentIds.has(d.id) && d.status === 'parsed')
  } catch {} finally { loadingAll.value = false }
}

function onSelect(val: any[]) { selectedDocs.value = val }

async function addSelected() {
  try {
    const ids = selectedDocs.value.map((d: any) => d.id)
    const r = await api.post(`/knowledge-bases/${kb.value.id}/documents`, { document_ids: ids })
    const { added, skipped } = r.data.data
    if (skipped) ElMessage.warning(`添加 ${added} 个，跳过 ${skipped} 个（需解析完成）`)
    else ElMessage.success(`已添加 ${added} 个`)
    addDialogVisible.value = false; await loadDocs(); await store.fetchDetail(kb.value.id)
  } catch { ElMessage.error('添加失败') }
}

async function reparseDoc(docId: number) {
  try {
    await api.post(`/documents/${docId}/reparse`)
    ElMessage.success('已提交重解析'); startPolling()
  } catch { ElMessage.error('重解析失败') }
}

async function deleteDoc(docId: number) {
  try {
    await api.delete(`/documents/${docId}`)
    documents.value = documents.value.filter(d => d.id !== docId)
    ElMessage.success('已删除')
    await store.fetchDetail(kb.value.id)
  } catch { ElMessage.error('删除失败') }
}

async function removeDoc(docId: number) {
  try {
    documents.value = documents.value.filter(d => d.id !== docId)
    const r = await api.delete(`/knowledge-bases/${kb.value.id}/documents/${docId}`)
    // 用服务端返回的 ID 列表纠正本地数据
    if (r.data.data?.doc_ids) {
      documents.value = documents.value.filter(d => r.data.data.doc_ids.includes(d.id))
    }
    ElMessage.success('已移除')
    await store.fetchDetail(kb.value.id)
  } catch { ElMessage.error('移除失败'); await loadDocs() }
}

function formatSize(b: number) { if (!b) return '0 B'; const i = Math.floor(Math.log(b) / Math.log(1024)); return (b / Math.pow(1024, i)).toFixed(1) + ' ' + ['B', 'KB', 'MB', 'GB'][i] }
function statusT(s: string) { return { parsed: 'success', parsing: 'warning', failed: 'danger', uploaded: 'info' }[s] || 'info' }
function statusL(s: string) { return { uploaded: '已上传', parsing: '解析中', parsed: '已解析', failed: '失败' }[s] || s }
</script>
