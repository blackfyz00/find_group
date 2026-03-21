// src/router/index.ts
import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import Home from '@/views/Home.vue'
import Room from '@/views/room.vue'
import Circle from '@/views/Circle.vue'
import AuthPage from '@/views/AuthPage.vue'
import CreateRoom from '@/views/CreateRoom.vue'


const routes: RouteRecordRaw[] = [
  { path: '/', component: Home },
  { 
    path: '/room/:id',
    component: Room,
    name: 'Room',
    props: true // 3. Важно: передает id как prop в компонент
  },
  {path: '/room/:id/breakdown', 
    component: Circle,
    props: true},
  { path: '/auth', component: AuthPage},
  {path: '/create', component: CreateRoom}
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

router.beforeEach((to, from, next) => {
  const isAuthenticated = !!localStorage.getItem('token');
  
  // Список страниц, куда пускаем без токена
  const publicPages = ['/auth']; 
  const authRequired = !publicPages.includes(to.path);

  if (authRequired && !isAuthenticated) {
    next('/auth');
  } else {
    next();
  }
});
;

export default router