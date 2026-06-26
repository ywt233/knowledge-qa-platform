<template>
  <div class="p-6">
    <h2 class="text-xl font-bold mb-6">系统设置</h2>
    <el-card>
      <el-form label-width="140px" class="max-w-600px">
        <el-form-item label="默认 LLM 模型"><el-select :model-value="configs.default_model" class="w-full"><el-option label="DeepSeek-V3" value="deepseek-chat" /><el-option label="Qwen3-235B" value="qwen3-235b" /></el-select></el-form-item>
        <el-form-item label="切片大小"><el-input-number :model-value="configs.chunk_size" :min="100" :max="2000" :step="50" /></el-form-item>
        <el-form-item label="切片重叠"><el-input-number :model-value="configs.chunk_overlap" :min="0" :max="200" :step="10" /></el-form-item>
        <el-form-item label="检索返回数"><el-input-number :model-value="configs.retrieval_top_k" :min="3" :max="50" /></el-form-item>
        <el-form-item label="精排返回数"><el-input-number :model-value="configs.rerank_top_k" :min="1" :max="20" /></el-form-item>
        <el-form-item label="向量检索权重"><el-slider :model-value="configs.hybrid_search_weight" :min="0" :max="1" :step="0.1" style="width:200px" /></el-form-item>
        <el-form-item label="最大上传文件(MB)"><el-input-number :model-value="configs.max_upload_size_mb" :min="10" :max="500" /></el-form-item>
        <el-form-item><el-button type="primary">保存设置</el-button></el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { api } from '@/api'

const configs = ref<Record<string, any>>({})

onMounted(async () => {
  try { const r = await api.get('/system/configs'); for (const c of r.data.data.items) configs.value[c.key] = c.value }
  catch {}
})
</script>
