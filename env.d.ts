/// <reference types="vite/client" />
declare module "*.vue" {
  import type { DefineComponent } from "vue";
  const component: DefineComponent<{}, {}, any>;
  export default component;
}

// Добавь этот блок ниже:
interface ImportMetaEnv {
  readonly VITE_API_IP: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}