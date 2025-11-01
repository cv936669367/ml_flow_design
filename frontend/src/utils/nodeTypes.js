/*
 * @Author: H_x
 * @Date: 2025-09-03 13:14:44
 * @LastEditTime: 2025-11-01 21:04:51
 * @LastEditors: H_x
 * @Description: 
 * @FilePath: /ai_flow_design/frontend/src/utils/nodeTypes.js
 */
// 节点类型定义
export const NODE_CATEGORIES = {
  DATA_IMPORT: "data_import",
  DATA_PROCESS: "data_process",
  MODEL: "model",
  DEEP_LEARNING: "deep_learning",
  OPTIMIZE: "optimize",
  VISUALIZATION: "visualization",
  PREDICTION: "prediction",
  LOADING: "loading",
  SAVING: "saving",
  EVALUATION: "evaluation",
};

// 分类配置信息
export const CATEGORY_CONFIG = {
  [NODE_CATEGORIES.DATA_IMPORT]: {
    label: "数据导入",
    icon: "📥",
    nodeIcon: "📄",
    expanded: true
  },
  [NODE_CATEGORIES.DATA_PROCESS]: {
    label: "数据处理",
    icon: "🔧",
    nodeIcon: "🔧",
    expanded: true
  },
  [NODE_CATEGORIES.MODEL]: {
    label: "传统模型",
    icon: "🧠",
    nodeIcon: "🧠",
    expanded: true
  },
  [NODE_CATEGORIES.DEEP_LEARNING]: {
    label: "深度学习模型",
    icon: "🤖",
    nodeIcon: "🤖",
    expanded: true
  },
  [NODE_CATEGORIES.OPTIMIZE]: {
    label: "优化算法",
    icon: "⚡",
    nodeIcon: "⚡",
    expanded: true
  },
  [NODE_CATEGORIES.VISUALIZATION]: {
    label: "数据可视化",
    icon: "📊",
    nodeIcon: "📊",
    expanded: true
  },
  [NODE_CATEGORIES.PREDICTION]: {
    label: "预测",
    icon: "🔮",
    nodeIcon: "🔮",
    expanded: true
  },
  [NODE_CATEGORIES.LOADING]: {
    label: "加载",
    icon: "📂",
    nodeIcon: "📂",
    expanded: true
  },
  [NODE_CATEGORIES.EVALUATION]: {
    label: "评估",
    icon: "📈",
    nodeIcon: "📈",
    expanded: true
  },
  [NODE_CATEGORIES.SAVING]: {
    label: "保存",
    icon: "💾",
    nodeIcon: "💾",
    expanded: true
  }
};

// 数据导入节点
export const DATA_IMPORT_NODES = [
  {
    type: "csv_import",
    label: "CSV导入",
    icon: "Document",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    description: "导入CSV格式数据文件",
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
    description: "导入Excel格式数据文件",
    inputs: [],
    outputs: [
      { name: "columnNames", label: "Array", type: "array" },
      { name: "columns", label: "Array", type: "array" },
      { name: "data", label: "DataFrame", type: "dataframe" },
    ],
    config: {
      bucket: {
        type: "string",
        label: "存储桶",
        required: true,
        show: false,
      },
      object_name: {
        type: "string",
        label: "对象名称",
        required: true,
        show: false,
      },
      file_name: {
        type: "file",
        label: "文件",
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
        type: "excelSelectColRow",
        label: "数据起始列",
        required: true,
        default: 2,
        min: 1,
        description: "数据起始列索引，从1开始",
        selectionType: "column",
      },
      time_col: {
        type: "excelSelectColRow",
        label: "时间列",
        required: false,
        min: 0,
        description: "0表示不设置;如若设置要大于等于数据起始列",
        selectionType: "column",
      },
      data_start_row: {
        type: "excelSelectColRow",
        label: "数据起始行",
        required: true,
        default: 3,
        min: 1,
        description: "数据起始行索引，从1开始",
        selectionType: "row",
      },
      column_row: {
        type: "excelSelectColRow",
        label: "标题行",
        required: true,
        default: 1,
        min: 1,
        description: "标题行索引，从1开始",
        selectionType: "row",
      },
      column_name_row: {
        type: "excelSelectColRow",
        label: "标题名称行",
        default: 2,
        min: 1,
        description: "标题名称行索引，从1开始",
        selectionType: "row",
      },
    },
  },
  {
    type: "api_import",
    label: "API导入",
    icon: "Link",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    description: "从API接口获取数据",
    inputs: [],
    outputs: [
      { name: "data", label: "DataFrame", type: "dataframe" },
      { name: "body", label: "响应体", type: "object" },
      { name: "headers", label: "响应头", type: "object" },
      { name: "statusCode", label: "状态码", type: "number" },
    ],
    config: {
      url: {
        type: "string",
        label: "API地址",
        required: true,
        placeholder: "输入完整的API URL",
      },
      method: {
        type: "select",
        label: "请求方法",
        options: [
          { label: "GET", value: "GET" },
          { label: "POST", value: "POST" },
          { label: "PUT", value: "PUT" },
          { label: "DELETE", value: "DELETE" },
          { label: "PATCH", value: "PATCH" },
        ],
        default: "GET",
      },
      headers: {
        type: "textarea",
        label: "请求头",
        placeholder: "添加HTTP请求头",
        description: '键值对格式，如: {"Content-Type": "application/json"}',
      },
      params: {
        type: "textarea",
        label: "URL参数",
        placeholder: "添加查询参数",
        description: 'URL查询参数，如: {"page": 1, "size": 10}',
      },
      body: {
        type: "textarea",
        label: "请求体",
        placeholder: "输入请求体内容（JSON格式）",
        description: "POST/PUT请求的请求体数据",
        rows: 6,
      },
      timeout: {
        type: "number",
        label: "超时时间(ms)",
        default: 10000,
        min: 1000,
        max: 60000,
        description: "请求超时时间，单位毫秒",
      },
      retry_times: {
        type: "number",
        label: "重试次数",
        default: 1,
        min: 1,
        max: 5,
        description: "请求失败时的重试次数",
      },
      auth_type: {
        type: "select",
        label: "认证类型",
        options: [
          { label: "无认证", value: "none" },
          { label: "Bearer Token", value: "bearer" },
          { label: "Basic Auth", value: "basic" },
          { label: "API Key", value: "api_key" },
        ],
        default: "none",
        description: "API认证方式",
      },
      auth_token: {
        type: "string",
        label: "认证令牌",
        placeholder: "输入认证令牌或API密钥",
        description: "用于Bearer Token或API Key认证",
      },
      response_format: {
        type: "select",
        label: "响应格式",
        options: [
          { label: "JSON", value: "json" },
          { label: "文本", value: "text" },
          { label: "XML", value: "xml" },
          { label: "CSV", value: "csv" },
        ],
        default: "json",
        description: "期望的响应数据格式",
      },
      data_path: {
        type: "string",
        label: "数据路径",
        placeholder: "如: data.items 或 result.list",
        description: "从响应中提取数据的JSON路径",
      },
    },
  },
  {
    type: "db_import",
    label: "数据库导入",
    icon: "Coin",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    description: "从数据库查询数据",
    inputs: [],
    outputs: [
      { name: "data", label: "数据", type: "dataframe" },
      { name: "columns", label: "列名", type: "array" },
    ],
    config: {
      bucket: {
        type: "string",
        label: "存储桶",
        required: true,
        show: false,
      },
      object_name: {
        type: "string",
        label: "对象名称",
        required: true,
        show: false,
      },
      file_name: {
        type: "file",
        label: "jar包",
        required: true,
        accept: ".jar",
      },
      username: {
        type: "string",
        label: "用户名",
        required: true,
        description: "数据库用户名",
      },
      password: {
        type: "password",
        label: "密码",
        required: true,
        description: "数据库密码",
      },
      driver_class: {
        type: "string",
        label: "驱动类",
        required: true,
        description: "数据库驱动类名如: com.mysql.cj.jdbc.Driver",
      },
      connection_string: {
        type: "string",
        label: "连接字符串",
        required: true,
        description: "数据库连接字符串如: jdbc:mysql://localhost:3306/",
      },
      query: { type: "textarea", label: "SQL查询", required: true, description: "要执行的SQL查询语句" },
    },
  },

];

