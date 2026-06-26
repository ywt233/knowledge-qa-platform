<template>
  <div class="p-6">
    <h2 class="text-xl font-bold mb-6">系统设置</h2>
    <el-card>
      <el-form label-width="140px" class="max-w-600px">
        <el-form-item label="切片大小"><el-input-number v-model="form.chunk_size" :min="100" :max="2000" :step="50" /></el-form-item>
        <el-form-item label="切片重叠"><el-input-number v-model="form.chunk_overlap" :min="0" :max="200" :step="10" /></el-form-item>
        <el-form-item label="检索返回数"><el-input-number v-model="form.retrieval_top_k" :min="3" :max="50" /></el-form-item>
        <el-form-item label="精排返回数"><el-input-number v-model="form.rerank_top_k" :min="1" :max="20" /></el-form-item>
        <el-form-item label="向量检索权重"><el-slider v-model="form.hybrid_search_weight" :min="0" :max="1" :step="0.1" style="width:200px" /></el-form-item>
        <el-form-item label="最大上传(MB)"><el-input-number v-model="form.max_upload_size_mb" :min="10" :max="500" /></el-form-item>
        <el-form-item><el-button type="primary" @click="save">保存设置</el-button></el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { api } from '@/api'

const form = reactive<Record<string, any>>({})

onMounted(async () => {
  try {
    const r = await api.get('/system/configs')
    for (const c of r.data.data.items) form[c.key] = c.value
  } catch {}
})

async function save() {
  try {
    for (const [key, value] of Object.entries(form)) {
      await api.put(`/system/configs/${key}`, { value: String(value) })
    }
    ElMessage.success('设置已保存')
  } catch { ElMessage.error('保存失败') }
}
</script>
