// 鑺傜偣绫诲瀷瀹氫箟
export const NODE_CATEGORIES = {
  DATA_IMPORT: "data_import",
  DATA_PROCESS: "data_process",
  MODEL: "model",
  OPTIMIZE: "optimize",
  VISUALIZATION: "visualization",
  PREDICTION: "prediction",
  LOADING: "loading",
  EVALUATION: "evaluation",
};

// 鍒嗙被閰嶇疆淇℃伅
export const CATEGORY_CONFIG = {
  [NODE_CATEGORIES.DATA_IMPORT]: {
    label: "鏁版嵁瀵煎叆",
    icon: "馃摜",
    nodeIcon: "馃搫",
    expanded: true
  },
  [NODE_CATEGORIES.DATA_PROCESS]: {
    label: "鏁版嵁澶勭悊",
    icon: "馃敡",
    nodeIcon: "馃敡",
    expanded: true
  },
  [NODE_CATEGORIES.MODEL]: {
    label: "鏈哄櫒瀛︿範妯″瀷",
    icon: "馃",
    nodeIcon: "馃",
    expanded: true
  },
  [NODE_CATEGORIES.OPTIMIZE]: {
    label: "浼樺寲绠楁硶",
    icon: "鈿?,
    nodeIcon: "鈿?,
    expanded: true
  },
  [NODE_CATEGORIES.VISUALIZATION]: {
    label: "鏁版嵁鍙鍖?,
    icon: "馃搳",
    nodeIcon: "馃搳",
    expanded: true
  },
  [NODE_CATEGORIES.PREDICTION]: {
    label: "棰勬祴",
    icon: "馃敭",
    nodeIcon: "馃敭",
    expanded: true
  },
  [NODE_CATEGORIES.LOADING]: {
    label: "鍔犺浇",
    icon: "馃搨",
    nodeIcon: "馃搨",
    expanded: true
  },
  [NODE_CATEGORIES.EVALUATION]: {
    label: "璇勪及",
    icon: "馃搱",
    nodeIcon: "馃搱",
    expanded: true
  }
};

