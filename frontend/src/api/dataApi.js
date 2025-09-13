import request, { upload } from "@/utils/request";

// 数据导入相关API
export const dataApi = {
  // CSV导入
  importCSV(file, options = {}) {
    const formData = new FormData();
    formData.append("file", file);

    // 添加可选参数
    if (options.encoding) formData.append("encoding", options.encoding);
    if (options.separator) formData.append("separator", options.separator);
    if (options.header_row !== undefined)
      formData.append("header_row", options.header_row);

    return upload("/api/data/import/csv", formData);
  },

  // Excel导入
  importExcel(file, options = {}) {
    const formData = new FormData();
    formData.append("file", file);

    // 添加可选参数
    if (options.sheet_name) formData.append("sheet_name", options.sheet_name);
    if (options.header_row !== undefined)
      formData.append("header_row", options.header_row);

    return upload("/api/data/import/excel", formData);
  },

  // API导入
  importFromAPI(apiConfig) {
    return request({
      method: "POST",
      url: "/api/data/import/api",
      data: apiConfig,
    });
  },

  // 数据库导入
  importFromDatabase(dbConfig) {
    return request({
      method: "POST",
      url: "/api/data/import/database",
      data: dbConfig,
    });
  },

  // 数据处理相关API

  // 数据补全
  dataCompletion(dataId, options = {}) {
    return request({
      method: "POST",
      url: "/api/data/process/completion",
      data: {
        data_id: dataId,
        method: options.method || "mean",
        columns: options.columns || [],
      },
    });
  },

  // 数据清洗
  dataCleaning(dataId, operations = []) {
    return request({
      method: "POST",
      url: "/api/data/process/cleaning",
      data: {
        data_id: dataId,
        operations,
      },
    });
  },

  // 训练测试集分割
  trainTestSplit(dataId, options = {}) {
    return request({
      method: "POST",
      url: "/api/data/process/split",
      data: {
        data_id: dataId,
        target_column: options.target_column,
        test_size: options.test_size || 0.2,
        random_state: options.random_state || 42,
        stratify: options.stratify || false,
      },
    });
  },

  // 数据查询相关API

  // 获取数据信息
  getDataInfo(dataId) {
    return request({
      method: "GET",
      url: `/api/data/info/${dataId}`,
    });
  },

  // 获取数据预览
  getDataPreview(dataId, rows = 10) {
    return request({
      method: "GET",
      url: `/api/data/preview/${dataId}`,
      params: { rows },
    });
  },

  // 列出所有数据集
  listDatasets() {
    return request({
      method: "GET",
      url: "/api/data/list",
    });
  },

  // 删除数据集
  deleteDataset(dataId) {
    return request({
      method: "DELETE",
      url: `/api/data/delete/${dataId}`,
    });
  },
};

export default dataApi;
