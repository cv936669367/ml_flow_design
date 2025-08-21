<template>
  <div id="app">
    <router-view />
  </div>
</template>

<script setup>
// 主应用组件，使用路由视图
</script>

<style>
#app {
  height: 100vh;
  width: 100vw;
  overflow: hidden;
}

/* 全局样式重置 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family:
    -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu,
    Cantarell, sans-serif;
  background-color: #1a1a1a;
  color: #ffffff;
}

/* 自定义滚动条 - 黑色主题 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #2a2a2a;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb {
  background: #4a4a4a;
  border-radius: 4px;
  border: 1px solid #3a3a3a;
}

::-webkit-scrollbar-thumb:hover {
  background: #5a5a5a;
}

/* Element Plus 黑色主题覆盖 */
:root {
  --el-bg-color: #2a2a2a;
  --el-bg-color-page: #1a1a1a;
  --el-text-color-primary: #ffffff;
  --el-text-color-regular: #cccccc;
  --el-text-color-secondary: #999999;
  --el-border-color: #404040;
  --el-border-color-light: #333333;
  --el-fill-color-blank: #2a2a2a;
  --el-fill-color: #333333;
  --el-fill-color-light: #3a3a3a;
}
</style>
