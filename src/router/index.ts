// src/router/index.ts
import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import Home from '@/views/Home.vue'
import Room from '@/views/room.vue'
import Circle from '@/views/Circle.vue'


const routes: RouteRecordRaw[] = [
  { path: '/', component: Home },
  { 
    path: '/room/:id',
    component: Room,
    name: 'Room',
    props: true // 3. Важно: передает id как prop в компонент
  },
  { path: '/test', component: Circle },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

export default router