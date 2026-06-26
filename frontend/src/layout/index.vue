<template>
  <el-container class="h-screen">
    <el-aside :width="collapsed ? '64px' : '220px'" class="aside">
      <div class="logo flex-center">
        <el-icon :size="26" color="#7c9a92"><ChatDotRound /></el-icon>
        <span v-show="!collapsed" class="ml-2 text-base font-semibold whitespace-nowrap">知识库问答</span>
      </div>
      <el-menu :default-active="activeMenu" :collapse="collapsed" :collapse-transition="false"
        background-color="#f5f1ec" text-color="#8b8178" active-text-color="#7c9a92" router>
        <el-menu-item index="/chat"><el-icon><ChatDotRound /></el-icon><template #title>AI 问答</template></el-menu-item>
        <el-menu-item index="/documents"><el-icon><Document /></el-icon><template #title>文档管理</template></el-menu-item>
        <el-menu-item index="/knowledge-base"><el-icon><Collection /></el-icon><template #title>知识库</template></el-menu-item>
        <el-menu-item index="/dashboard"><el-icon><DataAnalysis /></el-icon><template #title>仪表盘</template></el-menu-item>
        <el-sub-menu index="/system" v-if="auth.isAdmin">
          <template #title><el-icon><Setting /></el-icon><span>系统管理</span></template>
          <el-menu-item index="/system/users">用户管理</el-menu-item>
          <el-menu-item index="/system/logs">审计日志</el-menu-item>
          <el-menu-item index="/system/settings">系统设置</el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>
    <el-container>
      <el-header class="header flex-between">
        <div class="flex-center">
          <el-icon class="cursor-pointer text-lg mr-3" @click="collapsed = !collapsed"><Fold v-if="!collapsed" /><Expand v-else /></el-icon>
          <el-breadcrumb separator="/"><el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item><el-breadcrumb-item v-if="route.meta.title && !route.meta.hidden">{{ route.meta.title }}</el-breadcrumb-item></el-breadcrumb>
        </div>
        <el-dropdown trigger="click" @command="handleCmd">
          <span class="flex-center cursor-pointer user-btn">
            <el-avatar :size="28" :icon="UserFilled" />
            <span class="ml-2 text-sm">{{ auth.user?.display_name || '用户' }}</span>
            <el-icon class="ml-1"><ArrowDown /></el-icon>
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item disabled><b>{{ auth.user?.display_name }}</b> · {{ auth.isAdmin ? '管理员' : '用户' }}</el-dropdown-item>
              <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </el-header>
      <el-main class="main"><router-view /></el-main>
    </el-container>
  </el-container>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox } from 'element-plus'
import { UserFilled, ArrowDown } from '@element-plus/icons-vue'
import { useAuthStore } from '@/pinia'

const route = useRoute(); const router = useRouter(); const auth = useAuthStore()
const collapsed = ref(false)
onMounted(async () => { if (!auth.user) await auth.fetchUser() })
const activeMenu = computed(() => route.path.startsWith('/system') ? '/system' : route.path)
async function handleCmd(cmd: string) {
  if (cmd === 'logout') { try { await ElMessageBox.confirm('确定退出？', '提示', { type: 'warning' }) } catch { return }; auth.logout(); router.push('/login') }
}
</script>

<style scoped>
.aside { background: #f5f1ec; border-right: 1px solid #ece5db; transition: width 0.3s; }
.logo { height: 58px; background: #ede6dc; padding: 0 16px; color: #665d50; }
.header { height: 58px; background: #fff; border-bottom: 1px solid #f0ece6; }
.main { background: #faf9f7; min-height: calc(100vh - 58px); }
.user-btn { padding: 4px 10px; border-radius: 8px; color: #777; }
.user-btn:hover { background: #f5f1ec; }
</style>
