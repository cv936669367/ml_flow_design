/*
 * @Author: H_x
 * @Date: 2025-05-05 13:16:50
 * @LastEditTime: 2025-09-30 15:34:17
 * @LastEditors: H_x
 * @Description: 
 * @FilePath: /ai_flow_design/frontend/vite.config.js
 */
/*
 * @Author: H_x
 * @Date: 2025-05-05 13:16:50
 * @LastEditTime: 2025-05-09 00:21:16
 * @LastEditors: H_x
 * @Description: 
 * @FilePath: /auto_assist_platform/frontend/vite.config.js
 */
import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'


// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd())
  console.log(`当前环境: ${mode}`)
  console.log(`API 代理目标: ${env.VITE_API_BASE_URL}`) // 检查输出

  return {
    base: './',
    plugins: [vue()],
    resolve: {
      alias: {
        '@': path.resolve(__dirname, './src')
      }
    },
    server: {
      host: '0.0.0.0', // 监听所有地址
      port: 3000, // 可选：指定端口
      open: true, // 可选：自动打开浏览器
      proxy: {
        '/api': {
          target: env.VITE_API_BASE_URL,
          changeOrigin: true,
          rewrite: (path) => path,
        },
        '/minio': {
          target: env.VITE_API_MINIO_URL,
          changeOrigin: true,
          rewrite: (path) => path,
        },
      },
    },
  }
})