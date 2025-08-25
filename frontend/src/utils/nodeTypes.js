// 节点类型定义
export const NODE_CATEGORIES = {
  DATA_IMPORT: "data_import",
  DATA_PROCESS: "data_process",
  MODEL: "model",
  OPTIMIZE: "optimize",
  VISUALIZATION: "visualization",
};

// 数据导入节点
export const DATA_IMPORT_NODES = [
  {
    type: "csv_import",
    label: "CSV导入",
    icon: "Document",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    inputs: [],
    outputs: [{ name: "data", label: "DataFrame", type: "dataframe" }],
    config: {
      file_path: {
        type: "file",
        label: "文件路径",
        required: true,
        accept: ".csv",
      },
      delimiter: { type: "string", label: "分隔符", default: "," },
      encoding: { type: "string", label: "编码", default: "utf-8" },
    },
  },
  {
    type: "excel_import",
    label: "Excel导入",
    icon: "Document",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    inputs: [],
    outputs: [
      { name: "columnNames", label: "Array", type: "array" },
      { name: "columns", label: "Array", type: "array" },
      { name: "data", label: "DataFrame", type: "dataframe" },
    ],
    config: {
      file_path: {
        type: "file",
        label: "文件路径",
        required: true,
        accept: ".xlsx,.xls",
      },
      sheet_name: {
        type: "string",
        label: "工作表名",
        required: true,
        default: "Sheet1",
      },
      data_start_col: {
        type: "number",
        label: "数据起始列",
        required: true,
        default: 0,
      },
      data_start_row: {
        type: "number",
        label: "数据起始行",
        required: true,
        default: 3,
      },
      column_row: {
        type: "number",
        label: "标题行",
        required: true,
        default: 1,
      },
      column_name_row: { type: "number", label: "标题名称行", default: 2 },
    },
  },
  {
    type: "api_import",
    label: "API导入",
    icon: "Link",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    inputs: [],
    outputs: [{ name: "data", label: "DataFrame", type: "dataframe" }],
    config: {
      url: { type: "string", label: "API地址", required: true },
      method: {
        type: "select",
        label: "请求方法",
        options: ["GET", "POST"],
        default: "GET",
      },
      headers: { type: "object", label: "请求头" },
    },
  },
  {
    type: "db_import",
    label: "数据库导入",
    icon: "Coin",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    inputs: [],
    outputs: [{ name: "data", label: "DataFrame", type: "dataframe" }],
    config: {
      connection_string: {
        type: "string",
        label: "连接字符串",
        required: true,
      },
      query: { type: "textarea", label: "SQL查询", required: true },
    },
  },
];

