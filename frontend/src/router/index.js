import { createRouter, createWebHistory } from "vue-router";
import FlowDesigner from "@/views/FlowDesigner.vue";

const routes = [
  {
    path: "/",
    name: "FlowDesigner",
    component: FlowDesigner,
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
