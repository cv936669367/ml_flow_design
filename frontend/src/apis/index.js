// API统一导出文件
import dataApi from './dataApi';
import flowApi from './flowApi';
import modelApi from './modelApi';
import optimizeApi from './optimizeApi';
import visualizationApi from './visualizationApi';

// 导出所有API
export {
  dataApi,
  flowApi,
  modelApi,
  optimizeApi,
  visualizationApi
};

// 默认导出所有API的集合
export default {
  data: dataApi,
  flow: flowApi,
  model: modelApi,
  optimize: optimizeApi,
  visualization: visualizationApi
};

// 便捷的API调用方法
export const api = {
  // 数据相关
  data: dataApi,
  
  // 流程相关
  flow: flowApi,
  
  // 模型相关
  model: modelApi,
  
  // 优化相关
  optimize: optimizeApi,
  
  // 可视化相关
  visualization: visualizationApi
};