// 鏁版嵁瀵煎叆鑺傜偣
export const DATA_IMPORT_NODES = [
  {
    type: "csv_import",
    label: "CSV瀵煎叆",
    icon: "Document",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    description: "瀵煎叆CSV鏍煎紡鏁版嵁鏂囦欢",
    inputs: [],
    outputs: [{ name: "data", label: "DataFrame", type: "dataframe" }],
    config: {
      file_path: {
        type: "file",
        label: "鏂囦欢璺緞",
        required: true,
        accept: ".csv",
      },
      delimiter: { type: "string", label: "鍒嗛殧绗?, default: "," },
      encoding: { type: "string", label: "缂栫爜", default: "utf-8" },
    },
  },
  {
    type: "excel_import",
    label: "Excel瀵煎叆",
    icon: "Document",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    description: "瀵煎叆Excel鏍煎紡鏁版嵁鏂囦欢",
    inputs: [],
    outputs: [
      { name: "columnNames", label: "Array", type: "array" },
      { name: "columns", label: "Array", type: "array" },
      { name: "data", label: "DataFrame", type: "dataframe" },
    ],
    config: {
      file_path: {
        type: "file",
        label: "鏂囦欢璺緞",
        required: true,
        accept: ".xlsx,.xls",
      },
      sheet_name: {
        type: "string",
        label: "宸ヤ綔琛ㄥ悕",
        required: true,
        default: "Sheet1",
      },
      data_start_col: {
        type: "number",
        label: "鏁版嵁璧峰鍒?,
        required: true,
        default: 0,
      },
      data_start_row: {
        type: "number",
        label: "鏁版嵁璧峰琛?,
        required: true,
        default: 3,
      },
      column_row: {
        type: "number",
        label: "鏍囬琛?,
        required: true,
        default: 1,
      },
      column_name_row: { type: "number", label: "鏍囬鍚嶇О琛?, default: 2 },
    },
  },
  {
    type: "api_import",
    label: "API瀵煎叆",
    icon: "Link",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    description: "浠嶢PI鎺ュ彛鑾峰彇鏁版嵁",
    inputs: [],
    outputs: [
      { name: "data", label: "DataFrame", type: "dataframe" },
      { name: "body", label: "鍝嶅簲浣?, type: "object" },
      { name: "headers", label: "鍝嶅簲澶?, type: "object" },
      { name: "statusCode", label: "鐘舵€佺爜", type: "number" },
    ],
    config: {
      url: {
        type: "string",
        label: "API鍦板潃",
        required: true,
        placeholder: "杈撳叆瀹屾暣鐨凙PI URL",
      },
      method: {
        type: "select",
        label: "璇锋眰鏂规硶",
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
        label: "璇锋眰澶?,
        placeholder: "娣诲姞HTTP璇锋眰澶?,
        description: '閿€煎鏍煎紡锛屽: {"Content-Type": "application/json"}',
      },
      params: {
        type: "textarea",
        label: "URL鍙傛暟",
        placeholder: "娣诲姞鏌ヨ鍙傛暟",
        description: 'URL鏌ヨ鍙傛暟锛屽: {"page": 1, "size": 10}',
      },
      body: {
        type: "textarea",
        label: "璇锋眰浣?,
        placeholder: "杈撳叆璇锋眰浣撳唴瀹癸紙JSON鏍煎紡锛?,
        description: "POST/PUT璇锋眰鐨勮姹備綋鏁版嵁",
        rows: 6,
      },
      timeout: {
        type: "number",
        label: "瓒呮椂鏃堕棿(ms)",
        default: 10000,
        min: 1000,
        max: 60000,
        description: "璇锋眰瓒呮椂鏃堕棿锛屽崟浣嶆绉?,
      },
      retry_times: {
        type: "number",
        label: "閲嶈瘯娆℃暟",
        default: 1,
        min: 1,
        max: 5,
        description: "璇锋眰澶辫触鏃剁殑閲嶈瘯娆℃暟",
      },
      auth_type: {
        type: "select",
        label: "璁よ瘉绫诲瀷",
        options: [
          { label: "鏃犺璇?, value: "none" },
          { label: "Bearer Token", value: "bearer" },
          { label: "Basic Auth", value: "basic" },
          { label: "API Key", value: "api_key" },
        ],
        default: "none",
        description: "API璁よ瘉鏂瑰紡",
      },
      auth_token: {
        type: "string",
        label: "璁よ瘉浠ょ墝",
        placeholder: "杈撳叆璁よ瘉浠ょ墝鎴朅PI瀵嗛挜",
        description: "鐢ㄤ簬Bearer Token鎴朅PI Key璁よ瘉",
      },
      response_format: {
        type: "select",
        label: "鍝嶅簲鏍煎紡",
        options: [
          { label: "JSON", value: "json" },
          { label: "鏂囨湰", value: "text" },
          { label: "XML", value: "xml" },
          { label: "CSV", value: "csv" },
        ],
        default: "json",
        description: "鏈熸湜鐨勫搷搴旀暟鎹牸寮?,
      },
      data_path: {
        type: "string",
        label: "鏁版嵁璺緞",
        placeholder: "濡? data.items 鎴?result.list",
        description: "浠庡搷搴斾腑鎻愬彇鏁版嵁鐨凧SON璺緞",
      },
    },
  },
  {
    type: "db_import",
    label: "鏁版嵁搴撳鍏?,
    icon: "Coin",
    category: NODE_CATEGORIES.DATA_IMPORT,
    color: "#52c41a",
    description: "浠庢暟鎹簱鏌ヨ鏁版嵁",
    inputs: [],
    outputs: [{ name: "data", label: "DataFrame", type: "dataframe" }],
    config: {
      connection_string: {
        type: "string",
        label: "杩炴帴瀛楃涓?,
        required: true,
      },
      query: { type: "textarea", label: "SQL鏌ヨ", required: true },
    },
  },
  
];

// 鏁版嵁澶勭悊鑺傜偣
export const DATA_PROCESS_NODES = [
  {
    type: "data_completion",
    label: "鏁版嵁琛ュ叏",
    icon: "Tools",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    description: "濉厖缂哄け鏁版嵁鍊?,
    inputs: [
      { name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" },
      { name: "columns", label: "澶勭悊鍒?, type: "dataframe" },
    ],
    outputs: [{ name: "data", label: "澶勭悊鍚庢暟鎹?, type: "dataframe" }],
    config: {
      method: {
        type: "select",
        label: "琛ュ叏鏂规硶",
        options: [
          { label: "鍧囧€?, value: "mean" },
          { label: "涓綅鏁?, value: "median" },
          { label: "浼楁暟", value: "mode" },
          { label: "甯告暟", value: "constant" },
        ],
        default: "mean",
      },
      columns: { type: "multiselect", label: "澶勭悊鍒? },
      fill_value: {
        type: "number",
        label: "濉厖鍊?,
        default: 0,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
    },
  },
  {
    type: "xy_split",
    label: "X-Y鍒嗙",
    icon: "Operation",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    description: "鍒嗙鐗瑰緛鏁版嵁鍜岀洰鏍囨暟鎹?,
    inputs: [{ name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" },{ name: "columns", label: "澶勭悊鍒?, type: "dataframe" }],
    outputs: [
      { name: "x_data", label: "鐗瑰緛鏁版嵁(X)", type: "dataframe" },
      { name: "y_data", label: "鐩爣鏁版嵁(Y)", type: "dataframe" },
    ],
    config: {
      target_columns: {
        type: "multiselect",
        label: "鐩爣鍒?Y)",
        required: true,
        description: "閫夋嫨浣滀负鐩爣鍙橀噺鐨勫垪"
      },
      feature_columns: {
        type: "multiselect",
        label: "鐗瑰緛鍒?X)",
        description: "閫夋嫨浣滀负鐗瑰緛鍙橀噺鐨勫垪锛岀暀绌哄垯鑷姩閫夋嫨闈炵洰鏍囧垪"
      },
      drop_na: {
        type: "boolean",
        label: "鍒犻櫎缂哄け鍊?,
        default: false,
        description: "鏄惁鍒犻櫎鍖呭惈缂哄け鍊肩殑琛?
      }
    },
  },
  {
    type: "data_cleaning",
    label: "鏁版嵁娓呮礂",
    icon: "Brush",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    description: "娓呮礂鍜岄澶勭悊鏁版嵁",
    inputs: [{ name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" }],
    outputs: [{ name: "data", label: "娓呮礂鍚庢暟鎹?, type: "dataframe" }],
    config: {
      remove_duplicates: {
        type: "boolean",
        label: "绉婚櫎閲嶅琛?,
        default: true,
      },
      remove_outliers: { type: "boolean", label: "绉婚櫎寮傚父鍊?, default: false },
      outlier_method: {
        type: "select",
        label: "寮傚父鍊兼娴嬫柟娉?,
        options: [
          { label: "鍥涘垎浣嶈窛娉?, value: "iqr" },
          { label: "Z鍒嗘暟娉?, value: "zscore" },
        ],
        default: "iqr",
      },
    },
  },
  {
    type: "train_test_split",
    label: "璁粌娴嬭瘯鍒嗗壊",
    icon: "Operation",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    inputs: [{ name: "X", label: "X", type: "array" },{ name: "y", label: "y", type: "array" }],
    outputs: [
      { name: "X_train", label: "璁粌X鏁版嵁", type: "array" },
      { name: "X_test", label: "娴嬭瘯X鏁版嵁", type: "array" },
      { name: "y_train", label: "璁粌y鏁版嵁", type: "array" },
      { name: "y_test", label: "娴嬭瘯y鏁版嵁", type: "array" },
    ],
    config: {
      test_size: {
        type: "number",
        label: "娴嬭瘯闆嗘瘮渚?,
        default: 0.2,
        min: 0.1,
        max: 0.9,
      },
      random_state: { type: "number", label: "闅忔満绉嶅瓙", default: 42 },
    },
  },
  {
    type: "data_normalization",
    label: "鏁版嵁鏍囧噯鍖?,
    icon: "ScaleToOriginal",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    inputs: [{ name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" }],
    outputs: [{ name: "scaler", label: "鏍囧噯鍖栧櫒", type: "scaler" }],
    config: {
      method: {
        type: "select",
        label: "鏍囧噯鍖栨柟娉?,
        options: [
          { label: "Z-score鏍囧噯鍖?, value: "zscore" },
          { label: "Min-Max鏍囧噯鍖?, value: "minmax" },
          { label: "鍗曚綅鍚戦噺鏍囧噯鍖?, value: "unit_vector" },
          { label: "椴佹鏍囧噯鍖?, value: "robust" },
        ],
        default: "zscore",
        description: "閫夋嫨鏁版嵁鏍囧噯鍖栫殑鏂规硶"
      },
      columns: {
        type: "multiselect",
        label: "鏍囧噯鍖栧垪",
        description: "閫夋嫨闇€瑕佹爣鍑嗗寲鐨勫垪锛岀暀绌哄垯澶勭悊鎵€鏈夋暟鍊煎垪"
      },
      feature_range: {
        type: "string",
        label: "鐗瑰緛鑼冨洿",
        default: "0,1",
        description: "Min-Max鏍囧噯鍖栫殑鐩爣鑼冨洿锛屾牸寮忥細min,max"
      },
      with_mean: {
        type: "boolean",
        label: "涓績鍖?,
        default: true,
        description: "鏄惁鍑忓幓鍧囧€硷紙閫傜敤浜庨瞾妫掓爣鍑嗗寲锛?
      },
      with_std: {
        type: "boolean",
        label: "缂╂斁",
        default: true,
        description: "鏄惁闄や互鏍囧噯宸紙閫傜敤浜庨瞾妫掓爣鍑嗗寲锛?
      }
    },
  },
  {
    type: "apply_scaler",
    label: "搴旂敤鏍囧噯鍖栧櫒",
    icon: "Operation",
    category: NODE_CATEGORIES.DATA_PROCESS,
    color: "#1890ff",
    inputs: [
      { name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" },
      { name: "scaler", label: "鏍囧噯鍖栧櫒", type: "scaler" }
    ],
    outputs: [{ name: "data", label: "鏍囧噯鍖栨暟鎹?, type: "dataframe" }],
    config: {
      fit_transform: {
        type: "boolean",
        label: "鎷熷悎骞惰浆鎹?,
        default: true,
        description: "鏄惁鍏堟嫙鍚堟爣鍑嗗寲鍣ㄥ啀杞崲鏁版嵁锛堣缁冩椂浣跨敤锛?
      },
      transform_only: {
        type: "boolean",
        label: "浠呰浆鎹?,
        default: false,
        description: "浠呬娇鐢ㄥ凡鎷熷悎鐨勬爣鍑嗗寲鍣ㄨ浆鎹㈡暟鎹紙娴嬭瘯鏃朵娇鐢級"
      }
    },
  },
];

// 鏈哄櫒瀛︿範妯″瀷鑺傜偣
export const MODEL_NODES = [
  {
    type: "pca",
    label: "PCA闄嶇淮",
    icon: "Histogram",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    inputs: [{ name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" }],
    outputs: [
      { name: "data", label: "闄嶇淮鏁版嵁", type: "dataframe" },
      { name: "model", label: "PCA妯″瀷", type: "model" },
    ],
    config: {
      n_components: {
        type: "number",
        label: "涓绘垚鍒嗘暟閲?,
        default: 2,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      whiten: { type: "boolean", label: "鐧藉寲", default: false },
    },
  },
  {
    type: "pls",
    label: "PLS鍥炲綊",
    icon: "TrendCharts",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    inputs: [{ name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" }],
    outputs: [{ name: "model", label: "PLS妯″瀷", type: "model" }],
    config: {
      n_components: {
        type: "number",
        label: "鎴愬垎鏁伴噺",
        default: 2,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      target_column: { type: "select", label: "鐩爣鍒?, required: true },
    },
  },
  {
    type: "decision_tree",
    label: "鍐崇瓥鏍?,
    icon: "Share",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    inputs: [{ name: "data", label: "璁粌鏁版嵁", type: "dataframe" }],
    outputs: [{ name: "model", label: "鍐崇瓥鏍戞ā鍨?, type: "model" }],
    config: {
      target_column: { type: "select", label: "鐩爣鍒?, required: true },
      task_type: {
        type: "select",
        label: "浠诲姟绫诲瀷",
        options: [
          { label: "鍥炲綊", value: "regression" },
          { label: "鍒嗙被", value: "classification" },
        ],
        default: "regression",
      },
      max_depth: {
        type: "number",
        label: "鏈€澶ф繁搴?,
        default: null,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      min_samples_split: {
        type: "number",
        label: "鏈€灏忓垎鍓叉牱鏈暟",
        default: 2,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      random_state: { type: "number", label: "闅忔満绉嶅瓙", default: 42 },
    },
  },
  {
    type: "random_forest",
    label: "闅忔満妫灄",
    icon: "Grid",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    description: "闅忔満妫灄妯″瀷璁粌",
    inputs: [{ name: "data", label: "璁粌鏁版嵁", type: "dataframe" }],
    outputs: [{ name: "model", label: "闅忔満妫灄妯″瀷", type: "model" }],
    config: {
      target_column: { type: "select", label: "鐩爣鍒?, required: true },
      task_type: {
        type: "select",
        label: "浠诲姟绫诲瀷",
        options: [
          { label: "鍥炲綊", value: "regression" },
          { label: "鍒嗙被", value: "classification" },
        ],
        default: "regression",
      },
      n_estimators: {
        type: "number",
        label: "鏍戠殑鏁伴噺",
        default: 100,
        min: 1,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      max_depth: {
        type: "number",
        label: "鏈€澶ф繁搴?,
        default: null,
        connectable: true,
        acceptedTypes: ["number", "optimization_result"],
      },
      random_state: { type: "number", label: "闅忔満绉嶅瓙", default: 42 },
    },
  },
  {
    type: "sarima",
    label: "SARIMA鏃跺簭",
    icon: "DataLine",
    category: NODE_CATEGORIES.MODEL,
    color: "#722ed1",
    inputs: [{ name: "data", label: "鏃跺簭鏁版嵁", type: "dataframe" }],
    outputs: [{ name: "model", label: "SARIMA妯″瀷", type: "model" }],
    config: {
      target_column: { type: "select", label: "鐩爣鍒?, required: true },
      order: { type: "string", label: "ARIMA闃舵暟(p,d,q)", default: "(1,1,1)" },
      seasonal_order: {
        type: "string",
        label: "瀛ｈ妭闃舵暟(P,D,Q,s)",
        default: "(1,1,1,12)",
      },
    },
  },
];

// 浼樺寲绠楁硶鑺傜偣
export const OPTIMIZE_NODES = [
  {
    type: "differential_evolution",
    label: "宸垎杩涘寲",
    icon: "Promotion",
    category: NODE_CATEGORIES.OPTIMIZE,
    color: "#fa8c16",
    description: "宸垎杩涘寲绠楁硶浼樺寲",
    inputs: [{ name: "model", label: "棰勬祴妯″瀷", type: "model" }],
    outputs: [
      { name: "result", label: "浼樺寲缁撴灉", type: "optimization_result" },
    ],
    config: {
      bounds: { type: "array", label: "鍙橀噺杈圭晫", required: true },
      objective_function: {
        type: "select",
        label: "鐩爣鍑芥暟",
        options: [
          { label: "鏈€灏忓寲", value: "minimize" },
          { label: "鏈€澶у寲", value: "maximize" },
        ],
        default: "minimize",
      },
      maxiter: { type: "number", label: "鏈€澶ц凯浠ｆ鏁?, default: 1000, min: 1 },
      popsize: { type: "number", label: "绉嶇兢澶у皬", default: 15, min: 3 },
      constraints: { type: "array", label: "绾︽潫鏉′欢" },
    },
  },
  {
    type: "slsqp",
    label: "SLSQP浼樺寲",
    icon: "Aim",
    category: NODE_CATEGORIES.OPTIMIZE,
    color: "#fa8c16",
    description: "搴忓垪鏈€灏忎簩涔樿鍒掍紭鍖栫畻娉?,
    inputs: [{ name: "model", label: "棰勬祴妯″瀷", type: "model" }],
    outputs: [
      { name: "result", label: "浼樺寲缁撴灉", type: "optimization_result" },
    ],
    config: {
      initial_guess: { type: "array", label: "鍒濆鐚滄祴鍊?, required: true },
      bounds: { type: "array", label: "鍙橀噺杈圭晫", required: true },
      constraints: { type: "array", label: "绾︽潫鏉′欢" },
      maxiter: { type: "number", label: "鏈€澶ц凯浠ｆ鏁?, default: 100 },
    },
  },
];

// 鏁版嵁鍙鍖栬妭鐐?
export const VISUALIZATION_NODES = [
  {
    type: "table_view",
    label: "琛ㄦ牸灞曠ず",
    icon: "Grid",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "浠ヨ〃鏍煎舰寮忓睍绀烘暟鎹?,
    inputs: [{ name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" }],
    outputs: [],
    config: {
      max_rows: { type: "number", label: "鏈€澶ф樉绀鸿鏁?, default: 100 },
      columns: { type: "multiselect", label: "鏄剧ず鍒? },
    },
  },
  {
    type: "chart_view",
    label: "鍥捐〃灞曠ず",
    icon: "DataAnalysis",
    category: NODE_CATEGORIES.VISUALIZATION,
    color: "#eb2f96",
    description: "鐢熸垚鍚勭绫诲瀷鐨勬暟鎹浘琛?,
    inputs: [{ name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" }],
    outputs: [],
    config: {
      chart_type: {
        type: "select",
        label: "鍥捐〃绫诲瀷",
        options: [
          { label: "鎶樼嚎鍥?, value: "line" },
          { label: "鏌辩姸鍥?, value: "bar" },
          { label: "鏁ｇ偣鍥?, value: "scatter" },
          { label: "鐩存柟鍥?, value: "histogram" },
        ],
        default: "line",
      },
      x_column: { type: "select", label: "X杞村垪" },
      y_column: { type: "select", label: "Y杞村垪" },
      title: { type: "string", label: "鍥捐〃鏍囬" },
    },
  },
];

// 棰勬祴鑺傜偣
export const PREDICTION_NODES = [
  {
    type: "predict_data",
    label: "棰勬祴鏁版嵁",
    icon: "TrendCharts",
    category: NODE_CATEGORIES.PREDICTION,
    color: "#13c2c2",
    description: "浣跨敤妯″瀷杩涜鏁版嵁棰勬祴",
    inputs: [
      { name: "model", label: "棰勬祴妯″瀷", type: "model" },
      { name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" }
    ],
    outputs: [{ name: "predictions", label: "棰勬祴缁撴灉", type: "dataframe" }],
    config: {
      output_column: {
        type: "string",
        label: "杈撳嚭鍒楀悕",
        default: "prediction",
        description: "棰勬祴缁撴灉鐨勫垪鍚?
      },
      include_probability: {
        type: "boolean",
        label: "鍖呭惈姒傜巼",
        default: false,
        description: "瀵逛簬鍒嗙被浠诲姟锛屾槸鍚﹁緭鍑洪娴嬫鐜?
      }
    },
  },
  {
    type: "field_transform",
    label: "瀛楁杞崲",
    icon: "Switch",
    category: NODE_CATEGORIES.PREDICTION,
    color: "#13c2c2",
    description: "鍩轰簬瀛楀吀鏄犲皠杩涜瀛楁鍊艰浆鎹?,
    inputs: [{ name: "data", label: "杈撳叆鏁版嵁", type: "dataframe" }],
    outputs: [{ name: "data", label: "杞崲鍚庢暟鎹?, type: "dataframe" }],
    config: {
      target_column: {
        type: "select",
        label: "鐩爣鍒?,
        required: true,
        description: "闇€瑕佽繘琛屽瓧娈佃浆鎹㈢殑鍒?
      },
      mapping_type: {
        type: "select",
        label: "鏄犲皠绫诲瀷",
        options: [
          { label: "鍊煎埌鏍囩", value: "value_to_label" },
          { label: "鏍囩鍒板€?, value: "label_to_value" }
        ],
        default: "value_to_label",
        description: "杞崲鏂瑰悜"
      },
      mapping_dict: {
        type: "textarea",
        label: "鏄犲皠瀛楀吀",
        required: true,
        placeholder: '{"0": "绫诲埆A", "1": "绫诲埆B", "2": "绫诲埆C"}',
        description: "JSON鏍煎紡鐨勬槧灏勫瓧鍏革紝瀹氫箟鍊间笌鏍囩鐨勫搴斿叧绯?
      },
      output_column: {
        type: "string",
        label: "杈撳嚭鍒楀悕",
        description: "杞崲鍚庣殑鍒楀悕锛岀暀绌哄垯瑕嗙洊鍘熷垪"
      }
    },
  },
];

// 鍔犺浇鑺傜偣
export const LOADING_NODES = [
  {
    type: "load_model",
    label: "鍔犺浇妯″瀷",
    icon: "FolderOpen",
    category: NODE_CATEGORIES.LOADING,
    color: "#52c41a",
    description: "浠庢枃浠跺姞杞藉凡淇濆瓨鐨勬満鍣ㄥ涔犳ā鍨?,
    inputs: [],
    outputs: [{ name: "model", label: "鍔犺浇鐨勬ā鍨?, type: "model" }],
    config: {
      model_path: {
        type: "file",
        label: "妯″瀷鏂囦欢璺緞",
        required: true,
        accept: ".pkl,.joblib,.h5,.pt,.pth",
        description: "鏀寔鐨勬ā鍨嬫枃浠舵牸寮忥細pkl, joblib, h5, pt, pth"
      },
      model_type: {
        type: "select",
        label: "妯″瀷绫诲瀷",
        options: [
          { label: "Scikit-learn", value: "sklearn" },
          { label: "TensorFlow/Keras", value: "tensorflow" },
          { label: "PyTorch", value: "pytorch" },
          { label: "XGBoost", value: "xgboost" },
          { label: "LightGBM", value: "lightgbm" },
          { label: "鍏朵粬", value: "other" }
        ],
        default: "sklearn",
        description: "閫夋嫨妯″瀷鐨勬鏋剁被鍨?
      },
      model_name: {
        type: "string",
        label: "妯″瀷鍚嶇О",
        description: "涓哄姞杞界殑妯″瀷鎸囧畾涓€涓悕绉?
      },
      preprocessing_info: {
        type: "textarea",
        label: "棰勫鐞嗕俊鎭?,
        placeholder: '{"scaler_path": "path/to/scaler.pkl", "feature_names": ["col1", "col2"]}',
        description: "JSON鏍煎紡鐨勯澶勭悊淇℃伅锛屽鏍囧噯鍖栧櫒璺緞銆佺壒寰佸悕绉扮瓑"
      }
    },
  },
];

// 璇勪及鑺傜偣
export const EVALUATION_NODES = [
  {
    type: "model_evaluation",
    label: "妯″瀷璇勪及",
    icon: "DataAnalysis",
    category: NODE_CATEGORIES.EVALUATION,
    color: "#f5222d",
    description: "璁＄畻妯″瀷棰勬祴鐨勫悇绉嶈瘎浼版寚鏍?,
    inputs: [
      { name: "y_true", label: "鐪熷疄鍊?, type: "dataframe" },
      { name: "y_pred", label: "棰勬祴鍊?, type: "dataframe" }
    ],
    outputs: [{ name: "metrics", label: "璇勪及鎸囨爣", type: "object" }],
    config: {
      task_type: {
        type: "select",
        label: "浠诲姟绫诲瀷",
        options: [
          { label: "鍥炲綊", value: "regression" },
          { label: "浜屽垎绫?, value: "binary_classification" },
          { label: "澶氬垎绫?, value: "multiclass_classification" }
        ],
        default: "regression",
        description: "閫夋嫨璇勪及浠诲姟鐨勭被鍨?
      },
      metrics: {
        type: "multiselect",
        label: "璇勪及鎸囨爣",
        options: [
          { label: "鍧囨柟璇樊(MSE)", value: "mse" },
          { label: "鍧囨柟鏍硅宸?RMSE)", value: "rmse" },
          { label: "骞冲潎缁濆璇樊(MAE)", value: "mae" },
          { label: "R虏鍐冲畾绯绘暟", value: "r2" },
          { label: "鍑嗙‘鐜?Accuracy)", value: "accuracy" },
          { label: "绮剧‘鐜?Precision)", value: "precision" },
          { label: "鍙洖鐜?Recall)", value: "recall" },
          { label: "F1鍒嗘暟", value: "f1" },
          { label: "AUC-ROC", value: "auc_roc" }
        ],
        default: ["mse", "rmse", "mae", "r2"],
        description: "閫夋嫨瑕佽绠楃殑璇勪及鎸囨爣"
      }
    },
  },
  {
    type: "confusion_matrix",
    label: "娣锋穯鐭╅樀",
    icon: "Grid",
    category: NODE_CATEGORIES.EVALUATION,
    color: "#f5222d",
    description: "鐢熸垚鍒嗙被妯″瀷鐨勬贩娣嗙煩闃?,
    inputs: [
      { name: "y_true", label: "鐪熷疄鍊?, type: "dataframe" },
      { name: "y_pred", label: "棰勬祴鍊?, type: "dataframe" }
    ],
    outputs: [
      { name: "matrix", label: "娣锋穯鐭╅樀", type: "dataframe" },
      { name: "visualization", label: "鍙鍖?, type: "object" }
    ],
    config: {
      normalize: {
        type: "select",
        label: "鏍囧噯鍖栨柟寮?,
        options: [
          { label: "鏃犳爣鍑嗗寲", value: "none" },
          { label: "鎸夌湡瀹炲€兼爣鍑嗗寲", value: "true" },
          { label: "鎸夐娴嬪€兼爣鍑嗗寲", value: "pred" },
          { label: "鎸夋€绘暟鏍囧噯鍖?, value: "all" }
        ],
        default: "none",
        description: "娣锋穯鐭╅樀鐨勬爣鍑嗗寲鏂瑰紡"
      },
      class_labels: {
        type: "string",
        label: "绫诲埆鏍囩",
        placeholder: "绫诲埆A,绫诲埆B,绫诲埆C",
        description: "鐢ㄩ€楀彿鍒嗛殧鐨勭被鍒爣绛撅紝鐣欑┖鍒欒嚜鍔ㄦ帹鏂?
      }
    },
  },
  {
    type: "classification_report",
    label: "鍒嗙被鎶ュ憡",
    icon: "FileText",
    category: NODE_CATEGORIES.EVALUATION,
    color: "#f5222d",
    description: "鐢熸垚璇︾粏鐨勫垎绫绘€ц兘鎶ュ憡",
    inputs: [
      { name: "y_true", label: "鐪熷疄鍊?, type: "dataframe" },
      { name: "y_pred", label: "棰勬祴鍊?, type: "dataframe" }
    ],
    outputs: [{ name: "report", label: "鍒嗙被鎶ュ憡", type: "dataframe" }],
    config: {
      target_names: {
        type: "string",
        label: "鐩爣绫诲埆鍚嶇О",
        placeholder: "绫诲埆A,绫诲埆B,绫诲埆C",
        description: "鐢ㄩ€楀彿鍒嗛殧鐨勭被鍒悕绉?
      },
      digits: {
        type: "number",
        label: "灏忔暟浣嶆暟",
        default: 2,
        min: 0,
        max: 10,
        description: "鎶ュ憡涓暟鍊肩殑灏忔暟浣嶆暟"
      }
    },
  },
  {
    type: "roc_curve",
    label: "ROC鏇茬嚎",
    icon: "DataLine",
    category: NODE_CATEGORIES.EVALUATION,
    color: "#f5222d",
    description: "缁樺埗ROC鏇茬嚎骞惰绠桝UC鍊?,
    inputs: [
      { name: "y_true", label: "鐪熷疄鍊?, type: "dataframe" },
      { name: "y_score", label: "棰勬祴姒傜巼", type: "dataframe" }
    ],
    outputs: [
      { name: "roc_data", label: "ROC鏁版嵁", type: "dataframe" },
      { name: "auc_score", label: "AUC鍒嗘暟", type: "number" }
    ],
    config: {
      pos_label: {
        type: "string",
        label: "姝ｇ被鏍囩",
        description: "浜屽垎绫讳腑鐨勬绫绘爣绛撅紝鐣欑┖鍒欒嚜鍔ㄦ帹鏂?
      },
      drop_intermediate: {
        type: "boolean",
        label: "鍒犻櫎涓棿鐐?,
        default: true,
        description: "鏄惁鍒犻櫎ROC鏇茬嚎涓婄殑涓棿鐐逛互鍑忓皯鏁版嵁閲?
      }
    },
  },
];
  
// 鎵€鏈夎妭鐐圭被鍨?
export const ALL_NODE_TYPES = [
  ...DATA_IMPORT_NODES,
  ...DATA_PROCESS_NODES,
  ...MODEL_NODES,
  ...OPTIMIZE_NODES,
  ...VISUALIZATION_NODES,
  ...PREDICTION_NODES,
  ...LOADING_NODES,
  ...EVALUATION_NODES,
];

// 鎸夊垎绫荤粍缁囩殑鑺傜偣闆嗗悎
export const NODES_BY_CATEGORY = {
  [NODE_CATEGORIES.DATA_IMPORT]: DATA_IMPORT_NODES,
  [NODE_CATEGORIES.DATA_PROCESS]: DATA_PROCESS_NODES,
  [NODE_CATEGORIES.MODEL]: MODEL_NODES,
  [NODE_CATEGORIES.OPTIMIZE]: OPTIMIZE_NODES,
  [NODE_CATEGORIES.VISUALIZATION]: VISUALIZATION_NODES,
  [NODE_CATEGORIES.PREDICTION]: PREDICTION_NODES,
  [NODE_CATEGORIES.LOADING]: LOADING_NODES,
  [NODE_CATEGORIES.EVALUATION]: EVALUATION_NODES,
};

// 鑾峰彇鎵€鏈夊垎绫荤殑閿€?
export const ALL_CATEGORIES = Object.keys(NODE_CATEGORIES).map(key => NODE_CATEGORIES[key]);}

// 鏍规嵁绫诲瀷鑾峰彇鑺傜偣瀹氫箟
export function getNodeDefinition(nodeType) {
  return ALL_NODE_TYPES.find((node) => node.type === nodeType);
}

// 鏍规嵁鍒嗙被鑾峰彇鑺傜偣
export function getNodesByCategory(category) {
  return ALL_NODE_TYPES.filter((node) => node.category === category);
}

// 鐢熸垚鍞竴ID
export function generateNodeId() {
  return "node_" + Date.now() + "_" + Math.random().toString(36).substr(2, 9);
}

