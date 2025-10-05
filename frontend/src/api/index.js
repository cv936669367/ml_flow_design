// API统一导出文件
import flowApi from "./flowApi";

// 导出所有API
export { flowApi };

// 默认导出所有API的集合
export default {
  flow: flowApi,
};

// 便捷的API调用方法
export const api = {

  // 流程相关
  flow: flowApi,

};
