<script setup lang="ts">
import Button from "primevue/button";
import ConfirmDialog from "primevue/confirmdialog";
import Menubar from "primevue/menubar";
import type { MenuItem } from "primevue/menuitem";
import Toast from "primevue/toast";
import { computed } from "vue";
import { RouterLink, RouterView, useRoute, useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";

type NavItem = MenuItem & {
  route?: { name: string };
};

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();
const showShell = computed(() => !route.meta.public);
const isLocal = import.meta.env.DEV;
const localWatermarkCount = 20;

const activeSection = computed(() => {
  const section = route.matched.find((record) => record.meta.section)?.meta.section;
  return typeof section === "string" ? section : undefined;
});

const navItems = computed<NavItem[]>(() => [
  {
    label: "Главная",
    icon: "pi pi-home",
    route: { name: "home" },
  },
  {
    label: "Записи",
    icon: "pi pi-list",
    route: { name: "items" },
  },
]);

const items = computed<NavItem[]>(() =>
  navItems.value.map((item) => ({
    ...item,
    class: item.route?.name === activeSection.value ? "p-menubar-item-active" : undefined,
  })),
);

async function onLogout(): Promise<void> {
  await auth.logout();
  await router.push({ name: "login" });
}
</script>

<template>
  <ConfirmDialog />
  <Toast />
  <div v-if="isLocal" class="local-watermarks" aria-hidden="true">
    <span v-for="index in localWatermarkCount" :key="index" class="local-watermark">
      ЛОКАЛКА
    </span>
  </div>
  <div class="app-shell">
    <div v-if="showShell" class="app-top">
      <Menubar :model="items" class="app-bar">
        <template #start>
          <RouterLink :to="{ name: 'home' }" class="brand">potyk-templ</RouterLink>
        </template>
        <template #item="{ item, props }">
          <RouterLink v-if="item.route" v-slot="{ href, navigate }" :to="item.route" custom>
            <a
              v-bind="props.action"
              :href="href"
              :aria-current="item.route.name === activeSection ? 'page' : undefined"
              @click="navigate"
            >
              <span v-if="item.icon" :class="item.icon" />
              <span>{{ item.label }}</span>
            </a>
          </RouterLink>
          <a v-else v-bind="props.action">
            <span v-if="item.icon" :class="item.icon" />
            <span>{{ item.label }}</span>
          </a>
        </template>
        <template #end>
          <div class="bar-end">
            <Button
              :label="auth.user?.login || 'Выйти'"
              icon="pi pi-sign-out"
              severity="secondary"
              text
              @click="onLogout"
            />
          </div>
        </template>
      </Menubar>
    </div>
    <RouterView />
  </div>
</template>

<style scoped>
.app-shell {
  position: relative;
  z-index: 1;
  min-height: 100vh;
}

.app-top {
  position: sticky;
  top: 0;
  z-index: 10;
}

.local-watermarks {
  position: fixed;
  z-index: 0;
  inset: 0;
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  grid-template-rows: repeat(4, 1fr);
  align-items: center;
  justify-items: center;
  overflow: hidden;
  pointer-events: none;
  user-select: none;
}

.local-watermark {
  color: rgba(100, 116, 139, 0.06);
  transform: rotate(-35deg);
  font-size: clamp(2rem, 5vw, 5rem);
  font-weight: 800;
  letter-spacing: 0.08em;
  line-height: 1;
  white-space: nowrap;
}

.app-bar {
  border-radius: 0;
  border-left: none;
  border-right: none;
  border-top: none;
}

.app-bar :deep(.p-menubar-item-active > .p-menubar-item-content) {
  background: var(--p-surface-100);
  color: var(--p-surface-700);
  font-weight: 600;
  box-shadow: inset 0 0 0 1px var(--p-surface-300);
}

.app-bar :deep(.p-menubar-button) {
  position: relative;
  order: -1;
}

.brand {
  margin-right: 0.75rem;
  color: inherit;
  font-weight: 700;
  font-size: 1.05rem;
  letter-spacing: 0.02em;
  text-decoration: none;
  white-space: nowrap;
}

.bar-end {
  display: flex;
  align-items: center;
  gap: 0.25rem;
}
</style>
