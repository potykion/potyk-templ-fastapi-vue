<script setup lang="ts">
import { storeToRefs } from "pinia";
import Button from "primevue/button";
import Column from "primevue/column";
import DataTable from "primevue/datatable";
import Dialog from "primevue/dialog";
import InputText from "primevue/inputtext";
import Message from "primevue/message";
import Textarea from "primevue/textarea";
import { useConfirm } from "primevue/useconfirm";
import { onMounted, ref } from "vue";
import type { Item } from "@/api";
import { useItemsStore } from "@/stores/items";

const store = useItemsStore();
const confirm = useConfirm();
const { items, total, loading, error, saving, saveError, isEmpty } = storeToRefs(store);

const dialogVisible = ref(false);
const editingId = ref<number | null>(null);
const title = ref("");
const notes = ref("");

onMounted(() => {
  void store.fetchItems();
});

function openCreate(): void {
  editingId.value = null;
  title.value = "";
  notes.value = "";
  dialogVisible.value = true;
}

function openEdit(item: Item): void {
  editingId.value = item.id;
  title.value = item.title;
  notes.value = item.notes ?? "";
  dialogVisible.value = true;
}

async function onSave(): Promise<void> {
  const payload = { title: title.value.trim(), notes: notes.value.trim() };
  const saved =
    editingId.value === null
      ? await store.createItem(payload)
      : await store.updateItem(editingId.value, payload);
  if (saved) {
    dialogVisible.value = false;
  }
}

function onDelete(item: Item): void {
  confirm.require({
    message: `Удалить «${item.title}»?`,
    header: "Удаление",
    icon: "pi pi-exclamation-triangle",
    acceptLabel: "Удалить",
    rejectLabel: "Отмена",
    acceptClass: "p-button-danger",
    accept: () => {
      void store.deleteItem(item.id);
    },
  });
}
</script>

<template>
  <main class="page">
    <div class="page-head">
      <div>
        <h1>Записи</h1>
        <p class="muted">Пример CRUD. Всего: {{ total }}</p>
      </div>
      <Button label="Добавить" icon="pi pi-plus" @click="openCreate" />
    </div>

    <Message v-if="error" severity="error" :closable="false">{{ error }}</Message>
    <Message v-else-if="isEmpty" severity="secondary" :closable="false">
      Пока пусто — добавь первую запись.
    </Message>

    <DataTable :value="items" :loading="loading" data-key="id" striped-rows>
      <Column field="title" header="Название" />
      <Column field="notes" header="Заметка" />
      <Column header="" style="width: 8rem">
        <template #body="{ data }">
          <div class="row-actions">
            <Button
              icon="pi pi-pencil"
              severity="secondary"
              text
              rounded
              aria-label="Редактировать"
              @click="openEdit(data)"
            />
            <Button
              icon="pi pi-trash"
              severity="danger"
              text
              rounded
              aria-label="Удалить"
              @click="onDelete(data)"
            />
          </div>
        </template>
      </Column>
    </DataTable>

    <Dialog
      v-model:visible="dialogVisible"
      modal
      :header="editingId === null ? 'Новая запись' : 'Редактировать'"
      :style="{ width: '28rem' }"
    >
      <div class="dialog-fields">
        <label class="field">
          <span>Название</span>
          <InputText v-model="title" class="w-full" :disabled="saving" />
        </label>
        <label class="field">
          <span>Заметка</span>
          <Textarea v-model="notes" class="w-full" rows="4" :disabled="saving" />
        </label>
        <Message v-if="saveError" severity="error" :closable="false">{{ saveError }}</Message>
      </div>
      <template #footer>
        <Button label="Отмена" severity="secondary" text @click="dialogVisible = false" />
        <Button label="Сохранить" :loading="saving" :disabled="!title.trim()" @click="onSave" />
      </template>
    </Dialog>
  </main>
</template>

<style scoped>
.page {
  max-width: 56rem;
  margin: 0 auto;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.page-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

h1 {
  margin: 0;
  font-size: 1.6rem;
}

.muted {
  margin: 0.25rem 0 0;
  color: #64748b;
}

.row-actions {
  display: flex;
  justify-content: flex-end;
}

.dialog-fields {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.w-full {
  width: 100%;
}
</style>
