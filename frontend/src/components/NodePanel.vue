<template>
  <div class="node-panel">
    <div class="panel-header">
      <h3>节点库</h3>
      <el-input
        v-model="searchText"
        placeholder="搜索节点..."
        :prefix-icon="Search"
        size="small"
        clearable
      />
    </div>

    <div class="panel-content">
      <!-- 数据导入节点 -->
      <div class="node-category" v-if="filteredDataImportNodes.length > 0">
        <div class="category-header" @click="toggleCategory('dataImport')">
          <el-icon>▼</el-icon>
          <el-icon class="category-icon">📥</el-icon>
          <span>数据导入</span>
          <span class="node-count">({{ filteredDataImportNodes.length }})</span>
        </div>
        <div class="category-content" v-show="categoryExpanded.dataImport">
          <div
            v-for="node in filteredDataImportNodes"
            :key="node.type"
            class="node-item"
            :draggable="true"
            @dragstart="handleDragStart($event, node)"
            @click="addNodeToCanvas(node, $event)"
          >
            <el-icon class="node-icon">📄</el-icon>
            <div class="node-info">
              <span class="node-label">{{ node.label }}</span>
              <span class="node-desc">{{ getNodeDescription(node.type) }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 数据处理节点 -->
      <div class="node-category" v-if="filteredDataProcessNodes.length > 0">
        <div class="category-header" @click="toggleCategory('dataProcess')">
          <el-icon>▼</el-icon>
          <el-icon class="category-icon">🔧</el-icon>
          <span>数据处理</span>
          <span class="node-count"
            >({{ filteredDataProcessNodes.length }})</span
          >
        </div>
        <div class="category-content" v-show="categoryExpanded.dataProcess">
          <div
            v-for="node in filteredDataProcessNodes"
            :key="node.type"
            class="node-item"
            :draggable="true"
            @dragstart="handleDragStart($event, node)"
            @click="addNodeToCanvas(node, $event)"
          >
            <el-icon class="node-icon">🔧</el-icon>
            <div class="node-info">
              <span class="node-label">{{ node.label }}</span>
              <span class="node-desc">{{ getNodeDescription(node.type) }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 机器学习模型节点 -->
      <div class="node-category" v-if="filteredModelNodes.length > 0">
        <div class="category-header" @click="toggleCategory('model')">
          <el-icon>▼</el-icon>
          <el-icon class="category-icon">🧠</el-icon>
          <span>机器学习模型</span>
          <span class="node-count">({{ filteredModelNodes.length }})</span>
        </div>
        <div class="category-content" v-show="categoryExpanded.model">
          <div
            v-for="node in filteredModelNodes"
            :key="node.type"
            class="node-item"
            :draggable="true"
            @dragstart="handleDragStart($event, node)"
            @click="addNodeToCanvas(node, $event)"
          >
            <el-icon class="node-icon">🧠</el-icon>
            <div class="node-info">
              <span class="node-label">{{ node.label }}</span>
              <span class="node-desc">{{ getNodeDescription(node.type) }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 优化算法节点 -->
      <div class="node-category" v-if="filteredOptimizeNodes.length > 0">
        <div class="category-header" @click="toggleCategory('optimize')">
          <el-icon>▼</el-icon>
          <el-icon class="category-icon">⚡</el-icon>
          <span>优化算法</span>
          <span class="node-count">({{ filteredOptimizeNodes.length }})</span>
        </div>
        <div class="category-content" v-show="categoryExpanded.optimize">
          <div
            v-for="node in filteredOptimizeNodes"
            :key="node.type"
            class="node-item"
            :draggable="true"
            @dragstart="handleDragStart($event, node)"
            @click="addNodeToCanvas(node, $event)"
          >
            <el-icon class="node-icon">⚡</el-icon>
            <div class="node-info">
              <span class="node-label">{{ node.label }}</span>
              <span class="node-desc">{{ getNodeDescription(node.type) }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 数据可视化节点 -->
      <div class="node-category" v-if="filteredVisualizationNodes.length > 0">
        <div class="category-header" @click="toggleCategory('visualization')">
          <el-icon>▼</el-icon>
          <el-icon class="category-icon">📊</el-icon>
          <span>数据可视化</span>
          <span class="node-count"
            >({{ filteredVisualizationNodes.length }})</span
          >
        </div>
        <div class="category-content" v-show="categoryExpanded.visualization">
          <div
            v-for="node in filteredVisualizationNodes"
            :key="node.type"
            class="node-item"
            :draggable="true"
            @dragstart="handleDragStart($event, node)"
            @click="addNodeToCanvas(node, $event)"
          >
            <el-icon class="node-icon">📊</el-icon>
            <div class="node-info">
              <span class="node-label">{{ node.label }}</span>
              <span class="node-desc">{{ getNodeDescription(node.type) }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from "vue";
import {
  Search,
  ArrowDown,
  ArrowRight,
  Upload,
  Tools,
  Cpu,
  Promotion,
  DataAnalysis,
} from "@element-plus/icons-vue";
import {
  DATA_IMPORT_NODES,
  DATA_PROCESS_NODES,
  MODEL_NODES,
  OPTIMIZE_NODES,
  VISUALIZATION_NODES,
} from "@/utils/nodeTypes";

const emit = defineEmits(["add-node"]);

// 搜索文本
const searchText = ref("");

// 分类展开状态
const categoryExpanded = reactive({
  dataImport: true,
  dataProcess: true,
  model: true,
  optimize: true,
  visualization: true,
});

// 节点描述映射
const nodeDescriptions = {
  csv_import: "导入CSV格式数据文件",
  excel_import: "导入Excel格式数据文件",
  api_import: "从API接口获取数据",
  db_import: "从数据库查询数据",
  data_completion: "填充缺失数据值",
  data_cleaning: "清洗和预处理数据",
  train_test_split: "分割训练和测试数据集",
  pca: "主成分分析降维",
  pls: "偏最小二乘回归",
  decision_tree: "决策树分类/回归",
  random_forest: "随机森林集成学习",
  sarima: "季节性ARIMA时序模型",
  differential_evolution: "差分进化全局优化",
  slsqp: "序列最小二乘规划优化",
  table_view: "表格形式展示数据",
  chart_view: "图表可视化数据",
};

// 过滤后的节点列表
const filteredDataImportNodes = computed(() => {
  return filterNodes(DATA_IMPORT_NODES);
});

const filteredDataProcessNodes = computed(() => {
  return filterNodes(DATA_PROCESS_NODES);
});

const filteredModelNodes = computed(() => {
  return filterNodes(MODEL_NODES);
});

const filteredOptimizeNodes = computed(() => {
  return filterNodes(OPTIMIZE_NODES);
});

const filteredVisualizationNodes = computed(() => {
  return filterNodes(VISUALIZATION_NODES);
});

// 过滤节点函数
const filterNodes = (nodes) => {
  if (!searchText.value.trim()) {
    return nodes;
  }

  const search = searchText.value.toLowerCase();
  return nodes.filter(
    (node) =>
      node.label.toLowerCase().includes(search) ||
      node.type.toLowerCase().includes(search) ||
      getNodeDescription(node.type).toLowerCase().includes(search),
  );
};

// 获取节点描述
const getNodeDescription = (nodeType) => {
  return nodeDescriptions[nodeType] || "";
};

// 切换分类展开状态
const toggleCategory = (category) => {
  categoryExpanded[category] = !categoryExpanded[category];
};

// 处理拖拽开始
const handleDragStart = (event, node) => {
  event.dataTransfer.setData("application/json", JSON.stringify(node));
  event.dataTransfer.effectAllowed = "copy";
};

// 添加节点到画布
const addNodeToCanvas = (node, event) => {
  const position = {
    x: event.clientX,
    y: event.clientY,
  };
  emit("add-node", node, position);
};
</script>

<style scoped>
.node-panel {
  height: 100%;
  background: #2a2a2a;
  border-right: 1px solid #404040;
  display: flex;
  flex-direction: column;
}

.panel-header {
  padding: 15px;
  border-bottom: 1px solid #404040;
  background: #333333;
}

.panel-header h3 {
  margin: 0 0 10px 0;
  font-size: 16px;
  color: #ffffff;
}

.panel-content {
  flex: 1;
  overflow-y: auto;
  padding: 5px 0;
}

.node-category {
  margin-bottom: 2px;
  background: #2a2a2a;
}

.category-header {
  display: flex;
  align-items: center;
  padding: 10px 15px;
  cursor: pointer;
  background: #333333;
  border-bottom: 1px solid #404040;
}

.category-header:hover {
  background: #404040;
}

.category-icon {
  margin: 0 8px 0 5px;
  color: #00d4ff;
}

.category-header span {
  color: #ffffff;
}

.node-count {
  margin-left: auto;
  font-size: 12px;
  color: #aaaaaa;
}

.category-content {
  background: #2a2a2a;
}

.node-item {
  display: flex;
  align-items: center;
  padding: 8px 15px;
  cursor: pointer;
  border-bottom: 1px solid #404040;
  user-select: none;
}

.node-item:hover {
  background: #404040;
}

.node-icon {
  margin-right: 10px;
  font-size: 16px;
  color: #00d4ff;
}

.node-info {
  flex: 1;
}

.node-label {
  display: block;
  font-size: 14px;
  color: #ffffff;
  margin-bottom: 2px;
}

.node-desc {
  display: block;
  font-size: 12px;
  color: #aaaaaa;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.node-item[draggable="true"]:hover {
  cursor: grab;
}

.node-item[draggable="true"]:active {
  cursor: grabbing;
}
</style>
