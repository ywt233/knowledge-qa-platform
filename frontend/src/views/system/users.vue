<template>
  <div class="p-6">
    <div class="flex-between mb-6"><h2 class="text-xl font-bold">用户管理</h2><el-button type="primary" @click="openCreate"><el-icon><Plus /></el-icon>创建用户</el-button></div>
    <el-card>
      <el-table :data="items" stripe v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="display_name" label="显示名" width="120" />
        <el-table-column prop="email" label="邮箱" width="200" />
        <el-table-column label="角色" width="100"><template #default="{row}"><el-tag :type="row.role === 'admin' ? 'danger' : 'info'" size="small">{{ row.role === 'admin' ? '管理员' : row.role === 'readonly' ? '只读' : '用户' }}</el-tag></template></el-table-column>
        <el-table-column label="状态" width="80"><template #default="{row}"><el-tag :type="row.is_active ? 'success' : 'danger'" size="small">{{ row.is_active ? '启用' : '禁用' }}</el-tag></template></el-table-column>
        <el-table-column prop="last_login" label="最后登录" width="170" />
        <el-table-column label="操作" width="200"><template #default="{row}"><el-button size="small" @click="openEdit(row)">编辑</el-button><el-popconfirm title="确定?" @confirm="toggleActive(row)"><template #reference><el-button size="small" :type="row.is_active ? 'warning' : 'success'">{{ row.is_active ? '禁用' : '启用' }}</el-button></template></el-popconfirm></template></el-table-column>
      </el-table>
      <el-pagination class="mt-4 flex justify-end" v-model:current-page="page" v-model:page-size="pageSize" :total="total" layout="total, prev, pager, next" @current-change="load" />
    </el-card>
    <el-dialog v-model="dialogVisible" :title="editing ? '编辑用户' : '创建用户'" width="450px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="用户名" v-if="!editing"><el-input v-model="form.username" /></el-form-item>
        <el-form-item label="显示名"><el-input v-model="form.display_name" /></el-form-item>
        <el-form-item label="邮箱"><el-input v-model="form.email" /></el-form-item>
        <el-form-item label="角色"><el-select v-model="form.role"><el-option label="管理员" value="admin" /><el-option label="用户" value="user" /><el-option label="只读" value="readonly" /></el-select></el-form-item>
        <el-form-item label="密码" v-if="!editing"><el-input v-model="form.password" type="password" /></el-form-item>
      </el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" @click="submit">确认</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import { api } from '@/api'

const items = ref<any[]>([]); const loading = ref(false)
const page = ref(1); const pageSize = ref(20); const total = ref(0)
const dialogVisible = ref(false); const editing = ref(false); const editingId = ref<number | null>(null)
const form = reactive({ username: '', display_name: '', email: '', role: 'user', password: '' })

onMounted(() => load())

async function load() {
  loading.value = true
  try { const r = await api.get('/users/', { params: { page: page.value, page_size: pageSize.value } }); items.value = r.data.data.items; total.value = r.data.data.total }
  catch {} finally { loading.value = false }
}

function openCreate() { editing.value = false; editingId.value = null; form.username = ''; form.display_name = ''; form.email = ''; form.role = 'user'; form.password = ''; dialogVisible.value = true }
function openEdit(row: any) { editing.value = true; editingId.value = row.id; form.username = row.username; form.display_name = row.display_name; form.email = row.email; form.role = row.role; form.password = ''; dialogVisible.value = true }

async function submit() {
  try {
    if (editing.value) await api.put(`/users/${editingId.value}`, { display_name: form.display_name, email: form.email, role: form.role })
    else await api.post('/users/', { username: form.username, display_name: form.display_name, email: form.email, role: form.role, password: form.password || 'Temp@123' })
    ElMessage.success(editing.value ? '更新成功' : '创建成功'); dialogVisible.value = false; load()
  } catch (e: any) { ElMessage.error(e?.response?.data?.detail || '操作失败') }
}

async function toggleActive(row: any) { await api.put(`/users/${row.id}`, { is_active: !row.is_active }); load() }
</script>
