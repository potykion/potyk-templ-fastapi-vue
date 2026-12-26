import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "@/stores/auth";
import HomePage from "@/views/HomePage.vue";
import ItemsPage from "@/views/ItemsPage.vue";
import LoginPage from "@/views/LoginPage.vue";

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: "/login",
      name: "login",
      component: LoginPage,
      meta: { public: true },
    },
    {
      path: "/",
      name: "home",
      component: HomePage,
      meta: { section: "home" },
    },
    {
      path: "/items",
      name: "items",
      component: ItemsPage,
      meta: { section: "items" },
    },
  ],
});

router.beforeEach(async (to) => {
  const auth = useAuthStore();
  if (to.meta.public) {
    if (auth.isAuthenticated && to.name === "login") {
      return { name: "home" };
    }
    return true;
  }
  if (!auth.token) {
    return { name: "login", query: { redirect: to.fullPath } };
  }
  if (!auth.user) {
    const ok = await auth.fetchMe();
    if (!ok) {
      return { name: "login", query: { redirect: to.fullPath } };
    }
  }
  return true;
});

export default router;
