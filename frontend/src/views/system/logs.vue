<template>
  <div class="system-logs p-6">
    <h2 class="text-xl font-bold mb-6">审计日志</h2>
    <el-card>
      <el-table :data="[]" stripe>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="用户" />
        <el-table-column prop="action" label="操作" />
        <el-table-column prop="resource" label="资源" />
        <el-table-column prop="ipAddress" label="IP" />
        <el-table-column prop="createdAt" label="时间" />
      </el-table>
    </el-card>
  </div>
</template>
