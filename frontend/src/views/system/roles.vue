<template>
  <div class="p-6">
    <h2 class="text-xl font-bold mb-6">角色权限</h2>
    <el-card>
      <el-table :data="roles" stripe>
        <el-table-column prop="name" label="角色" width="120"><template #default="{row}"><el-tag :type="row.type">{{ row.name }}</el-tag></template></el-table-column>
        <el-table-column label="可访问功能" min-width="400">
          <template #default="{row}">
            <el-tag v-for="p in row.permissions" :key="p" size="small" class="mr-1 mb-1" effect="plain">{{ p }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="用户数" width="100"><template #default="{row}">{{ row.user_count || 0 }}</template></el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { api } from '@/api'

const roles = ref([
  { name: '管理员', type: 'danger',
    permissions: ['AI问答', '文档管理', '知识库管理', '仪表盘', '审计日志', '用户管理', '系统设置', '角色查看'],
    user_count: 0 },
  { name: '普通用户', type: '',
    permissions: ['AI问答', '文档管理', '知识库管理', '仪表盘'],
    user_count: 0 },
  { name: '只读用户', type: 'info',
    permissions: ['AI问答', '仪表盘', '查看文档', '查看知识库'],
    user_count: 0 },
])

onMounted(async () => {
  try {
    const r = await api.get('/users/', { params: { page_size: 100 } })
    const users = r.data.data.items || []
    const counts: Record<string, number> = {}
    users.forEach((u: any) => { counts[u.role] = (counts[u.role] || 0) + 1 })
    roles.value.forEach(r => { r.user_count = counts[r.type === 'danger' ? 'admin' : r.type === 'info' ? 'readonly' : 'user'] || 0 })
  } catch {}
})
</script>
