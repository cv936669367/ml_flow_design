import request from "@/utils/request";

// 模型相关API
export const modelApi = {
  // PCA模型
  pca: {
    // 训练PCA模型
    train(dataId, options = {}) {
      return request({
        method: "POST",
        url: "/api/models/pca/train",
        data: {
          data_id: dataId,
          n_components: options.n_components,
          feature_columns: options.feature_columns || [],
        },
      });
    },

    // 应用PCA变换
    transform(modelId, dataId) {
      return request({
        method: "POST",
        url: "/api/models/pca/transform",
        data: {
          model_id: modelId,
          data_id: dataId,
        },
      });
    },
  },

  // PLS模型
  pls: {
    // 训练PLS模型
    train(dataId, targetColumn, options = {}) {
      return request({
        method: "POST",
        url: "/api/models/pls/train",
        data: {
          data_id: dataId,
          target_column: targetColumn,
          n_components: options.n_components || 2,
          feature_columns: options.feature_columns || [],
        },
      });
    },

    // PLS预测
    predict(modelId, dataId) {
      return request({
        method: "POST",
        url: "/api/models/pls/predict",
        data: {
          model_id: modelId,
          data_id: dataId,
        },
      });
    },
  },

  // 决策树模型
  decisionTree: {
    // 训练决策树
    train(dataId, targetColumn, options = {}) {
      return request({
        method: "POST",
        url: "/api/models/decision_tree/train",
        data: {
          data_id: dataId,
          target_column: targetColumn,
          feature_columns: options.feature_columns || [],
          max_depth: options.max_depth,
          min_samples_split: options.min_samples_split || 2,
          min_samples_leaf: options.min_samples_leaf || 1,
          criterion: options.criterion || "gini",
          random_state: options.random_state || 42,
        },
      });
    },

    // 决策树预测
    predict(modelId, dataId) {
      return request({
        method: "POST",
        url: "/api/models/decision_tree/predict",
        data: {
          model_id: modelId,
          data_id: dataId,
        },
      });
    },
  },

  // 随机森林模型
  randomForest: {
    // 训练随机森林
    train(dataId, targetColumn, options = {}) {
      return request({
        method: "POST",
        url: "/api/models/random_forest/train",
        data: {
          data_id: dataId,
          target_column: targetColumn,
          feature_columns: options.feature_columns || [],
          n_estimators: options.n_estimators || 100,
          max_depth: options.max_depth,
          min_samples_split: options.min_samples_split || 2,
          min_samples_leaf: options.min_samples_leaf || 1,
          criterion: options.criterion || "gini",
          random_state: options.random_state || 42,
        },
      });
    },

    // 随机森林预测
    predict(modelId, dataId) {
      return request({
        method: "POST",
        url: "/api/models/random_forest/predict",
        data: {
          model_id: modelId,
          data_id: dataId,
        },
      });
    },
  },

  // SARIMA时序模型
  sarima: {
    // 训练SARIMA模型
    train(dataId, targetColumn, options = {}) {
      return request({
        method: "POST",
        url: "/api/models/sarima/train",
        data: {
          data_id: dataId,
          target_column: targetColumn,
          order: options.order || "(1,1,1)",
          seasonal_order: options.seasonal_order || "(1,1,1,12)",
        },
      });
    },

    // SARIMA预测
    predict(modelId, steps = 10) {
      return request({
        method: "POST",
        url: "/api/models/sarima/predict",
        data: {
          model_id: modelId,
          steps,
        },
      });
    },
  },

  // 通用模型操作

  // 获取模型信息
  getModelInfo(modelId) {
    return request({
      method: "GET",
      url: `/api/models/info/${modelId}`,
    });
  },

  // 列出所有模型
  listModels(modelType = null) {
    return request({
      method: "GET",
      url: "/api/models/list",
      params: modelType ? { type: modelType } : {},
    });
  },

  // 删除模型
  deleteModel(modelId) {
    return request({
      method: "DELETE",
      url: `/api/models/delete/${modelId}`,
    });
  },

  // 保存模型
  saveModel(modelId, name, description = "") {
    return request({
      method: "POST",
      url: `/api/models/save/${modelId}`,
      data: {
        name,
        description,
      },
    });
  },

  // 加载模型
  loadModel(modelId) {
    return request({
      method: "GET",
      url: `/api/models/load/${modelId}`,
    });
  },

  // 模型评估
  evaluateModel(modelId, testDataId, metrics = []) {
    return request({
      method: "POST",
      url: `/api/models/evaluate/${modelId}`,
      data: {
        test_data_id: testDataId,
        metrics,
      },
    });
  },

  // 模型比较
  compareModels(modelIds, testDataId) {
    return request({
      method: "POST",
      url: "/api/models/compare",
      data: {
        model_ids: modelIds,
        test_data_id: testDataId,
      },
    });
  },
};

export default modelApi;
