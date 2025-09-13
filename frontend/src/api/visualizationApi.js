import request from "@/utils/request";

// 可视化相关API
export const visualizationApi = {
  // 基础图表
  charts: {
    // 生成折线图
    lineChart(dataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/line_chart",
        data: {
          data_id: dataId,
          x_column: options.x_column,
          y_columns: options.y_columns || [],
          title: options.title || "",
          x_label: options.x_label || "",
          y_label: options.y_label || "",
          width: options.width || 800,
          height: options.height || 600,
          style: options.style || "default",
        },
      });
    },

    // 生成柱状图
    barChart(dataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/bar_chart",
        data: {
          data_id: dataId,
          x_column: options.x_column,
          y_column: options.y_column,
          title: options.title || "",
          x_label: options.x_label || "",
          y_label: options.y_label || "",
          orientation: options.orientation || "vertical",
          width: options.width || 800,
          height: options.height || 600,
          color_scheme: options.color_scheme || "default",
        },
      });
    },

    // 生成散点图
    scatterPlot(dataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/scatter_plot",
        data: {
          data_id: dataId,
          x_column: options.x_column,
          y_column: options.y_column,
          color_column: options.color_column,
          size_column: options.size_column,
          title: options.title || "",
          x_label: options.x_label || "",
          y_label: options.y_label || "",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },

    // 生成直方图
    histogram(dataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/histogram",
        data: {
          data_id: dataId,
          column: options.column,
          bins: options.bins || 30,
          title: options.title || "",
          x_label: options.x_label || "",
          y_label: options.y_label || "Frequency",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },

    // 生成箱线图
    boxPlot(dataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/box_plot",
        data: {
          data_id: dataId,
          columns: options.columns || [],
          group_by: options.group_by,
          title: options.title || "",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },

    // 生成饼图
    pieChart(dataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/pie_chart",
        data: {
          data_id: dataId,
          value_column: options.value_column,
          label_column: options.label_column,
          title: options.title || "",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },
  },

  // 统计图表
  statistics: {
    // 相关性热力图
    correlationHeatmap(dataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/correlation_heatmap",
        data: {
          data_id: dataId,
          columns: options.columns || [],
          method: options.method || "pearson",
          title: options.title || "Correlation Heatmap",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },

    // 分布图
    distributionPlot(dataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/distribution_plot",
        data: {
          data_id: dataId,
          column: options.column,
          plot_type: options.plot_type || "histogram",
          kde: options.kde || false,
          title: options.title || "",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },

    // QQ图
    qqPlot(dataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/qq_plot",
        data: {
          data_id: dataId,
          column: options.column,
          distribution: options.distribution || "norm",
          title: options.title || "",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },
  },

  // 机器学习可视化
  ml: {
    // 特征重要性图
    featureImportance(modelId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/feature_importance",
        data: {
          model_id: modelId,
          top_n: options.top_n || 20,
          title: options.title || "Feature Importance",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },

    // 学习曲线
    learningCurve(modelId, dataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/learning_curve",
        data: {
          model_id: modelId,
          data_id: dataId,
          cv: options.cv || 5,
          train_sizes: options.train_sizes || [0.1, 0.3, 0.5, 0.7, 0.9],
          title: options.title || "Learning Curve",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },

    // 混淆矩阵
    confusionMatrix(modelId, testDataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/confusion_matrix",
        data: {
          model_id: modelId,
          test_data_id: testDataId,
          normalize: options.normalize || false,
          title: options.title || "Confusion Matrix",
          width: options.width || 600,
          height: options.height || 600,
        },
      });
    },

    // ROC曲线
    rocCurve(modelId, testDataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/roc_curve",
        data: {
          model_id: modelId,
          test_data_id: testDataId,
          title: options.title || "ROC Curve",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },

    // 残差图
    residualPlot(modelId, testDataId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/residual_plot",
        data: {
          model_id: modelId,
          test_data_id: testDataId,
          title: options.title || "Residual Plot",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },
  },

  // 优化可视化
  optimization: {
    // 优化过程图
    optimizationProgress(optimizationId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/optimization_progress",
        data: {
          optimization_id: optimizationId,
          title: options.title || "Optimization Progress",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },

    // 参数空间图
    parameterSpace(optimizationId, options = {}) {
      return request({
        method: "POST",
        url: "/visualization/parameter_space",
        data: {
          optimization_id: optimizationId,
          x_param: options.x_param,
          y_param: options.y_param,
          title: options.title || "Parameter Space",
          width: options.width || 800,
          height: options.height || 600,
        },
      });
    },
  },

  // 通用操作

  // 获取图表
  getChart(chartId) {
    return request({
      method: "GET",
      url: `/visualization/chart/${chartId}`,
    });
  },

  // 列出所有图表
  listCharts(dataId = null) {
    return request({
      method: "GET",
      url: "/visualization/list",
      params: dataId ? { data_id: dataId } : {},
    });
  },

  // 删除图表
  deleteChart(chartId) {
    return request({
      method: "DELETE",
      url: `/visualization/delete/${chartId}`,
    });
  },

  // 保存图表
  saveChart(chartId, name, description = "") {
    return request({
      method: "POST",
      url: `/visualization/save/${chartId}`,
      data: {
        name,
        description,
      },
    });
  },

  // 导出图表
  exportChart(chartId, format = "png") {
    return request({
      method: "GET",
      url: `/visualization/export/${chartId}`,
      params: { format },
      responseType: "blob",
    });
  },
};

export default visualizationApi;
