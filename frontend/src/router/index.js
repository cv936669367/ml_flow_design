/*
 * @Author: H_x
 * @Date: 2025-09-21 09:11:04
 * @LastEditTime: 2025-09-21 10:21:10
 * @LastEditors: H_x
 * @Description: 
 * @FilePath: /ai_flow_design/frontend/src/router/index.js
 */
import { createRouter, createWebHistory } from "vue-router";
import FlowDesigner from "@/views/FlowDesigner.vue";
import SvgIconLibraryPage from "@/views/SvgIconLibraryPage.vue";

const routes = [
  {
    path: "/",
    name: "FlowDesigner",
    component: FlowDesigner,
  },
  {
    path: "/svg-icons",
    name: "SvgIconLibrary",
    component: SvgIconLibraryPage,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
