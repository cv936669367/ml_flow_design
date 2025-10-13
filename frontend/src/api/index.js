// API统一导出文件
import flowApi from "./flowApi";
import fileStorageApi from "./fileStorageApi";

// 导出所有API
export { flowApi, fileStorageApi };

// 默认导出所有API的集合
export default {
  flow: flowApi,
  fileStorage: fileStorageApi,
};

// 便捷的API调用方法
export const api = {

  // 流程相关
  flow: flowApi,
  // 文件存储相关
  fileStorage: fileStorageApi,

};
