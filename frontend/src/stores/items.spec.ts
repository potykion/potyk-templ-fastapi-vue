import { createPinia, setActivePinia } from "pinia";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { useItemsStore } from "./items";

vi.mock("@/api", () => ({
  listItems: vi.fn(),
  createItem: vi.fn(),
  updateItem: vi.fn(),
  deleteItem: vi.fn(),
}));

import {
  createItem as createItemApi,
  deleteItem as deleteItemApi,
  listItems,
  updateItem as updateItemApi,
} from "@/api";

describe("useItemsStore", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    vi.mocked(listItems).mockReset();
    vi.mocked(createItemApi).mockReset();
    vi.mocked(updateItemApi).mockReset();
    vi.mocked(deleteItemApi).mockReset();
  });

  it("loads items", async () => {
    vi.mocked(listItems).mockResolvedValue({
      data: {
        items: [{ id: 1, title: "Первая", notes: null, created_at: "2026-12-26T00:00:00+00:00" }],
        total: 1,
      },
      error: undefined,
      request: new Request("http://localhost/api/items"),
      response: new Response(),
    } as Awaited<ReturnType<typeof listItems>>);

    const store = useItemsStore();
    await store.fetchItems();

    expect(store.total).toBe(1);
    expect(store.items[0]?.title).toBe("Первая");
    expect(store.error).toBeNull();
  });

  it("stores error when request fails", async () => {
    vi.mocked(listItems).mockResolvedValue({
      data: undefined,
      error: { detail: "nope" },
      request: new Request("http://localhost/api/items"),
      response: new Response(null, { status: 500 }),
    } as Awaited<ReturnType<typeof listItems>>);

    const store = useItemsStore();
    await store.fetchItems();

    expect(store.items).toEqual([]);
    expect(store.error).toBe("Не удалось загрузить записи");
  });
});
