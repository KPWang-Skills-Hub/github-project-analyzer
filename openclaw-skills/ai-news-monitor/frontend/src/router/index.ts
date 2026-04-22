import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('@/views/Home.vue'),
      meta: { title: '概览' }
    },
    {
      path: '/run/:runId',
      name: 'dashboard',
      component: () => import('@/views/Dashboard.vue'),
      meta: { title: '采集详情' }
    },
    {
      path: '/raw-news',
      name: 'raw-news',
      component: () => import('@/views/RawNews.vue'),
      meta: { title: '原始数据' }
    },
    {
      path: '/filtered',
      name: 'filtered',
      component: () => import('@/views/Filtered.vue'),
      meta: { title: '过滤明细' }
    },
    {
      path: '/config',
      name: 'config',
      component: () => import('@/views/Config.vue'),
      meta: { title: '配置管理' }
    },
    {
      path: '/logs',
      name: 'logs',
      component: () => import('@/views/Logs.vue'),
      meta: { title: '日志中心' }
    }
  ]
})

router.beforeEach((to) => {
  document.title = `${to.meta.title || '监控'} - AI资讯早报`
})

export default router
