import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/pinia'

const routes: RouteRecordRaw[] = [
  { path: '/login', name: 'Login', component: () => import('@/views/login/index.vue'), meta: { hidden: true } },
  {
    path: '/', component: () => import('@/layout/index.vue'), redirect: '/chat',
    meta: { requiresAuth: true },
    children: [
      { path: 'chat', name: 'Chat', component: () => import('@/views/chat/index.vue'), meta: { title: 'AI 问答', icon: 'ChatDotRound' } },
      { path: 'documents', name: 'Documents', component: () => import('@/views/document/index.vue'), meta: { title: '文档管理', icon: 'Document' } },
      { path: 'knowledge-base', name: 'KnowledgeBase', component: () => import('@/views/knowledge-base/index.vue'), meta: { title: '知识库', icon: 'Collection' } },
      { path: 'knowledge-base/:id', name: 'KBDetail', component: () => import('@/views/knowledge-base/detail.vue'), meta: { title: '知识库详情', hidden: true } },
      { path: 'dashboard', name: 'Dashboard', component: () => import('@/views/dashboard/index.vue'), meta: { title: '仪表盘', icon: 'DataAnalysis' } },
      {
        path: 'system', name: 'System', redirect: '/system/users',
        meta: { title: '系统管理', icon: 'Setting', roles: ['admin'] },
        children: [
          { path: 'users', name: 'SystemUsers', component: () => import('@/views/system/users.vue'), meta: { title: '用户管理', roles: ['admin'] } },
          { path: 'roles', name: 'SystemRoles', component: () => import('@/views/system/roles.vue'), meta: { title: '角色管理', roles: ['admin'] } },
          { path: 'logs', name: 'SystemLogs', component: () => import('@/views/system/logs.vue'), meta: { title: '审计日志', roles: ['admin'] } },
          { path: 'settings', name: 'SystemSettings', component: () => import('@/views/system/settings.vue'), meta: { title: '系统设置', roles: ['admin'] } },
        ],
      },
    ],
  },
  { path: '/:pathMatch(.*)*', name: 'NotFound', component: () => import('@/views/error/404.vue'), meta: { hidden: true } },
]

const router = createRouter({ history: createWebHistory(), routes })

router.beforeEach((to, _from, next) => {
  const auth = useAuthStore()
  if (to.path === '/login') return auth.token ? next('/chat') : next()
  if (to.matched.some(r => r.meta.requiresAuth) && !auth.token) return next(`/login?redirect=${to.path}`)
  const roles = to.meta.roles as string[] | undefined
  if (roles && !roles.includes(auth.user?.role || 'user')) return next('/chat')
  next()
})

export default router
