import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user.js'

const routes = [
  { path: '/login', component: () => import('../views/Login.vue'), meta: { public: true } },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      { path: 'dashboard', component: () => import('../views/Dashboard.vue') },
      { path: 'vehicles', component: () => import('../views/Vehicles.vue') },
      { path: 'drivers', component: () => import('../views/Drivers.vue') },
      { path: 'dispatch', component: () => import('../views/Dispatch.vue') },
      { path: 'maintenance', component: () => import('../views/Maintenance.vue') },
      { path: 'expenses', component: () => import('../views/Expenses.vue') },
      { path: 'report', component: () => import('../views/Report.vue') },
      { path: 'users', component: () => import('../views/Users.vue') },
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const store = useUserStore()
  if (!to.meta.public && !store.isLoggedIn) {
    return '/login'
  }
})

export default router
