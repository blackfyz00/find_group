// src/router/index.ts
import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import Home from '@/views/Home.vue'
import Tap_ontap from '@/views/tap_ontap.vue'

const routes: RouteRecordRaw[] = [
  { path: '/', component: Home },
  { path: '/frstbtn', component: Tap_ontap }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

export default router