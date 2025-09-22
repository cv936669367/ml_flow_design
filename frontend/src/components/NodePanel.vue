<template>
  <div class="node-panel">
    <div class="panel-header">
      <h3>节点库</h3>
      <el-input v-model="searchText" placeholder="搜索节点..." :prefix-icon="Search" size="small" clearable />
    </div>

    <div class="panel-content">
      <!-- 动态生成所有节点分类 -->
      <div v-for="category in ALL_CATEGORIES" :key="category" class="node-category">
        <div class="category-header" @click="toggleCategory(category)">
          <el-icon>▼</el-icon>
          <el-icon class="category-icon">{{ CATEGORY_CONFIG[category].icon }}</el-icon>
          <span>{{ CATEGORY_CONFIG[category].label }}</span>
          <span class="node-count">({{ filteredNodesByCategory[category]?.length || 0 }})</span>
        </div>
        <div class="category-content" v-show="categoryExpanded[category]">
          <div v-for="node in filteredNodesByCategory[category]" :key="node.type" class="node-item" :draggable="true"
            @dragstart="handleDragStart($event, node)">
            <!-- 优先使用SVG图标，如果没有则使用分类图标 -->
            <div v-if="getNodeSvgIcon(node.type)" class="node-icon svg-icon" v-html="getNodeSvgIcon(node.type)"></div>
            <el-icon v-else class="node-icon">{{ CATEGORY_CONFIG[category].nodeIcon }}</el-icon>
            <div class="node-info">
              <span class="node-label">{{ node.label }}</span>
              <span class="node-desc">{{ node.description || '暂无描述' }}</span>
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
  CATEGORY_CONFIG,
  NODES_BY_CATEGORY,
  ALL_CATEGORIES,
} from "../utils/nodeTypes";
import { SVG_ICON_LIBRARY, NODE_TYPE_TO_SVG_ICON } from "../utils/svgIconLibrary";

const emit = defineEmits(["add-node"]);

// 搜索文本
const searchText = ref("");

// 动态生成分类展开状态
const categoryExpanded = reactive(
  Object.fromEntries(
    ALL_CATEGORIES.map(category => [category, CATEGORY_CONFIG[category].expanded])
  )
);



// 通用的节点过滤函数
const getFilteredNodes = (category) => {
  const nodes = NODES_BY_CATEGORY[category] || [];
  if (!searchText.value.trim()) {
    return nodes;
  }

  const search = searchText.value.toLowerCase();
  return nodes.filter(
    (node) =>
      node.label.toLowerCase().includes(search) ||
      node.type.toLowerCase().includes(search) ||
      (node.description && node.description.toLowerCase().includes(search))
  );
};

// 为每个分类创建计算属性
const filteredNodesByCategory = computed(() => {
  const result = {};
  ALL_CATEGORIES.forEach(category => {
    result[category] = getFilteredNodes(category);
  });
  return result;
});





// 获取节点描述
const getNodeDescription = (nodeType) => {
  const allNodes = Object.values(NODES_BY_CATEGORY).flat();
  const node = allNodes.find(n => n.type === nodeType);
  return node?.description || "暂无描述";
};

// 切换分类展开状态
const toggleCategory = (category) => {
  categoryExpanded[category] = !categoryExpanded[category];
};


// 获取节点的SVG图标
const getNodeSvgIcon = (nodeType) => {
  // 直接从NODE_TYPE_TO_SVG_ICON映射表获取图标
  if (nodeType === 'relationship_heatmap') {
    console.log(NODE_TYPE_TO_SVG_ICON[nodeType], 'NODE_TYPE_TO_SVG_ICON[nodeType]')
  }
  return NODE_TYPE_TO_SVG_ICON[nodeType] || null;
};

// 处理拖拽开始
const handleDragStart = (event, nodeType) => {
  event.dataTransfer.setData("application/json", JSON.stringify(nodeType));
  event.dataTransfer.effectAllowed = "copy";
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

.svg-icon {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.svg-icon svg {
  width: 100%;
  height: 100%;
  color: #00d4ff;
}

.node-info {
  /* flex: 1; */
  width: 80%;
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
