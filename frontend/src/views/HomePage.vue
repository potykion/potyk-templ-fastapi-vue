<script setup lang="ts">
import Button from "primevue/button";
import Message from "primevue/message";
import { onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { health } from "@/api";

const status = ref<string | null>(null);
const error = ref<string | null>(null);

onMounted(async () => {
  try {
    const { data, error: requestError } = await health();
    if (requestError || !data) {
      error.value = "API не ответил";
      return;
    }
    status.value = data.status ?? "ok";
  } catch (err) {
    error.value = err instanceof Error ? err.message : "API не ответил";
  }
});
</script>

<template>
  <main class="page">
    <h1>Potyk Template</h1>
    <p class="lead">
      Каркас FastAPI + Vue 3. Страница «Записи» — пример CRUD, его можно заменить своей сущностью.
    </p>

    <Message v-if="error" severity="error" :closable="false">{{ error }}</Message>
    <Message v-else-if="status" severity="success" :closable="false">
      API health: {{ status }}
    </Message>
    <Message v-else severity="secondary" :closable="false">Проверяю API…</Message>

    <div class="actions">
      <RouterLink :to="{ name: 'items' }">
        <Button label="Открыть записи" icon="pi pi-list" />
      </RouterLink>
    </div>
  </main>
</template>

<style scoped>
.page {
  max-width: 48rem;
  margin: 0 auto;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

h1 {
  margin: 0;
  font-size: 1.6rem;
}

.lead {
  margin: 0;
  color: #475569;
}

.actions {
  display: flex;
  gap: 0.75rem;
}
</style>
