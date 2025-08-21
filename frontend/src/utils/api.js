import axios from "axios";
import { ElMessage } from "element-plus";

// 创建axios实例
const api = axios.create({
  baseURL: "/api",
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    // 可以在这里添加token等认证信息
    return config;
  },
  (error) => {
    return Promise.reject(error);
  },
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    const message =
      error.response?.data?.message || error.message || "请求失败";
    ElMessage.error(message);
    return Promise.reject(error);
  },
);

// API接口定义
export const dataAPI = {
  // 数据导入
  importCSV: (data) => api.post("/data/import/csv", data),
  importExcel: (data) => api.post("/data/import/excel", data),
  importAPI: (data) => api.post("/data/import/api", data),
  importDB: (data) => api.post("/data/import/db", data),

  // 数据处理
  dataCompletion: (data) => api.post("/data/process/completion", data),
  dataCleaning: (data) => api.post("/data/process/cleaning", data),
  trainTestSplit: (data) => api.post("/data/process/split", data),

  // 获取数据预览
  getDataPreview: (dataId) => api.get(`/data/preview/${dataId}`),
  getDataInfo: (dataId) => api.get(`/data/info/${dataId}`),
};

export const modelAPI = {
  // 模型训练
  trainRandomForest: (data) => api.post("/model/train/random_forest", data),
  trainDecisionTree: (data) => api.post("/model/train/decision_tree", data),
  applyPCA: (data) => api.post("/model/apply/pca", data),
  applyPLS: (data) => api.post("/model/apply/pls", data),
  trainSARIMA: (data) => api.post("/model/train/sarima", data),

  // 模型管理
  saveModel: (data) => api.post("/model/save", data),
  loadModel: (modelName) => api.get(`/model/load/${modelName}`),
  listModels: () => api.get("/model/list"),

  // 模型预测
  predict: (data) => api.post("/model/predict", data),
};

export const optimizeAPI = {
  // 优化算法
  differentialEvolution: (data) =>
    api.post("/optimize/differential_evolution", data),
  slsqpOptimize: (data) => api.post("/optimize/slsqp", data),

  // 获取优化结果
  getOptimizationResult: (resultId) => api.get(`/optimize/result/${resultId}`),
};

export const visualizationAPI = {
  // 数据可视化
  generateChart: (data) => api.post("/visualization/chart", data),
  generateTable: (data) => api.post("/visualization/table", data),
};

export const flowAPI = {
  // 流程执行
  executeFlow: (data) => api.post("/flow/execute", data),
  validateFlow: (data) => api.post("/flow/validate", data),

  // 流程管理
  saveFlow: (data) => api.post("/flow/save", data),
  loadFlow: (flowId) => api.get(`/flow/load/${flowId}`),
  listFlows: () => api.get("/flow/list"),
};

export default api;