// 数据处理节点
export const DATA_PROCESS_NODES = [
  {
    type: "data_completion",
    label: "数据补全",
    icon: "Tools",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    inputs: [{ name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [{ name: "data", label: "处理后数据", type: "dataframe" }],
    config: {
      method: {
        type: "select",
        label: "补全方法",
        options: ["mean", "median", "mode", "constant"],
        default: "mean",
      },
      columns: { type: "multiselect", label: "处理列" },
      fill_value: {
        type: "number",
        label: "填充值",
        default: 0,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
    },
  },
  {
    type: "data_cleaning",
    label: "数据清洗",
    icon: "Brush",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    inputs: [{ name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [{ name: "data", label: "清洗后数据", type: "dataframe" }],
    config: {
      remove_duplicates: {
        type: "boolean",
        label: "移除重复行",
        default: true,
      },
      remove_outliers: { type: "boolean", label: "移除异常值", default: false },
      outlier_method: {
        type: "select",
        label: "异常值检测方法",
        options: ["iqr", "zscore"],
        default: "iqr",
      },
    },
  },
  {
    type: "train_test_split",
    label: "训练测试分割",
    icon: "Operation",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    inputs: [{ name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [
      { name: "train_data", label: "训练数据", type: "dataframe" },
      { name: "test_data", label: "测试数据", type: "dataframe" },
    ],
    config: {
      target_column: { type: "select", label: "目标列", required: true },
      test_size: {
        type: "number",
        label: "测试集比例",
        default: 0.2,
        min: 0.1,
        max: 0.9,
      },
      random_state: { type: "number", label: "随机种子", default: 42 },
    },
  },
];

// 机器学习模型节点
export const MODEL_NODES = [
  {
    type: "pca",
    label: "PCA降维",
    icon: "Histogram",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    inputs: [{ name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [
      { name: "data", label: "降维数据", type: "dataframe" },
      { name: "model", label: "PCA模型", type: "model" },
    ],
    config: {
      n_components: {
        type: "number",
        label: "主成分数量",
        default: 2,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      whiten: { type: "boolean", label: "白化", default: false },
    },
  },
  {
    type: "pls",
    label: "PLS回归",
    icon: "TrendCharts",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    inputs: [{ name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [{ name: "model", label: "PLS模型", type: "model" }],
    config: {
      n_components: {
        type: "number",
        label: "成分数量",
        default: 2,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      target_column: { type: "select", label: "目标列", required: true },
    },
  },
  {
    type: "decision_tree",
    label: "决策树",
    icon: "Share",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    inputs: [{ name: "data", label: "训练数据", type: "dataframe" }],
    outputs: [{ name: "model", label: "决策树模型", type: "model" }],
    config: {
      target_column: { type: "select", label: "目标列", required: true },
      task_type: {
        type: "select",
        label: "任务类型",
        options: ["regression", "classification"],
        default: "regression",
      },
      max_depth: {
        type: "number",
        label: "最大深度",
        default: null,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      min_samples_split: {
        type: "number",
        label: "最小分割样本数",
        default: 2,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      random_state: { type: "number", label: "随机种子", default: 42 },
    },
  },
  {
    type: "random_forest",
    label: "随机森林",
    icon: "Grid",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    inputs: [{ name: "data", label: "训练数据", type: "dataframe" }],
    outputs: [{ name: "model", label: "随机森林模型", type: "model" }],
    config: {
      target_column: { type: "select", label: "目标列", required: true },
      task_type: {
        type: "select",
        label: "任务类型",
        options: ["regression", "classification"],
        default: "regression",
      },
      n_estimators: {
        type: "number",
        label: "树的数量",
        default: 100,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      max_depth: {
        type: "number",
        label: "最大深度",
        default: null,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      random_state: { type: "number", label: "随机种子", default: 42 },
    },
  },
  {
    type: "sarima",
    label: "SARIMA时序",
    icon: "DataLine",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    inputs: [{ name: "data", label: "时序数据", type: "dataframe" }],
    outputs: [{ name: "model", label: "SARIMA模型", type: "model" }],
    config: {
      target_column: { type: "select", label: "目标列", required: true },
      order: { type: "string", label: "ARIMA阶数(p,d,q)", default: "(1,1,1)" },
      seasonal_order: {
        type: "string",
        label: "季节阶数(P,D,Q,s)",
        default: "(1,1,1,12)",
      },
    },
  },
];

// 优化算法节点
export const OPTIMIZE_NODES = [
  {
    type: "differential_evolution",
    label: "差分进化",
    icon: "Promotion",
    category: NODE_CATEGORIES.OPTIMIZE,
    color: "#fa8c16",
    inputs: [{ name: "model", label: "预测模型", type: "model" }],
    outputs: [
      { name: "result", label: "优化结果", type: "optimization_result" },
    ],
    config: {
      bounds: { type: "array", label: "变量边界", required: true },
      objective_function: {
        type: "select",
        label: "目标函数",
        options: ["minimize", "maximize"],
        default: "minimize",
      },
      maxiter: { type: "number", label: "最大迭代次数", default: 1000, min: 1 },
      popsize: { type: "number", label: "种群大小", default: 15, min: 3 },
      constraints: { type: "array", label: "约束条件" },
    },
  },
  {
    type: "slsqp",
    label: "SLSQP优化",
    icon: "Aim",
    category: NODE_CATEGORIES.OPTIMIZE,
    color: "#fa8c16",
    inputs: [{ name: "model", label: "预测模型", type: "model" }],
    outputs: [
      { name: "result", label: "优化结果", type: "optimization_result" },
    ],
    config: {
      initial_guess: { type: "array", label: "初始猜测值", required: true },
      bounds: { type: "array", label: "变量边界", required: true },
      constraints: { type: "array", label: "约束条件" },
      maxiter: { type: "number", label: "最大迭代次数", default: 100 },
    },
  },
];

// 数据可视化节点
export const VISUALIZATION_NODES = [
  {
    type: "table_view",
    label: "表格展示",
    icon: "Grid",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    inputs: [{ name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [],
    config: {
      max_rows: { type: "number", label: "最大显示行数", default: 100 },
      columns: { type: "multiselect", label: "显示列" },
    },
  },
  {
    type: "chart_view",
    label: "图表展示",
    icon: "DataAnalysis",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    inputs: [{ name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [],
    config: {
      chart_type: {
        type: "select",
        label: "图表类型",
        options: ["line", "bar", "scatter", "histogram"],
        default: "line",
      },
      x_column: { type: "select", label: "X轴列" },
      y_column: { type: "select", label: "Y轴列" },
      title: { type: "string", label: "图表标题" },
    },
  },
];

// 所有节点类型
export const ALL_NODES = [
  ...DATA_IMPORT_NODES,
  ...DATA_PROCESS_NODES,
  ...MODEL_NODES,
  ...OPTIMIZE_NODES,
  ...VISUALIZATION_NODES,
];

// 根据类型获取节点定义
export function getNodeDefinition(nodeType) {
  return ALL_NODES.find((node) => node.type === nodeType);
}

// 根据分类获取节点
export function getNodesByCategory(category) {
  return ALL_NODES.filter((node) => node.category === category);
}

// 生成唯一ID
export function generateNodeId() {
  return "node_" + Date.now() + "_" + Math.random().toString(36).substr(2, 9);
}
