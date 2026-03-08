import { createRouter, createWebHistory } from 'vue-router'

import HomeView from '../views/HomeView.vue'
import PlayerView from '../views/PlayerView.vue'
import TaskDetailView from '../views/TaskDetailView.vue'
import TaskListView from '../views/TaskListView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/tasks',
      name: 'task-list',
      component: TaskListView,
    },
    {
      path: '/tasks/:taskId',
      name: 'task-detail',
      component: TaskDetailView,
      props: true,
    },
    {
      path: '/player/:assetId',
      name: 'player',
      component: PlayerView,
      props: true,
    },
  ],
})

export default router
