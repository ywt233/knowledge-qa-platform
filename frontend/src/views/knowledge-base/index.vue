<template>
  <div class="kb-page p-6">
    <div class="flex-between mb-6">
      <h2 class="text-xl font-bold">知识库管理</h2>
      <el-button type="primary" @click="showCreateDialog = true">
        <el-icon><Plus /></el-icon>
        创建知识库
      </el-button>
    </div>

    <div class="grid grid-cols-3 gap-6">
      <el-card
        v-for="kb in knowledgeBases"
        :key="kb.id"
        class="kb-card cursor-pointer hover:shadow-lg transition-shadow"
        @click="viewKB(kb.id)"
      >
        <div class="flex-between mb-4">
          <el-icon :size="32" color="#409eff"><Collection /></el-icon>
          <el-tag :type="kb.isPublic ? 'success' : 'info'" size="small">
            {{ kb.isPublic ? '公开' : '私有' }}
          </el-tag>
        </div>
        <h3 class="text-lg font-bold mb-2">{{ kb.name }}</h3>
        <p class="text-sm text-gray-500 mb-4 text-ellipsis">{{ kb.description }}</p>
        <div class="flex-between text-sm text-gray-400">
          <span>{{ kb.docCount }} 个文档</span>
          <span>{{ kb.chunkCount }} 个切片</span>
        </div>
      </el-card>
    </div>

    <!-- 创建知识库对话框 -->
    <el-dialog v-model="showCreateDialog" title="创建知识库" width="500px">
      <el-form :model="kbForm" label-width="80px">
        <el-form-item label="名称" required>
          <el-input v-model="kbForm.name" placeholder="请输入知识库名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="kbForm.description" type="textarea" :rows="3" />
        </el-form-item>
        <el-form-item label="向量模型">
          <el-select v-model="kbForm.embeddingModel" class="w-full">
            <el-option label="bge-m3 (推荐)" value="BAAI/bge-m3" />
            <el-option label="stella-large-zh" value="infgrad/stella-large-zh-v4" />
          </el-select>
        </el-form-item>
        <el-form-item label="公开">
          <el-switch v-model="kbForm.isPublic" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createKB">确认创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const knowledgeBases = ref<any[]>([])
const showCreateDialog = ref(false)
const kbForm = ref({ name: '', description: '', embeddingModel: 'BAAI/bge-m3', isPublic: false })

function viewKB(id: number) {}
function createKB() { showCreateDialog.value = false }
</script>
