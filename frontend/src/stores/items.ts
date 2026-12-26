import { defineStore } from "pinia";
import { computed, ref } from "vue";
import type { Item } from "@/api";
import {
  createItem as createItemApi,
  deleteItem as deleteItemApi,
  listItems,
  updateItem as updateItemApi,
} from "@/api";

export type ItemPayload = {
  title: string;
  notes: string;
};

function detailFromError(requestError: unknown, fallback: string): string {
  if (
    requestError &&
    typeof requestError === "object" &&
    "detail" in requestError &&
    typeof requestError.detail === "string"
  ) {
    return requestError.detail;
  }
  return fallback;
}

export const useItemsStore = defineStore("items", () => {
  const items = ref<Item[]>([]);
  const total = ref(0);
  const loading = ref(false);
  const error = ref<string | null>(null);
  const saving = ref(false);
  const saveError = ref<string | null>(null);

  const isEmpty = computed(() => !loading.value && items.value.length === 0);

  async function fetchItems(): Promise<void> {
    loading.value = true;
    error.value = null;
    try {
      const { data, error: requestError } = await listItems();
      if (requestError || !data) {
        error.value = "Не удалось загрузить записи";
        items.value = [];
        total.value = 0;
        return;
      }
      items.value = data.items;
      total.value = data.total;
    } catch (err) {
      error.value = err instanceof Error ? err.message : "Неизвестная ошибка";
      items.value = [];
      total.value = 0;
    } finally {
      loading.value = false;
    }
  }

  async function createItem(payload: ItemPayload): Promise<Item | null> {
    saving.value = true;
    saveError.value = null;
    try {
      const { data, error: requestError } = await createItemApi({
        body: {
          title: payload.title,
          notes: payload.notes || null,
        },
      });
      if (requestError || !data) {
        saveError.value = detailFromError(requestError, "Не удалось создать запись");
        return null;
      }
      items.value = [data, ...items.value];
      total.value += 1;
      return data;
    } catch (err) {
      saveError.value = err instanceof Error ? err.message : "Неизвестная ошибка";
      return null;
    } finally {
      saving.value = false;
    }
  }

  async function updateItem(itemId: number, payload: ItemPayload): Promise<Item | null> {
    saving.value = true;
    saveError.value = null;
    try {
      const { data, error: requestError } = await updateItemApi({
        path: { item_id: itemId },
        body: {
          title: payload.title,
          notes: payload.notes || null,
        },
      });
      if (requestError || !data) {
        saveError.value = detailFromError(requestError, "Не удалось сохранить запись");
        return null;
      }
      items.value = items.value.map((item) => (item.id === itemId ? data : item));
      return data;
    } catch (err) {
      saveError.value = err instanceof Error ? err.message : "Неизвестная ошибка";
      return null;
    } finally {
      saving.value = false;
    }
  }

  async function deleteItem(itemId: number): Promise<boolean> {
    saving.value = true;
    saveError.value = null;
    try {
      const { error: requestError, response } = await deleteItemApi({
        path: { item_id: itemId },
      });
      if (requestError || (response && response.status >= 400)) {
        saveError.value = detailFromError(requestError, "Не удалось удалить запись");
        return false;
      }
      items.value = items.value.filter((item) => item.id !== itemId);
      total.value = Math.max(0, total.value - 1);
      return true;
    } catch (err) {
      saveError.value = err instanceof Error ? err.message : "Неизвестная ошибка";
      return false;
    } finally {
      saving.value = false;
    }
  }

  return {
    items,
    total,
    loading,
    error,
    saving,
    saveError,
    isEmpty,
    fetchItems,
    createItem,
    updateItem,
    deleteItem,
  };
});
