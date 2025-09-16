/*
 * @Author: H_x
 * @Date: 2025-08-18 16:28:27
 * @LastEditTime: 2025-09-16 20:24:44
 * @LastEditors: H_x
 * @Description: 
 * @FilePath: /ai_flow_design/frontend/src/main.js
 */
import { createApp } from "vue";
import { createPinia } from "pinia";
import ElementPlus from "element-plus";
import "element-plus/dist/index.css";
import * as ElementPlusIconsVue from "@element-plus/icons-vue";
import 'element-plus/theme-chalk/dark/css-vars.css'
import App from "./App.vue";
import router from "./router";

const app = createApp(App);
const pinia = createPinia();

// 注册所有图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component);
}

app.use(pinia);
app.use(router);
app.use(ElementPlus);

app.mount("#app");
