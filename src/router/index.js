import { createRouter, createWebHashHistory } from 'vue-router'

const routes = [
  { path: '/',          name: 'home',      component: () => import('../views/Home.vue') },
  { path: '/layout-a',  name: 'layout-a',  component: () => import('../views/layouts/LayoutA.vue') },
  { path: '/layout-b',  name: 'layout-b',  component: () => import('../views/layouts/LayoutB.vue') },
  { path: '/layout-c',  name: 'layout-c',  component: () => import('../views/layouts/LayoutC.vue') },
  { path: '/layout-d',  name: 'layout-d',  component: () => import('../views/layouts/LayoutD.vue') },
  { path: '/qsm',       name: 'qsm',       component: () => import('../views/projects/Qsm.vue') },
  {
    path: '/launcher',
    name: 'launcher',
    component: () => import('../views/projects/Launcher.vue')
  },
  {
    path: '/qsplayer',
    name: 'qsplayer',
    component: () => import('../views/projects/QsPlayer.vue')
  },
  {
    path: '/navpanel',
    name: 'navpanel',
    component: () => import('../views/projects/NavPanel.vue')
  },
  {
    path: '/innokit',
    name: 'innokit',
    component: () => import('../views/projects/InnoKit.vue')
  },
  {
    path: '/qsc',
    name: 'qsc',
    component: () => import('../views/projects/Qsc.vue')
  },
  {
    path: '/rbump',
    name: 'rbump',
    component: () => import('../views/projects/Rbump.vue')
  },
  {
    path: '/uikit',
    name: 'uikit',
    component: () => import('../views/projects/UiKit.vue')
  }
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  }
})

export default router
