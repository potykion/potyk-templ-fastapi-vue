import { defineStore } from "pinia";
import { computed, ref } from "vue";
import type { AuthUser } from "@/api";
import { authMe, login as loginApi, logout as logoutApi } from "@/api";

const TOKEN_KEY = "template_auth_token";

function readStoredToken(): string | null {
  try {
    return localStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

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

export const useAuthStore = defineStore("auth", () => {
  const token = ref<string | null>(readStoredToken());
  const user = ref<AuthUser | null>(null);
  const loading = ref(false);
  const error = ref<string | null>(null);

  const isAuthenticated = computed(() => Boolean(token.value));
  const isAdmin = computed(() => Boolean(user.value?.is_admin));

  function setToken(value: string | null): void {
    token.value = value;
    try {
      if (value) {
        localStorage.setItem(TOKEN_KEY, value);
      } else {
        localStorage.removeItem(TOKEN_KEY);
      }
    } catch {
      // private mode / disabled storage
    }
  }

  async function login(loginName: string, password: string): Promise<boolean> {
    loading.value = true;
    error.value = null;
    try {
      const { data, error: requestError } = await loginApi({
        body: { login: loginName, password },
      });
      if (requestError || !data) {
        error.value = detailFromError(requestError, "Неверный логин или пароль");
        return false;
      }
      setToken(data.access_token);
      user.value = data.user;
      return true;
    } catch (err) {
      error.value = err instanceof Error ? err.message : "Ошибка входа";
      return false;
    } finally {
      loading.value = false;
    }
  }

  async function fetchMe(): Promise<boolean> {
    if (!token.value) {
      user.value = null;
      return false;
    }
    try {
      const { data, error: requestError, response } = await authMe();
      if (response?.status === 401) {
        setToken(null);
        user.value = null;
        return false;
      }
      if (requestError || !data) {
        return false;
      }
      user.value = data;
      return true;
    } catch {
      return false;
    }
  }

  async function logout(): Promise<void> {
    const current = token.value;
    if (current) {
      try {
        await logoutApi();
      } catch {
        // ignore network errors on logout
      }
    }
    setToken(null);
    user.value = null;
  }

  return {
    token,
    user,
    loading,
    error,
    isAuthenticated,
    isAdmin,
    login,
    fetchMe,
    logout,
    setToken,
  };
});
