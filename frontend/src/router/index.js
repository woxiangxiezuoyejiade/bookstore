import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../views/Home.vue'),
      children: [
        {
          path: '',
          name: 'books',
          component: () => import('../views/Books.vue')
        },
      
        {
          path: 'book/:id',
          name: 'book-detail',
          component: () => import('../components/BookDetail.vue')
        },
        {
          path: 'cart',
          name: 'cart',
          component: () => import('../views/Cart.vue')
        },

        {
          path: 'orders',
          name: 'orders',
          component: () => import('../views/Orders.vue'),
          meta: { requiresAuth: true }
        },
        {
          path: 'order/:id',
          name: 'order-detail',
          component: () => import('../views/OrderDetail.vue'),
          meta: { requiresAuth: true }
        },
        {
          path: 'address',
          name: 'address',
          component: () => import('../views/Address.vue'),
          meta: { requiresAuth: true }
        },
      
        {
          path: 'after-sale',
          name: 'after-sale',
          component: () => import('../views/AfterSale.vue'),
          meta: { requiresAuth: true }
        },
        {
          path: 'viewing-history',
          name: 'viewing-history',
          component: () => import('../views/ViewingHistory.vue'),
          meta: { requiresAuth: true }
        }
      ]
    },
    {
      path: '/admin',
      name: 'admin',
      component: () => import('../views/Admin.vue'),
      meta: { requiresAuth: true }
    },
    {
      path: '/auth',
      name: 'auth',
      component: () => import('../views/Auth.vue')
    }
  ]
})

// 导航守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  
  if (to.matched.some(record => record.meta.requiresAuth)) {
    if (!token) {
      next({ name: 'auth' })
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router
