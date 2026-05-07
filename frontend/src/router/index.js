import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import FileManagerView from '../views/FileManagerView.vue'
import CleaningView from '../views/CleaningView.vue'
import SearchView from '../views/SearchView.vue'
import ExportView from '../views/ExportView.vue'
import QualityReportView from '../views/QualityReportView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/files',
      name: 'file-manager',
      component: FileManagerView,
    },
    {
      path: '/cleaning',
      name: 'cleaning',
      component: CleaningView,
    },
    {
      path: '/search',
      name: 'search',
      component: SearchView,
    },
    {
      path: '/export',
      name: 'export',
      component: ExportView,
    },
    {
      path: '/quality',
      name: 'quality',
      component: QualityReportView,
    },
  ],
})

export default router
