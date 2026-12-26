import { createPinia, setActivePinia } from "pinia";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { useAuthStore } from "./auth";

vi.mock("@/api", () => ({
  login: vi.fn(),
  authMe: vi.fn(),
  logout: vi.fn(),
}));

import { authMe, login as loginApi, logout as logoutApi } from "@/api";

describe("useAuthStore", () => {
  beforeEach(() => {
    setActivePinia(createPinia());
    localStorage.clear();
    vi.mocked(loginApi).mockReset();
    vi.mocked(authMe).mockReset();
    vi.mocked(logoutApi).mockReset();
  });

  it("logs in with password and stores token", async () => {
    vi.mocked(loginApi).mockResolvedValue({
      data: {
        access_token: "tok",
        token_type: "bearer",
        user: { id: 1, login: "admin", is_admin: true },
      },
      error: undefined,
      request: new Request("http://localhost/api/auth/login"),
      response: new Response(),
    } as Awaited<ReturnType<typeof loginApi>>);

    const store = useAuthStore();
    const ok = await store.login("admin", "admin");
    expect(ok).toBe(true);
    expect(store.token).toBe("tok");
    expect(store.user?.login).toBe("admin");
    expect(localStorage.getItem("template_auth_token")).toBe("tok");
  });

  it("clears session on logout", async () => {
    localStorage.setItem("template_auth_token", "tok");
    vi.mocked(logoutApi).mockResolvedValue({
      data: undefined,
      error: undefined,
      request: new Request("http://localhost/api/auth/logout"),
      response: new Response(null, { status: 204 }),
    } as Awaited<ReturnType<typeof logoutApi>>);

    const store = useAuthStore();
    store.setToken("tok");
    await store.logout();
    expect(store.token).toBeNull();
    expect(localStorage.getItem("template_auth_token")).toBeNull();
  });

  it("fetchMe clears token on 401", async () => {
    vi.mocked(authMe).mockResolvedValue({
      data: undefined,
      error: { detail: "Требуется авторизация" },
      request: new Request("http://localhost/api/auth/me"),
      response: new Response(null, { status: 401 }),
    } as Awaited<ReturnType<typeof authMe>>);

    const store = useAuthStore();
    store.setToken("bad");
    const ok = await store.fetchMe();
    expect(ok).toBe(false);
    expect(store.token).toBeNull();
  });
});
