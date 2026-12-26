import Aura from "@primeuix/themes/aura";
import { createPinia } from "pinia";
import PrimeVue from "primevue/config";
import ConfirmationService from "primevue/confirmationservice";
import ToastService from "primevue/toastservice";
import { createApp } from "vue";
import App from "./App.vue";
import { client } from "./api/client.gen";
import router from "./router";
import "primeicons/primeicons.css";
import "./style.css";

const TOKEN_KEY = "template_auth_token";

document.title = import.meta.env.DEV ? "[локалка] Potyk Template" : "Potyk Template";

client.setConfig({
  baseUrl: "",
  auth: () => {
    try {
      return localStorage.getItem(TOKEN_KEY) ?? undefined;
    } catch {
      return undefined;
    }
  },
});

const app = createApp(App);

app.use(createPinia());
app.use(router);
app.use(PrimeVue, {
  theme: {
    preset: Aura,
    options: {
      darkModeSelector: false,
    },
  },
});
app.use(ConfirmationService);
app.use(ToastService);

app.mount("#app");
