# API 接口封装说明

本目录包含了前端与后端API交互的所有接口封装。

## 文件结构

```
apis/
├── index.js              # 统一导出文件
├── dataApi.js            # 数据相关API
├── flowApi.js            # 流程相关API
├── modelApi.js           # 模型相关API
├── optimizeApi.js        # 优化算法相关API
├── visualizationApi.js   # 可视化相关API
└── README.md             # 本说明文件
```

## 使用方法

### 1. 导入API

```javascript
// 导入所有API
import { api } from '@/apis';

// 或者导入特定的API模块
import { dataApi, flowApi, modelApi } from '@/apis';
```

### 2. 数据相关操作

```javascript
// 导入Excel文件
const result = await api.data.importExcel(file, {
  sheet_name: 'Sheet1',
  header_row: 0
});

// 获取数据预览
const preview = await api.data.getDataPreview(dataId, 10);

// 数据清洗
const cleaned = await api.data.dataCleaning(dataId, operations);
```

### 3. 流程相关操作

```javascript
// 执行单个节点
const result = await api.flow.executeNode(nodeData, inputData);

// 保存流程
const saved = await api.flow.saveFlow(flowName, flowData, description);

// 执行完整流程
const executed = await api.flow.executeFlow(flowData);
```

### 4. 模型相关操作

```javascript
// 训练PCA模型
const model = await api.model.pca.train(dataId, {
  n_components: 2,
  feature_columns: ['col1', 'col2']
});

// 训练随机森林
const rf = await api.model.randomForest.train(dataId, targetColumn, {
  n_estimators: 100,
  max_depth: 10
});
```

### 5. 优化算法操作

```javascript
// 差分进化优化
const optimized = await api.optimize.differentialEvolution.optimize(modelId, {
  bounds: [[0, 1], [0, 1]],
  objective_function: 'minimize'
});

// 网格搜索
const gridResult = await api.optimize.gridSearch.optimize(modelId, paramGrid);
```

### 6. 可视化操作

```javascript
// 生成折线图
const chart = await api.visualization.charts.lineChart(dataId, {
  x_column: 'date',
  y_columns: ['value1', 'value2'],
  title: '时间序列图'
});

// 特征重要性图
const importance = await api.visualization.ml.featureImportance(modelId);
```

## 错误处理

所有API调用都会自动处理错误，并通过Element Plus的消息组件显示错误信息。你也可以使用try-catch来处理特定的错误：

```javascript
try {
  const result = await api.data.importExcel(file);
  // 处理成功结果
} catch (error) {
  // 处理错误
  console.error('文件导入失败:', error);
}
```

## 响应格式

所有API响应都遵循统一的格式：

```javascript
{
  success: true,        // 是否成功
  data: {...},         // 响应数据
  error: null          // 错误信息（如果有）
}
```

## 文件上传

对于文件上传操作，使用FormData格式：

```javascript
// Excel文件上传
const file = event.target.files[0];
const result = await api.data.importExcel(file, {
  sheet_name: 'Sheet1'
});
```

## 配置

所有API请求的基础配置在 `utils/request.js` 中设置：

- 基础URL: `http://localhost:5000`
- 超时时间: 30秒
- 自动错误处理
- 请求/响应拦截器

## 开发调试

在开发环境中，可以使用 `utils/apiTest.js` 中的测试函数来验证API连接：

```javascript
import { runAllTests } from '@/utils/apiTest';

// 运行所有API测试
runAllTests();
```

## 注意事项

1. 确保后端服务器在 `http://localhost:5000` 运行
2. 所有API调用都是异步的，需要使用 `await` 或 `.then()`
3. 文件上传有大小限制，具体限制由后端配置决定
4. 某些操作（如模型训练）可能需要较长时间，请耐心等待