// 数据处理节点
export const DATA_PROCESS_NODES = [
  {
    type: "data_cut",
    label: "数据切分",
    icon: "Tools",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    description: "对数据进行切分",
    inputs: [
      { name: "data", label: "输入数据", type: "dataframe" },
    ],
    outputs: [
      { name: "data", label: "处理后数据", type: "dataframe" },
    ],
    config: {
      cut_columns: {
        type: "multiselect",
        label: "切分列",
        required: true,
        description: "请选择需要切分的列",
        refresh_button: true,
        input_param_name: "data"
      },
      start_index: {
        type: "number",
        label: "起始索引",
        default: 0,
        min: 0,
        description: "切分起始索引",
      },
      end_index: {
        type: "number",
        label: "结束索引",
        default: 1,
        min: 1,
        description: "切分结束索引",
      },
    },
  },
  {
    type: "add_derive_columns",
    label: "添加派生列",
    icon: "Tools",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    description: "对数据添加派生列",
    inputs: [
      { name: "data", label: "输入数据", type: "dataframe" },
    ],
    outputs: [
      { name: "data", label: "处理后数据", type: "dataframe" },
    ],
    config: {
      columns_config: {
        type: "addDeriveColumns",
        label: "列配置",
        description: "请添加派生列",
        input_param_name: "data"
      },
    },
  },
  {
    type: "time_series_engineering",
    label: "时间序列特征工程",
    icon: "Tools",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    description: "对时间序列数据进行工程处理",
    inputs: [
      { name: 'columns', label: '处理列', type: 'array' },
      { name: "data", label: "输入数据", type: "dataframe" },
    ],
    outputs: [
      { name: "columns", label: "处理后列名", type: "array" },
      { name: "data", label: "处理后数据", type: "dataframe" },
    ],
    config: {
      feature_column: {
        type: "select",
        label: "处理列",
        required: true,
        description: "请选择需要处理的列",
        refresh_button: true,
        input_param_name: "columns"
      },
      feature_methods: {
        type: "multiselect",
        label: "特征方法",
        required: true,
        options: [
          { label: "年", value: "year" },
          { label: "月", value: "month" },
          { label: "周", value: "week" },
          { label: "星期几", value: "weekday" },
          { label: "日", value: "day" },
          { label: "时", value: "hour" },
          { label: "分", value: "minute" },
          { label: "秒", value: "second" },
        ],
      },
      is_delete_feature_column: {
        type: "boolean",
        label: "删除处理列",
        default: true,
        description: "是否删除处理列",
      },
    },
  },
  {
    type: "data_completion",
    label: "数据补全",
    icon: "Tools",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    description: "填充缺失数据值",
    inputs: [
      { name: "columns", label: "处理列", type: "array" },
      { name: "data", label: "输入数据", type: "dataframe" },
    ],
    outputs: [{ name: "data", label: "处理后数据", type: "dataframe" }],
    config: {
      method: {
        type: "select",
        label: "补全方法",
        options: [
          { label: "均值", value: "mean" },
          { label: "中位数", value: "median" },
          { label: "众数", value: "mode" },
        ],
        default: "mean",
      },
      handle_columns: {
        type: "multiselect",
        label: "处理列",
        required: true,
        description: "请选择需要补全的列",
        refresh_button: true,
        input_param_name: "columns"
      },
    },
  },
  {
    type: "xy_split",
    label: "X-Y分离",
    icon: "Operation",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    description: "分离特征数据和目标数据",
    inputs: [{ name: "columns", label: "处理列", type: "array" }, { name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [
      { name: "X_columns", label: "特征数据(X)", type: "array" },
      { name: "X_data", label: "特征数据(X)", type: "dataframe" },
      { name: "y_columns", label: "特征数据(X)", type: "array" },
      { name: "y_data", label: "目标数据(Y)", type: "dataframe" },
    ],
    config: {
      feature_columns: {
        type: "multiselect",
        label: "特征列(X)",
        required: true,
        description: "选择作为特征变量的列，留空则自动选择非目标列",
        refresh_button: true,
        input_param_name: "columns"
      },
      target_columns: {
        type: "multiselect",
        label: "目标列(Y)",
        required: true,
        description: "选择作为目标变量的列",
        refresh_button: true,
        input_param_name: "columns"
      },
      drop_na: {
        type: "boolean",
        label: "删除缺失值",
        default: false,
        description: "是否删除包含缺失值的行"
      }
    },
  },
  {
    type: "data_cleaning",
    label: "数据清洗",
    icon: "Brush",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    description: "清洗和预处理数据",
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
        options: [
          { label: "四分位距法", value: "iqr" },
          { label: "Z分数法", value: "zscore" },
        ],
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
    inputs: [{ name: "X", label: "X", type: "dataframe" }, { name: "y", label: "y", type: "dataframe" }],
    outputs: [
      { name: "X_train", label: "训练X数据", type: "dataframe" },
      { name: "X_test", label: "测试X数据", type: "dataframe" },
      { name: "y_train", label: "训练y数据", type: "dataframe" },
      { name: "y_test", label: "测试y数据", type: "dataframe" },
    ],
    config: {
      test_size: {
        type: "number",
        label: "测试集比例",
        default: 0.2,
        min: 0.1,
        max: 0.9,
      },
      shuffle: { type: "boolean", label: "洗牌", default: true, description: "是否在分割前洗牌数据" },
      stratify: { type: "boolean", label: "分层采样", default: false, description: "是否根据目标变量分层采样" },
      random_state: { type: "number", label: "随机种子", default: 42 },
    },
  },
  {
    type: "data_normalization",
    label: "数据标准化",
    icon: "ScaleToOriginal",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    inputs: [{ name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [{ name: "scaler", label: "标准化器", type: "scaler" }],
    config: {
      method: {
        type: "select",
        label: "标准化方法",
        options: [
          { label: "Z-score标准化", value: "zscore" },
          { label: "Min-Max标准化", value: "minmax" },
        ],
        default: "zscore",
        description: "选择数据标准化的方法"
      },
      columns: {
        type: "multiselect",
        label: "目标列",
        required: true,
        description: "选择目标列",
        refresh_button: true,
        input_param_name: "data"
      },
      // feature_range: {
      //   type: "string",
      //   label: "特征范围",
      //   default: "0,1",
      //   description: "Min-Max标准化的目标范围，格式：min,max"
      // },
    },
  },
  {
    type: "apply_scaler",
    label: "应用标准化器",
    icon: "Operation",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    inputs: [
      { name: "data", label: "输入数据", type: "dataframe" },
      { name: "scaler", label: "标准化器", type: "scaler" }
    ],
    outputs: [{ name: "data", label: "标准化数据", type: "dataframe" }],
    config: {
      operation_type: {
        type: "select",
        label: "操作类型",
        default: "transform",
        options: [
          { value: "transform", label: "标准化" },
          { value: "inverse_transform", label: "反标准化" }
        ],
        description: "选择执行标准化还是反标准化操作"
      }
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
    description: "无监督降维算法，只需要特征数据X",
    inputs: [{ name: "X", label: "特征数据(X)", type: "dataframe" }],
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
    type: "ridge_regression",
    label: "岭回归",
    icon: "DataLine",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    description: "线性回归的L2正则化版本，需要特征数据X和目标数据y",
    inputs: [
      { name: "X", label: "特征数据(X)", type: "dataframe" },
      { name: "y", label: "目标数据(y)", type: "dataframe" }
    ],
    outputs: [{ name: "model", label: "岭回归模型", type: "model" }],
    config: {
      alpha: {
        type: "number",
        label: "正则化强度(alpha)",
        default: 1.0,
        min: 0.0,
        step: 0.1,
        acceptedTypes: ["number", "optimization_result"],
      },
      fit_intercept: {
        type: "boolean",
        label: "拟合截距",
        default: true
      }
    },
  },
  {
    type: "svm",
    label: "SVM支持向量机",
    icon: "Histogram",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    description: "支持向量机算法，适用于分类和回归任务",
    inputs: [
      { name: "X", label: "特征数据(X)", type: "dataframe" },
      { name: "y", label: "目标数据(y)", type: "dataframe" }
    ],
    outputs: [{ name: "model", label: "SVM模型", type: "model" }],
    config: {
      task_type: {
        type: "select",
        label: "任务类型",
        options: [
          { label: "回归", value: "regression" },
          { label: "分类", value: "classification" },
        ],
        default: "regression",
      },
      kernel: {
        type: "select",
        label: "核函数",
        options: [
          { label: "RBF", value: "rbf" },
          { label: "线性", value: "linear" },
          { label: "多项式", value: "poly" },
          { label: "Sigmoid", value: "sigmoid" },
        ],
        default: "rbf",
      },
      C: {
        type: "number",
        label: "正则化参数(C)",
        default: 1.0,
        min: 0.0,
        step: 0.1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      gamma: {
        type: "select",
        label: "gamma",
        options: [
          { label: "scale", value: "scale" },
          { label: "auto", value: "auto" },
        ],
        default: "scale",
      },
      degree: {
        type: "number",
        label: "多项式阶数(degree)",
        default: 3,
        min: 1,
        step: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      epsilon: {
        type: "number",
        label: "ε（SVR）",
        default: 0.1,
        min: 0.0,
        step: 0.01,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      probability: {
        type: "boolean",
        label: "概率输出（SVC）",
        default: false,
      },
    },
  },
  {
    type: "pls",
    label: "PLS回归",
    icon: "pls",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    description: "监督学习算法，需要特征数据X和目标数据y",
    inputs: [
      { name: "X", label: "特征数据(X)", type: "dataframe" },
      { name: "y", label: "目标数据(y)", type: "dataframe" }
    ],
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
    },
  },
  {
    type: "decision_tree",
    label: "决策树",
    icon: "Share",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    description: "监督学习算法，需要特征数据X和目标数据y",
    inputs: [
      { name: "X", label: "特征数据(X)", type: "dataframe" },
      { name: "y", label: "目标数据(y)", type: "dataframe" }
    ],
    outputs: [{ name: "model", label: "决策树模型", type: "model" }],
    config: {
      task_type: {
        type: "select",
        label: "任务类型",
        options: [
          { label: "回归", value: "regression" },
          { label: "分类", value: "classification" },
        ],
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
    description: "监督学习算法，需要特征数据X和目标数据y",
    inputs: [
      { name: "X", label: "特征数据(X)", type: "dataframe" },
      { name: "y", label: "目标数据(y)", type: "dataframe" }
    ],
    outputs: [{ name: "model", label: "随机森林模型", type: "model" }],
    config: {
      task_type: {
        type: "select",
        label: "任务类型",
        options: [
          { label: "回归", value: "regression" },
          { label: "分类", value: "classification" },
        ],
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
    description: "时序预测模型，只需要时序数据",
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
  {
    type: "xgboost",
    label: "XGBoost",
    icon: "Thunderbolt",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    description: "梯度提升决策树算法，需要特征数据X和目标数据y",
    inputs: [
      { name: "X", label: "特征数据(X)", type: "dataframe" },
      { name: "y", label: "目标数据(y)", type: "dataframe" }
    ],
    outputs: [{ name: "model", label: "XGBoost模型", type: "model" }],
    config: {
      task_type: {
        type: "select",
        label: "任务类型",
        options: [
          { label: "回归", value: "regression" },
          { label: "分类", value: "classification" },
        ],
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
        default: 6,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      learning_rate: {
        type: "number",
        label: "学习率",
        default: 0.3,
        min: 0.01,
        max: 1.0,
        step: 0.01,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      subsample: {
        type: "number",
        label: "子样本比例",
        default: 1.0,
        min: 0.1,
        max: 1.0,
        step: 0.1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      random_state: { type: "number", label: "随机种子", default: 42 },
    },
  },
  {
    type: "lightgbm",
    label: "LightGBM",
    icon: "Flash",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    description: "轻量级梯度提升机算法，需要特征数据X和目标数据y",
    inputs: [
      { name: "X", label: "特征数据(X)", type: "dataframe" },
      { name: "y", label: "目标数据(y)", type: "dataframe" }
    ],
    outputs: [{ name: "model", label: "LightGBM模型", type: "model" }],
    config: {
      task_type: {
        type: "select",
        label: "任务类型",
        options: [
          { label: "回归", value: "regression" },
          { label: "分类", value: "classification" },
        ],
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
        default: -1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      learning_rate: {
        type: "number",
        label: "学习率",
        default: 0.1,
        min: 0.01,
        max: 1.0,
        step: 0.01,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      num_leaves: {
        type: "number",
        label: "叶子节点数",
        default: 31,
        min: 2,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      subsample: {
        type: "number",
        label: "子样本比例",
        default: 1.0,
        min: 0.1,
        max: 1.0,
        step: 0.1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      random_state: { type: "number", label: "随机种子", default: 42 },
    },
  },

];

// 深度学习模型节点
export const DEEP_LEARNING_NODES = [
  {
    type: "bp_neural_network",
    label: "BP神经网络",
    icon: "Brain",
    category: NODE_CATEGORIES.DEEP_LEARNING,
    color: "#6b0cf0",
    description: "反向传播神经网络，适用于分类和回归任务",
    inputs: [
      { name: "X", label: "特征数据(X)", type: "dataframe" },
      { name: "y", label: "目标数据(y)", type: "dataframe" }
    ],
    outputs: [
      { name: "model", label: "BP神经网络模型", type: "model" },
      { name: "loss_curve", label: "损失曲线数据", type: "dataframe" },
      { name: "execution_log", label: "执行日志", type: "string" }
    ],
    config: {
      task_type: {
        type: "select",
        label: "任务类型",
        options: [
          { label: "回归", value: "regression" },
          { label: "二分类", value: "binary_classification" },
          { label: "多分类", value: "multiclass_classification" },
        ],
        default: "regression",
      },
      hidden_layers: {
        type: "string",
        label: "隐藏层结构",
        default: "100,50",
        placeholder: "100,50,25",
        description: "用逗号分隔的隐藏层神经元数量，如：100,50,25",
      },
      learning_rate: {
        type: "number",
        label: "学习率",
        default: 0.001,
        min: 0.0001,
        max: 1.0,
        step: 0.0001,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      max_iter: {
        type: "number",
        label: "最大迭代次数",
        default: 200,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      batch_size: {
        type: "number",
        label: "批次大小",
        default: 32,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      early_stopping: {
        type: "boolean",
        label: "早停",
        default: true,
        description: "是否启用早停机制",
      },
    },
  },
  {
    type: "lstm_neural_network",
    label: "LSTM神经网络",
    icon: "Timeline",
    category: NODE_CATEGORIES.DEEP_LEARNING,
    color: "#6b0cf0",
    description: "长短期记忆网络，适用于时间序列预测和序列建模",
    inputs: [
      { name: "X", label: "特征数据(X)", type: "dataframe" },
      { name: "y", label: "目标数据(y)", type: "dataframe" }
    ],
    outputs: [
      { name: "model", label: "LSTM模型", type: "model" },
      { name: "loss_curve", label: "损失曲线数据", type: "dataframe" },
      { name: "execution_log", label: "执行日志", type: "string" }
    ],
    config: {
      task_type: {
        type: "select",
        label: "任务类型",
        options: [
          { label: "回归", value: "regression" },
          { label: "二分类", value: "binary_classification" },
          { label: "多分类", value: "multiclass_classification" },
        ],
        default: "regression",
      },
      sequence_length: {
        type: "number",
        label: "序列长度",
        default: 10,
        min: 1,
        description: "输入序列的时间步长度",
      },
      lstm_units: {
        type: "string",
        label: "LSTM层结构",
        default: "50,25",
        placeholder: "50,25",
        description: "用逗号分隔的LSTM层单元数量，如：50,25",
      },
      dropout_rate: {
        type: "number",
        label: "Dropout率",
        default: 0.2,
        min: 0.0,
        max: 0.8,
        step: 0.01,
        description: "防止过拟合的Dropout比例",
      },
      learning_rate: {
        type: "number",
        label: "学习率",
        default: 0.001,
        min: 0.0001,
        max: 1.0,
        step: 0.0001,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      epochs: {
        type: "number",
        label: "训练轮数",
        default: 100,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      batch_size: {
        type: "number",
        label: "批次大小",
        default: 32,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      early_stopping_patience: {
        type: "number",
        label: "早停耐心值",
        default: 10,
        min: 1,
        description: "验证损失不改善的最大轮数",
      },
      optimizer: {
        type: "select",
        label: "优化器",
        options: [
          { label: "Adam", value: "adam" },
          { label: "RMSprop", value: "rmsprop" },
          { label: "SGD", value: "sgd" },
        ],
        default: "adam",
      },
    },
  },
];

// 优化算法节点
export const OPTIMIZE_NODES = [
  {
    type: "slsqp",
    label: "SLSQP优化",
    icon: "Aim",
    category: NODE_CATEGORIES.OPTIMIZE,
    color: "#fa8c16",
    description: "序列最小二乘规划优化算法",
    inputs: [{ name: "model", label: "预测模型", type: "model" }, { required: true, name: "x0", label: "初始猜测值", type: "dataframe", tip: "slsqp初始猜测值必连,如果是多行,则优化第一行" }],
    outputs: [
      { name: "result", label: "优化结果", type: "dataframe" },
    ],
    config: {
      objective_function: {
        required: true,
        type: "objective_function",
        label: "目标函数",
      },
      optimize_columns: { type: "multiselect", label: "优化列名", refresh_button: true, input_param_name: "x0" },
      bounds: { type: "bounds", label: "变量边界", required: true, input_param_name: "x0" },
      constraints: { type: "constraints", label: "约束条件" },
      tol: { type: "number", label: "容差", default: 1e-6, min: 1e-10 },
      maxiter: { type: "number", label: "最大迭代次数", default: 100 },
      seed: { type: "number", label: "随机种子", default: 42, min: 0 },
    },
  },
  {
    type: "differential_evolution",
    label: "差分进化",
    icon: "Promotion",
    category: NODE_CATEGORIES.OPTIMIZE,
    color: "#fa8c16",
    description: "差分进化算法优化",
    inputs: [{ name: "model", label: "预测模型", type: "model" }, { name: "x0", label: "初始猜测值", type: "dataframe", tip: "初始猜测值,如果是多行,则优化第一行" }],
    outputs: [
      { name: "result", label: "优化结果", type: "dataframe" },
      { name: "execution_log", label: "执行日志", type: "string" }
    ],
    config: {
      objective_function: {
        required: true,
        type: "objective_function",
        label: "目标函数",
      },
      optimize_columns: { type: "multiselect", label: "优化列名", refresh_button: true, input_param_name: "x0", description: "如果传入x0,则优化x0中选中的列,其余不变" },
      bounds: { type: "bounds", label: "变量边界", required: true, input_param_name: "x0" },
      constraints: { type: "constraints", label: "约束条件" },
      strategy: { type: "select", label: "变异策略", default: 'best1bin', options: [{ label: "全局最优个体+1个随机差分向量(二进制交叉)", value: 'best1bin' }, { label: "3个随机个体的差分向量(二进制交叉)", value: "rand1bin" }, { label: "当前最优个体+2 个随机差分向量(指数交叉)", value: "best2exp" }] },
      maxiter: { type: "number", label: "最大迭代次数", default: 1000, min: 1 },
      popsize: { type: "number", label: "种群大小", default: 15, min: 3 },
      seed: { type: "number", label: "随机种子", default: 42, min: 0 },
      tol: { type: "number", label: "容差", default: 1e-6, min: 1e-10 },
      atol: { type: "number", label: "绝对容差", default: 1e-6, min: 1e-10 },
      integrality: { type: "multiselect", label: "整数约束列名", refresh_button: true, input_param_name: "x0", description: "整数约束列名" },
    },
  },
  {
    type: "pso",
    label: "PSO 粒子群优化",
    icon: "pso",
    category: NODE_CATEGORIES.OPTIMIZE,
    color: "#fa8c16",
    description: "粒子群优化算法",
    inputs: [{ name: "model", label: "预测模型", type: "model" }, { name: "init_pos", label: "初始种群", type: "dataframe", tip: "初始初始种群,支持多行,如已连接,swarm_size(粒子数量)参数失效" }],
    outputs: [
      { name: "result", label: "优化结果", type: "dataframe" },
      { name: "execution_log", label: "执行日志", type: "string" }
    ],
    config: {
      objective_function: {
        required: true,
        type: "objective_function",
        label: "目标函数",
      },
      bounds: { type: "bounds", label: "变量边界", required: true, input_param_name: "init_pos" },
      constraints: { type: "constraints", label: "约束条件" },
      maxiter: { type: "number", label: "最大迭代次数", default: 200, min: 1 },
      swarm_size: { type: "number", label: "粒子数量", default: 30, min: 2, description: "如果传入init_pos,此参数无效会按照init_pos的行数来设置" },
      c1: { type: "number", label: "个体学习因子(c1)", default: 1.49445, min: 0, step: 0.001, description: "个体学习因子,用于调整个体向最优解的学习速度" },
      c2: { type: "number", label: "群体学习因子(c2)", default: 1.49445, min: 0, step: 0.001, description: "群体学习因子,用于调整群体向最优解的学习速度" },
      w: { type: "number", label: "惯性权重(w)", default: 0.729, min: 0, max: 1.2, step: 0.001, description: "惯性权重,用于调整粒子的速度" },
      seed: { type: "number", label: "随机种子", default: 42, min: 0, description: "随机种子,用于复现结果" },
      ftol_iter: { type: "number", label: "容差最大次数", default: 10, min: 1, description: "如果优化过程中,连续ftol_iter次迭代,目标函数值变化小于ftol,则认为优化收敛" },
      ftol: { type: "number", label: "容差", default: 1e-6, min: 1e-10, description: "目标函数值变化的容差,如果优化过程中,目标函数值变化小于ftol,则认为优化收敛" },
      oh_strategy: { type: "select", label: "越界处理策略", default: null, options: [{ label: "不处理", value: null }, { label: "重新定位", value: "reposition" }, { label: "随机", value: "random" }], description: "如果粒子位置超出边界,则根据策略处理" },
      integrality: { type: "multiselect", label: "整数约束列名", refresh_button: true, input_param_name: "init_pos", description: "整数约束列名" },
    },
  },
  {
    type: "gwo",
    label: "GWO 灰狼优化",
    icon: "gwo",
    category: NODE_CATEGORIES.OPTIMIZE,
    color: "#fa8c16",
    description: "灰狼优化算法",
    inputs: [{ name: "model", label: "预测模型", type: "model" }, { name: "init_pos", label: "初始种群", type: "dataframe", tip: "初始种群,支持多行,如已连接,n_wolves(狼群数量)参数失效" }],
    outputs: [
      { name: "result", label: "优化结果", type: "dataframe" },
      { name: "execution_log", label: "执行日志", type: "string" }
    ],
    config: {
      objective_function: {
        required: true,
        type: "objective_function",
        label: "目标函数",
      },
      bounds: { type: "bounds", label: "变量边界", required: true, input_param_name: "init_pos" },
      constraints: { type: "constraints", label: "约束条件" },
      epoch: { type: "number", label: "最大迭代次数", default: 200, min: 1 },
      n_wolves: { type: "number", label: "狼群数量", default: 30, min: 5, max: 10000, description: "如果传入init_pos,此参数无效会按照init_pos的行数来设置" },
      max_early_stop: { type: "number", label: "耐心次数", default: 10, min: 1, description: "如果优化过程中,连续max_early_stop次迭代,目标函数值变化小于epsilon,则认为优化收敛" },
      epsilon: { type: "number", label: "容差", default: 1e-5, min: 1e-10, description: "目标函数值变化的容差,如果优化过程中,目标函数值变化小于epsilon,则认为优化收敛" },
      seed: { type: "number", label: "随机种子", default: 42, min: 0, description: "随机种子,用于复现结果" },
      integrality: { type: "multiselect", label: "整数约束列名", refresh_button: true, input_param_name: "init_pos", description: "整数约束列名" },
    },
  },
  {
    type: "woa",
    label: "WOA 鲸鱼优化",
    icon: "woa",
    category: NODE_CATEGORIES.OPTIMIZE,
    color: "#fa8c16",
    description: "鲸鱼优化算法",
    inputs: [{ name: "model", label: "预测模型", type: "model" }, { name: "init_pos", label: "初始种群", type: "dataframe", tip: "初始种群,支持多行,如已连接,n_whales(鲸鱼数量)参数失效" }],
    outputs: [
      { name: "result", label: "优化结果", type: "dataframe" },
      { name: "execution_log", label: "执行日志", type: "string" }
    ],
    config: {
      objective_function: {
        required: true,
        type: "objective_function",
        label: "目标函数",
      },
      bounds: { type: "bounds", label: "变量边界", required: true, input_param_name: "init_pos" },
      constraints: { type: "constraints", label: "约束条件" },
      epoch: { type: "number", label: "最大迭代次数", default: 200, min: 1 },
      n_whales: { type: "number", label: "鲸鱼数量", default: 30, min: 5, max: 10000, description: "如果传入init_pos,此参数无效会按照init_pos的行数来设置" },
      max_early_stop: { type: "number", label: "耐心次数", default: 10, min: 1, description: "如果优化过程中,连续max_early_stop次迭代,目标函数值变化小于epsilon,则认为优化收敛" },
      epsilon: { type: "number", label: "容差", default: 1e-5, min: 1e-10, description: "目标函数值变化的容差,如果优化过程中,目标函数值变化小于epsilon,则认为优化收敛" },
      seed: { type: "number", label: "随机种子", default: 42, min: 0, description: "随机种子,用于复现结果" },
      integrality: { type: "multiselect", label: "整数约束列名", refresh_button: true, input_param_name: "init_pos", description: "整数约束列名" },
    },
  },
  {
    type: "hho",
    label: "HHO 哈里斯鹰优化",
    icon: "hho",
    category: NODE_CATEGORIES.OPTIMIZE,
    color: "#fa8c16",
    description: "哈里斯鹰优化算法",
    inputs: [{ name: "model", label: "预测模型", type: "model" }, { name: "init_pos", label: "初始种群", type: "dataframe", tip: "初始种群,支持多行,如已连接,n_hawks(鹰群数量)参数失效" }],
    outputs: [
      { name: "result", label: "优化结果", type: "dataframe" },
      { name: "execution_log", label: "执行日志", type: "string" }
    ],
    config: {
      objective_function: {
        required: true,
        type: "objective_function",
        label: "目标函数",
      },
      bounds: { type: "bounds", label: "变量边界", required: true, input_param_name: "init_pos" },
      constraints: { type: "constraints", label: "约束条件" },
      epoch: { type: "number", label: "最大迭代次数", default: 200, min: 1 },
      n_hawks: { type: "number", label: "鹰群数量", default: 30, min: 5, max: 10000, description: "如果传入init_pos,此参数无效会按照init_pos的行数来设置" },
      max_early_stop: { type: "number", label: "耐心次数", default: 10, min: 1, description: "如果优化过程中,连续max_early_stop次迭代,目标函数值变化小于epsilon,则认为优化收敛" },
      epsilon: { type: "number", label: "容差", default: 1e-5, min: 1e-10, description: "目标函数值变化的容差,如果优化过程中,目标函数值变化小于epsilon,则认为优化收敛" },
      seed: { type: "number", label: "随机种子", default: 42, min: 0, description: "随机种子,用于复现结果" },
      integrality: { type: "multiselect", label: "整数约束列名", refresh_button: true, input_param_name: "init_pos", description: "整数约束列名" },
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
    description: "以表格形式展示数据",
    inputs: [{ name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [
    ],
    config: {
      start_row: {
        type: "number",
        label: "起始行",
        default: 1,
        min: 1,
        description: "显示数据的起始行号（从1开始）"
      },
      end_row: {
        type: "number",
        label: "结束行",
        default: 50,
        min: 1,
        description: "显示数据的结束行号"
      },
      show_index: {
        type: "boolean",
        label: "显示索引",
        default: true,
        description: "是否显示DataFrame的索引列"
      },
      max_columns: {
        type: "number",
        label: "最大列数",
        default: 20,
        min: 1,
        max: 50,
        description: "限制显示的最大列数以优化性能"
      }
    },
  },
  {
    type: "relationship_heatmap",
    label: "关系热力图",
    icon: "relationship_heatmap",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "展示数据间的关系强度热力图",
    inputs: [{ name: "columns", label: "展示列", type: "array" }, { name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [
    ],
    config: {
      columns: {
        type: "multiselect",
        label: "展示列",
        required: true,
        description: "选择展示列",
        refresh_button: true,
        input_param_name: "columns"
      },
      correlation_method: {
        type: "select",
        label: "相关性方法",
        default: "pearson",
        options: [
          { value: "pearson", label: "皮尔逊相关" },
          { value: "spearman", label: "斯皮尔曼相关" },
          { value: "kendall", label: "肯德尔相关" }
        ],
        description: "计算相关性的方法"
      },
      color_scheme: {
        type: "select",
        label: "颜色方案",
        default: "RdBu_r",
        options: [
          { value: "RdBu_r", label: "红蓝渐变" },
          { value: "coolwarm", label: "冷暖色调" },
          { value: "viridis", label: "紫绿渐变" },
          { value: "plasma", label: "等离子色" }
        ],
        description: "热力图的颜色配色方案"
      },
      show_values: {
        type: "boolean",
        label: "显示数值",
        default: true,
        description: "是否在热力图上显示相关系数数值"
      },
    },
  },
  {
    type: "factor_trend_line",
    label: "因子趋势折线图",
    icon: "DataLine",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "展示因子数据的时间序列趋势变化",
    inputs: [{ name: "columns", label: "展示列", type: "array" }, { name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [
    ],
    config: {
      columns: {
        type: "multiselect",
        label: "展示列",
        required: true,
        description: "选择要展示趋势的因子列",
        refresh_button: true,
        input_param_name: "columns"
      },
      start_row: {
        type: "number",
        label: "起始行",
        required: true,
        default: 1,
        min: 1,
        description: "显示数据的起始行号（从1开始）"
      },
      end_row: {
        type: "number",
        label: "结束行",
        required: true,
        default: 50,
        min: 1,
        description: "显示数据的结束行号,最多300行"
      },
      chart_type: {
        type: "select",
        label: "图表类型",
        default: "line",
        options: [
          { value: "line", label: "折线图" },
          { value: "area", label: "面积图" },
        ],
        description: "选择趋势图的展示类型"
      },
      show_points: {
        type: "boolean",
        label: "显示数据点",
        default: true,
        description: "是否在折线上显示数据点"
      },
      smooth_curve: {
        type: "boolean",
        label: "平滑曲线",
        default: false,
        description: "是否使用平滑曲线连接数据点"
      },
      color_scheme: {
        type: "select",
        label: "颜色方案",
        default: "default",
        options: [
          { value: "default", label: "默认配色" },
          { value: "warm", label: "暖色调" },
          { value: "cool", label: "冷色调" },
          { value: "rainbow", label: "彩虹色" }
        ],
        description: "折线图的颜色配色方案"
      },
    },
  },
  {
    type: "factor_distribution",
    label: "因子分布直方图",
    icon: "BarChart",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "展示因子数据的分布情况和统计特征",
    inputs: [{ name: "columns", label: "展示列", type: "array" }, { name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [
    ],
    config: {
      columns: {
        type: "multiselect",
        label: "展示列",
        required: true,
        description: "选择要展示分布的因子列",
        refresh_button: true,
        input_param_name: "columns"
      },
      bins: {
        type: "number",
        label: "分箱数量",
        required: true,
        default: 30,
        min: 5,
        max: 100,
        description: "直方图的分箱数量，影响分布的精细程度"
      },
      show_statistics: {
        type: "boolean",
        label: "显示统计信息",
        default: true,
        description: "是否显示均值、标准差等统计信息"
      },
      color_scheme: {
        type: "select",
        label: "颜色方案",
        default: "default",
        options: [
          { value: "default", label: "默认配色" },
          { value: "blue", label: "蓝色系" },
          { value: "green", label: "绿色系" },
          { value: "orange", label: "橙色系" },
          { value: "purple", label: "紫色系" }
        ],
        description: "直方图的颜色配色方案"
      },
    },
  },
  {
    type: "feature_importance",
    label: "因子重要得分图",
    icon: "Grid",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "计算和可视化模型的特征重要性",
    inputs: [
      { name: "model", label: "训练模型", type: "model" },
      { name: "X", label: "特征数据", type: "dataframe" }
    ],
    outputs: [
    ],
    config: {
      method: {
        type: "select",
        label: "计算方法",
        options: [
          { label: "模型内置重要性", value: "builtin" },
          { label: "排列重要性", value: "permutation" },
          { label: "SHAP值", value: "shap" }
        ],
        default: "builtin",
        description: "选择特征重要性的计算方法"
      },
      top_k: {
        type: "number",
        label: "显示特征数量",
        default: 10,
        min: 1,
        max: 50,
        description: "显示最重要的前K个特征"
      },
      normalize: {
        type: "boolean",
        label: "标准化重要性",
        default: true,
        description: "是否将重要性值标准化到0-1范围"
      },
    },
  },
  {
    type: "prediction_line_comparison",
    label: "预测折线对比图",
    icon: "TrendCharts",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "展示真实值与预测值的折线对比图",
    inputs: [
      { name: "y_true_column", label: "真实列名称", type: "array" },
      { name: "y_true", label: "真实值", type: "dataframe" },
      { name: "y_pred_column", label: "预测列名称", type: "array" },
      { name: "y_pred", label: "预测值", type: "dataframe" },
    ],
    outputs: [],
    config: {
      y_true_target_column: {
        type: "select",
        label: "真实目标列",
        required: true,
        description: "选择真实目标列",
        refresh_button: true,
        input_param_name: "y_true_column"
      },
      y_pred_target_column: {
        type: "select",
        label: "预测目标列",
        required: true,
        description: "选择预测目标列",
        refresh_button: true,
        input_param_name: "y_pred_column"
      },
      title: {
        type: "string",
        label: "图表标题",
        default: "预测值与真实值对比",
        description: "图表的标题"
      }
    },
  },
  {
    type: "prediction_scatter_cross",
    label: "预测散点交叉图",
    icon: "ScatterChart",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "展示真实值与预测值的散点交叉图",
    inputs: [
      { name: "y_true_column", label: "真实列名称", type: "array" },
      { name: "y_true", label: "真实值", type: "dataframe" },
      { name: "y_pred_column", label: "预测列名称", type: "array" },
      { name: "y_pred", label: "预测值", type: "dataframe" },
    ],
    outputs: [],
    config: {
      y_true_target_column: {
        type: "select",
        label: "真实目标列",
        required: true,
        description: "选择真实目标列",
        refresh_button: true,
        input_param_name: "y_true_column"
      },
      y_pred_target_column: {
        type: "select",
        label: "预测目标列",
        required: true,
        description: "选择预测目标列",
        refresh_button: true,
        input_param_name: "y_pred_column"
      },
      title: {
        type: "string",
        label: "图表标题",
        default: "预测值与真实值散点交叉图",
        description: "图表的标题"
      },
      show_diagonal: {
        type: "boolean",
        label: "显示对角线",
        default: true,
        description: "是否显示理想预测对角线"
      },
      point_size: {
        type: "number",
        label: "点大小",
        default: 6,
        min: 1,
        max: 20,
        description: "散点的大小"
      }
    },
  },
  {
    type: "loss_curve",
    label: "损失曲线图",
    icon: "DataLine",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "展示模型训练过程中的损失变化曲线",
    inputs: [{ name: "data", label: "训练数据", type: "dataframe" }],
    outputs: [],
    config: {
      title: {
        type: "string",
        label: "图表标题",
        default: "训练损失曲线",
        description: "损失曲线图的标题"
      },
    },
  },
  {
    type: "roc_curve",
    label: "ROC曲线",
    icon: "TrendCharts",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "绘制ROC曲线，自动适配二分类和多分类场景",
    inputs: [
      { name: "y_true", label: "真实值", type: "dataframe" },
      { name: "y_pred", label: "预测值", type: "dataframe" }
    ],
    outputs: [],
    config: {
      title: {
        type: "string",
        label: "图表标题",
        default: "ROC曲线",
        description: "ROC曲线图的标题"
      },
      show_auc: {
        type: "boolean",
        label: "显示AUC值",
        default: true,
        description: "是否在图例中显示AUC值"
      },
      show_diagonal: {
        type: "boolean",
        label: "显示对角线",
        default: true,
        description: "是否显示随机分类器的对角线"
      },
      line_width: {
        type: "number",
        label: "线条宽度",
        default: 2,
        min: 1,
        max: 5,
        description: "ROC曲线的线条宽度"
      },
    },
  },
  {
    type: "explained_variance_ratio",
    label: "主成分方差解释率图",
    icon: "BarChart",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "展示主成分分析(PCA)、偏最小二乘(PLS)、因子分析(FA)等模型的方差解释率",
    inputs: [{ name: "model", label: "训练模型", type: "model" },
    { name: "X_data", label: "输入数据", type: "dataframe" },
    { name: "y_data", label: "目标数据", type: "dataframe" }
    ],
    outputs: [],
    config: {
      title: {
        type: "string",
        label: "图表标题",
        default: "主成分方差解释率",
        description: "图表的标题"
      },
      show_cumulative: {
        type: "boolean",
        label: "显示累积解释率",
        default: true,
        description: "是否显示累积方差解释率"
      },
      color_scheme: {
        type: "select",
        label: "颜色方案",
        default: "default",
        options: [
          { value: "default", label: "默认配色" },
          { value: "blue", label: "蓝色系" },
          { value: "green", label: "绿色系" },
          { value: "orange", label: "橙色系" },
          { value: "purple", label: "紫色系" }
        ],
        description: "柱状图的颜色配色方案"
      },
      show_values: {
        type: "boolean",
        label: "显示数值",
        default: true,
        description: "是否在柱状图上显示方差解释率数值"
      },
    },
  },
];

// 预测节点
export const PREDICTION_NODES = [
  {
    type: "predict_data",
    label: "预测数据",
    icon: "TrendCharts",
    category: NODE_CATEGORIES.PREDICTION,
    color: "#13c2c2",
    description: "使用模型进行数据预测",
    inputs: [
      { name: "model", label: "预测模型", type: "model" },
      { name: "X_data", label: "输入数据", type: "dataframe" },
      { name: "y_columns", label: "目标列名称", type: "array" },

    ],
    outputs: [{ name: "pred_data", label: "预测结果", type: "dataframe" }],
    config: {
      include_probability: {
        type: "boolean",
        label: "包含概率",
        default: false,
        description: "对于分类任务，是否输出预测概率"
      }
    },
  },
  {
    type: "field_transform",
    label: "字段转换",
    icon: "Switch",
    category: NODE_CATEGORIES.PREDICTION,
    color: "#13c2c2",
    description: "基于字典映射进行字段值转换",
    inputs: [{ name: "data", label: "输入数据", type: "dataframe" }],
    outputs: [{ name: "data", label: "转换后数据", type: "dataframe" }],
    config: {
      target_column: {
        type: "select",
        label: "目标列",
        required: true,
        description: "需要进行字段转换的列"
      },
      mapping_type: {
        type: "select",
        label: "映射类型",
        options: [
          { label: "值到标签", value: "value_to_label" },
          { label: "标签到值", value: "label_to_value" }
        ],
        default: "value_to_label",
        description: "转换方向"
      },
      mapping_dict: {
        type: "textarea",
        label: "映射字典",
        required: true,
        placeholder: '{"0": "类别A", "1": "类别B", "2": "类别C"}',
        description: "JSON格式的映射字典，定义值与标签的对应关系"
      },
      output_column: {
        type: "string",
        label: "输出列名",
        description: "转换后的列名，留空则覆盖原列"
      }
    },
  },
];

// 保存节点
export const SAVING_NODES = [
  {
    type: "save_model",
    label: "保存模型",
    icon: "FolderAdd",
    category: NODE_CATEGORIES.SAVING,
    color: "#722ed1",
    description: "将训练好的机器学习模型保存到文件",
    inputs: [{ name: "model", label: "训练模型", type: "model" }],
    outputs: [{ name: "file_path", label: "保存路径", type: "string" }],
    config: {
      save_path: {
        type: "string",
        label: "保存路径",
        required: true,
        placeholder: "./models/my_model.pkl",
        description: "模型文件的保存路径"
      },
      file_format: {
        type: "select",
        label: "文件格式",
        options: [
          { label: "Pickle (.pkl)", value: "pkl" },
          { label: "Joblib (.joblib)", value: "joblib" },
          { label: "HDF5 (.h5)", value: "h5" },
          { label: "PyTorch (.pt)", value: "pt" },
          { label: "PyTorch (.pth)", value: "pth" }
        ],
        default: "pkl",
        description: "选择模型保存的文件格式"
      },
      compress: {
        type: "boolean",
        label: "压缩文件",
        default: false,
        description: "是否压缩保存的模型文件"
      },
      metadata: {
        type: "textarea",
        label: "元数据",
        placeholder: '{"version": "1.0", "description": "模型描述"}',
        description: "JSON格式的模型元数据信息"
      }
    },
  },
  {
    type: "save_scaler",
    label: "保存标准化器",
    icon: "FolderAdd",
    category: NODE_CATEGORIES.SAVING,
    color: "#722ed1",
    description: "将数据标准化器保存到文件",
    inputs: [{ name: "scaler", label: "标准化器", type: "scaler" }],
    outputs: [{ name: "file_path", label: "保存路径", type: "string" }],
    config: {
      save_path: {
        type: "string",
        label: "保存路径",
        required: true,
        placeholder: "./scalers/my_scaler.pkl",
        description: "标准化器文件的保存路径"
      },
      file_format: {
        type: "select",
        label: "文件格式",
        options: [
          { label: "Pickle (.pkl)", value: "pkl" },
          { label: "Joblib (.joblib)", value: "joblib" }
        ],
        default: "pkl",
        description: "选择标准化器保存的文件格式"
      },
      include_feature_names: {
        type: "boolean",
        label: "包含特征名称",
        default: true,
        description: "是否保存特征列名称信息"
      },
      metadata: {
        type: "textarea",
        label: "元数据",
        placeholder: '{"scaler_type": "StandardScaler", "feature_count": 10}',
        description: "JSON格式的标准化器元数据信息"
      }
    },
  },
];

// 加载节点
export const LOADING_NODES = [
  {
    type: "load_model",
    label: "加载模型",
    icon: "FolderOpen",
    category: NODE_CATEGORIES.LOADING,
    color: "#52c41a",
    description: "从文件加载已保存的机器学习模型",
    inputs: [],
    outputs: [{ name: "model", label: "加载的模型", type: "model" }],
    config: {
      model_path: {
        type: "file",
        label: "模型文件路径",
        required: true,
        accept: ".pkl,.joblib,.h5,.pt,.pth",
        description: "支持的模型文件格式：pkl, joblib, h5, pt, pth"
      },
      model_type: {
        type: "select",
        label: "模型类型",
        options: [
          { label: "Scikit-learn", value: "sklearn" },
          { label: "TensorFlow/Keras", value: "tensorflow" },
          { label: "PyTorch", value: "pytorch" },
          { label: "XGBoost", value: "xgboost" },
          { label: "LightGBM", value: "lightgbm" },
          { label: "其他", value: "other" }
        ],
        default: "sklearn",
        description: "选择模型的框架类型"
      },
      model_name: {
        type: "string",
        label: "模型名称",
        description: "为加载的模型指定一个名称"
      },
      preprocessing_info: {
        type: "textarea",
        label: "预处理信息",
        placeholder: '{"scaler_path": "path/to/scaler.pkl", "feature_names": ["col1", "col2"]}',
        description: "JSON格式的预处理信息，如标准化器路径、特征名称等"
      }
    },
  },
  {
    type: "load_scaler",
    label: "加载标准化器",
    icon: "FolderOpen",
    category: NODE_CATEGORIES.LOADING,
    color: "#52c41a",
    description: "从文件加载已保存的数据标准化器",
    inputs: [],
    outputs: [{ name: "scaler", label: "加载的标准化器", type: "scaler" }],
    config: {
      scaler_path: {
        type: "file",
        label: "标准化器文件路径",
        required: true,
        accept: ".pkl,.joblib",
        description: "支持的标准化器文件格式：pkl, joblib"
      },
      scaler_type: {
        type: "select",
        label: "标准化器类型",
        options: [
          { label: "StandardScaler", value: "standard" },
          { label: "MinMaxScaler", value: "minmax" },
          { label: "RobustScaler", value: "robust" },
          { label: "Normalizer", value: "normalizer" },
          { label: "其他", value: "other" }
        ],
        default: "standard",
        description: "选择标准化器的类型"
      },
      scaler_name: {
        type: "string",
        label: "标准化器名称",
        description: "为加载的标准化器指定一个名称"
      }
    },
  },
];

// 评估节点
export const EVALUATION_NODES = [
  {
    type: "model_evaluation",
    label: "模型评估",
    icon: "DataAnalysis",
    category: NODE_CATEGORIES.EVALUATION,
    color: "#f5222d",
    description: "计算模型预测的各种评估指标",
    inputs: [
      { name: "y_true", label: "真实值", type: "dataframe" },
      { name: "y_pred", label: "预测值", type: "dataframe" }
    ],
    outputs: [{ name: "metrics", label: "评估指标", type: "dataframe" }],
    config: {
      task_type: {
        type: "select",
        label: "任务类型",
        options: [
          { label: "回归", value: "regression" },
          { label: "二分类", value: "binary_classification" },
          { label: "多分类", value: "multiclass_classification" }
        ],
        default: "regression",
        description: "选择评估任务的类型"
      },
      metrics: {
        type: "multiselect",
        label: "评估指标",
        options: [
          { label: "均方误差(MSE)", value: "mse" },
          { label: "均方根误差(RMSE)", value: "rmse" },
          { label: "平均绝对误差(MAE)", value: "mae" },
          { label: "R²决定系数", value: "r2" },
          { label: "准确率(Accuracy)", value: "accuracy" },
          { label: "精确率(Precision)", value: "precision" },
          { label: "召回率(Recall)", value: "recall" },
          { label: "F1分数", value: "f1" },
          { label: "AUC-ROC", value: "auc_roc" }
        ],
        default: ["mse", "rmse", "mae", "r2"],
        description: "选择要计算的评估指标"
      },
      alignment_mode: {
        type: "select",
        label: "对齐模式",
        options: [
          { label: "尾部对齐(tail)", value: "tail" },
          { label: "头部对齐(head)", value: "head" }
        ],
        default: "tail",
        description: "选择对齐真实值和预测值的模式，适用于时间序列数据"
      },
    },
  },
  {
    type: "cross_validation",
    label: "交叉验证",
    icon: "cross_validation",
    category: NODE_CATEGORIES.EVALUATION,
    color: "#f5222d",
    description: "使用交叉验证评估模型性能",
    inputs: [
      { name: "X_train", label: "训练特征矩阵", type: "dataframe" },
      { name: "y_train", label: "训练目标向量", type: "dataframe" },
      { name: "model", label: "模型", type: "model" },
    ],
    outputs: [
      { name: "cv_scores", label: "交叉验证分数", type: "dataframe" },
      { name: "best_params", label: "最佳参数", type: "object" },
      { name: "best_model", label: "最好模型", type: "model" }
    ],
    config: {
      is_time_series: {
        type: "select",
        label: "是否时间序列数据",
        required: true,
        options: [
          { label: "是", value: true },
          { label: "否", value: false }
        ],
        default: false,
        description: "选择是否为时间序列数据"
      },
      cv: {
        type: "number",
        label: "交叉验证折数",
        default: 5,
        required: true,
        min: 2,
        description: "选择用于交叉验证的折数"
      },
      param_grid: {
        type: "textarea",
        label: "参数网格",
        required: true,
        default: '{}',
        description: "用于网格搜索的参数网格"
      },
      scoring: {
        type: "select",
        label: "评估指标",
        required: true,
        options: [
          { label: "均方误差(MSE)", value: "mse" },
          { label: "均方根误差(RMSE)", value: "rmse" },
          { label: "平均绝对误差(MAE)", value: "mae" },
          { label: "R²决定系数", value: "r2" },
          { label: "准确率(Accuracy)", value: "accuracy" },
          { label: "精确率(Precision)", value: "precision" },
          { label: "召回率(Recall)", value: "recall" },
          { label: "F1分数", value: "f1" },
          { label: "AUC-ROC", value: "auc_roc" }
        ],
        default: "r2",
        description: "选择要计算的评估指标"
      },
    },
  },
  {
    type: "confusion_matrix",
    label: "混淆矩阵",
    icon: "Grid",
    category: NODE_CATEGORIES.EVALUATION,
    color: "#f5222d",
    description: "生成分类模型的混淆矩阵",
    inputs: [
      { name: "y_true", label: "真实值", type: "dataframe" },
      { name: "y_pred", label: "预测值", type: "dataframe" }
    ],
    outputs: [
      { name: "matrix", label: "混淆矩阵", type: "dataframe" },
    ],
    config: {
      normalize: {
        type: "select",
        label: "标准化方式",
        options: [
          { label: "无标准化", value: "none" },
          { label: "按真实值标准化", value: "true" },
          { label: "按预测值标准化", value: "pred" },
          { label: "按总数标准化", value: "all" }
        ],
        default: "none",
        description: "混淆矩阵的标准化方式"
      },
      class_labels: {
        type: "string",
        label: "类别标签",
        placeholder: "类别A,类别B,类别C",
        description: "用逗号分隔的类别标签，留空则自动推断"
      }
    },
  },
  {
    type: "classification_report",
    label: "分类报告",
    icon: "FileText",
    category: NODE_CATEGORIES.EVALUATION,
    color: "#f5222d",
    description: "生成详细的分类性能报告",
    inputs: [
      { name: "y_true", label: "真实值", type: "dataframe" },
      { name: "y_pred", label: "预测值", type: "dataframe" }
    ],
    outputs: [{ name: "report", label: "分类报告", type: "dataframe" }],
    config: {
      target_names: {
        type: "string",
        label: "目标类别名称",
        placeholder: "类别A,类别B,类别C",
        description: "用逗号分隔的类别名称"
      },
      digits: {
        type: "number",
        label: "小数位数",
        default: 2,
        min: 0,
        max: 10,
        description: "报告中数值的小数位数"
      }
    },
  },
];

// 所有节点类型
export const ALL_NODE_TYPES = [
  ...DATA_IMPORT_NODES,
  ...DATA_PROCESS_NODES,
  ...MODEL_NODES,
  ...DEEP_LEARNING_NODES,
  ...OPTIMIZE_NODES,
  ...VISUALIZATION_NODES,
  ...PREDICTION_NODES,
  ...LOADING_NODES,
  ...SAVING_NODES,
  ...EVALUATION_NODES,
];

// 按分类组织的节点集合
export const NODES_BY_CATEGORY = {
  [NODE_CATEGORIES.DATA_IMPORT]: DATA_IMPORT_NODES,
  [NODE_CATEGORIES.DATA_PROCESS]: DATA_PROCESS_NODES,
  [NODE_CATEGORIES.MODEL]: MODEL_NODES,
  [NODE_CATEGORIES.DEEP_LEARNING]: DEEP_LEARNING_NODES,
  [NODE_CATEGORIES.OPTIMIZE]: OPTIMIZE_NODES,
  [NODE_CATEGORIES.VISUALIZATION]: VISUALIZATION_NODES,
  [NODE_CATEGORIES.PREDICTION]: PREDICTION_NODES,
  [NODE_CATEGORIES.LOADING]: LOADING_NODES,
  [NODE_CATEGORIES.SAVING]: SAVING_NODES,
  [NODE_CATEGORIES.EVALUATION]: EVALUATION_NODES,
};

// 获取所有分类的键值
export const ALL_CATEGORIES = Object.keys(NODE_CATEGORIES).map(key => NODE_CATEGORIES[key]);

// 根据类型获取节点定义
export function getNodeDefinition(nodeType) {
  return ALL_NODE_TYPES.find((node) => node.type === nodeType);
}

// 根据分类获取节点
export function getNodesByCategory(category) {
  return ALL_NODE_TYPES.filter((node) => node.category === category);
}

// 生成唯一ID
export function generateNodeId() {
  return "node_" + Date.now() + "_" + Math.random().toString(36).substr(2, 9);
}
