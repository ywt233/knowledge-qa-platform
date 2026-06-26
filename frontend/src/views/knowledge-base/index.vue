<template>
  <div class="p-6">
    <div class="flex-between mb-6">
      <h2 class="text-xl font-bold">知识库管理</h2>
      <el-button type="primary" @click="openCreate"><el-icon><Plus /></el-icon>创建知识库</el-button>
    </div>
    <el-row :gutter="20" v-loading="loading">
      <el-col :span="8" v-for="kb in store.knowledgeBases" :key="kb.id" class="mb-5">
        <el-card shadow="hover" class="kb-card cursor-pointer" @click="$router.push(`/knowledge-base/${kb.id}`)">
          <div class="flex-between mb-3">
            <el-icon :size="28" color="#409eff"><Collection /></el-icon>
            <div class="flex gap-2">
              <el-tag :type="kb.is_public ? 'success' : 'info'" size="small">{{ kb.is_public ? '公开' : '私有' }}</el-tag>
            </div>
          </div>
          <h3 class="text-lg font-bold mb-1 truncate">{{ kb.name }}</h3>
          <p class="text-sm text-gray-400 mb-3 truncate">{{ kb.description || '暂无描述' }}</p>
          <div class="flex-between text-xs text-gray-400">
            <span>{{ kb.doc_count }} 个文档</span>
            <span>{{ kb.chunk_count }} 个切片</span>
          </div>
        </el-card>
      </el-col>
    </el-row>
    <el-empty v-if="!loading && !store.knowledgeBases.length" description="暂无知识库，点击上方按钮创建" />

    <el-dialog v-model="dialogVisible" :title="editing ? '编辑知识库' : '创建知识库'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称" required><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
        <el-form-item label="公开"><el-switch v-model="form.is_public" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submit">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useKnowledgeBaseStore } from '@/pinia'

const store = useKnowledgeBaseStore()
const loading = ref(false)
const dialogVisible = ref(false)
const editing = ref(false)
const editingId = ref<number | null>(null)
const form = reactive({ name: '', description: '', is_public: false })

onMounted(() => load())
async function load() { loading.value = true; await store.fetchAll(); loading.value = false }

function openCreate() { editing.value = false; editingId.value = null; form.name = ''; form.description = ''; form.is_public = false; dialogVisible.value = true }
function openEdit(kb: any) { editing.value = true; editingId.value = kb.id; form.name = kb.name; form.description = kb.description || ''; form.is_public = kb.is_public; dialogVisible.value = true }

async function submit() {
  if (!form.name.trim()) return ElMessage.warning('请输入名称')
  if (editing.value && editingId.value) { await store.update(editingId.value, { name: form.name, description: form.description, is_public: form.is_public }); ElMessage.success('已更新') }
  else { await store.create({ name: form.name, description: form.description, is_public: form.is_public }); ElMessage.success('已创建') }
  dialogVisible.value = false; await load()
}
</script>
