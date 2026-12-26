import { createSSRApp } from "vue";
import App from "./App.vue";
import {createPinia} from 'pinia'
const pinia = createPinia()
//@ts-ignore
import {useTowxml} from "@/wxcomponents/towxml/index.js"

export function createApp() {
  const app = createSSRApp(App);
  app.config.globalProperties.$towxml = useTowxml
  app.use(pinia)
  return {
    app,
  };
}
