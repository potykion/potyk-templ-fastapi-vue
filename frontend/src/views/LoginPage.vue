<script setup lang="ts">
import Button from "primevue/button";
import InputText from "primevue/inputtext";
import Password from "primevue/password";
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();
const route = useRoute();

const loginName = ref("");
const password = ref("");

async function onPasswordSubmit(): Promise<void> {
  const ok = await auth.login(loginName.value.trim(), password.value);
  if (!ok) {
    return;
  }
  const redirect = typeof route.query.redirect === "string" ? route.query.redirect : "/";
  await router.replace(redirect || "/");
}
</script>

<template>
  <div class="login-page">
    <form class="login-card" @submit.prevent="onPasswordSubmit">
      <div class="login-brand">potyk-templ</div>
      <p class="login-subtitle">Локальный вход</p>

      <label class="field">
        <span>Логин</span>
        <InputText
          v-model="loginName"
          autocomplete="username"
          class="w-full"
          :disabled="auth.loading"
        />
      </label>

      <label class="field">
        <span>Пароль</span>
        <Password
          v-model="password"
          autocomplete="current-password"
          class="w-full"
          input-class="w-full"
          :feedback="false"
          toggle-mask
          :disabled="auth.loading"
        />
      </label>

      <p v-if="auth.error" class="login-error">{{ auth.error }}</p>

      <Button
        type="submit"
        label="Войти"
        class="login-submit"
        :loading="auth.loading"
        :disabled="!loginName.trim() || !password"
      />
    </form>
  </div>
</template>

<style scoped>
.login-page {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 1.5rem;
}

.login-card {
  width: min(100%, 22rem);
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  padding: 1.75rem 1.5rem;
  border: 1px solid #e2e8f0;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06);
}

.login-brand {
  font-weight: 700;
  font-size: 1.35rem;
  letter-spacing: 0.02em;
}

.login-subtitle {
  margin: -0.35rem 0 0.35rem;
  color: #64748b;
  font-size: 0.95rem;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
  font-size: 0.9rem;
  color: #334155;
}

.w-full {
  width: 100%;
}

.login-error {
  margin: 0;
  color: #b91c1c;
  font-size: 0.9rem;
}

.login-submit {
  margin-top: 0.25rem;
}
</style>
