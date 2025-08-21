<template>
  <div class="flow-designer">
    <!-- 顶部工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <h1 class="title">
          <el-icon>
            <DataAnalysis />
          </el-icon>
          AI机器学习低代码设计器
        </h1>
      </div>
      <div class="toolbar-center">
        <el-button-group>
          <el-button @click="handleSaveFlow" :icon="Document">保存流程</el-button>
          <el-button @click="handleLoadFlow" :icon="FolderOpened">加载流程</el-button>
          <el-button @click="handleClearFlow" :icon="Delete">清空</el-button>
        </el-button-group>
      </div>
      <div class="toolbar-right">
        <el-button-group class="panel-toggles">
          <el-button @click="toggleLeftPanel" :icon="Menu" size="small" class="panel-toggle">节点库</el-button>
          <el-button @click="toggleRightPanel" :icon="Setting" size="small" class="panel-toggle">配置</el-button>
        </el-button-group>
        <el-button-group>
          <el-button @click="handleValidateFlow" :icon="Check">验证流程</el-button>
          <el-button type="primary" @click="handleExecuteFlow" :loading="flowStore.isExecuting" :icon="VideoPlay">
            {{ flowStore.isExecuting ? "执行中..." : "执行流程" }}
          </el-button>
        </el-button-group>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-content">
      <!-- 左侧节点面板 -->
      <div class="left-panel" :class="{ show: showLeftPanel }" v-show="showLeftPanel">
        <NodePanel @add-node="handleAddNode" />
      </div>

      <!-- 中央画布 -->
      <div class="center-canvas">
        <FlowCanvasRelation ref="flowCanvasRef" @node-click="handleNodeClick" @edge-click="handleEdgeClick"
          @canvas-click="handleCanvasClick" />
      </div>

      <!-- 右侧配置面板 -->
      <div class="right-panel" :class="{ show: showRightPanel }" v-show="showRightPanel || flowStore.selectedNode">
        <ConfigPanel v-if="flowStore.selectedNode || flowStore.selectedEdge" :selectedNode="flowStore.selectedNode"
          :selectedEdge="flowStore.selectedEdge" @update-node="handleUpdateNode" @delete-node="handleDeleteNode"
          @delete-edge="handleDeleteEdge" @execute-node="handleExecuteNode" />
        <div v-else class="panel-placeholder">
          <p>请选择一个节点来查看配置选项</p>
        </div>
      </div>
    </div>

    <!-- 保存流程对话框 -->
    <el-dialog v-model="saveDialogVisible" title="保存流程" width="500px">
      <el-form :model="saveForm" label-width="80px">
        <el-form-item label="流程名称">
          <el-input v-model="saveForm.name" placeholder="请输入流程名称" />
        </el-form-item>
        <el-form-item label="流程描述">
          <el-input v-model="saveForm.description" type="textarea" placeholder="请输入流程描述" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="saveDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmSaveFlow">保存</el-button>
      </template>
    </el-dialog>

    <!-- 加载流程对话框 -->
    <el-dialog v-model="loadDialogVisible" title="加载流程" width="500px">
      <el-table :data="flowList" @row-click="selectFlow">
        <el-table-column prop="name" label="流程名称" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="created_at" label="创建时间" width="180" />
      </el-table>
      <template #footer>
        <el-button @click="loadDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmLoadFlow" :disabled="!selectedFlowId">加载</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import {
  DataAnalysis,
  Document,
  FolderOpened,
  Delete,
  Check,
  VideoPlay,
  Menu,
  Setting,
} from "@element-plus/icons-vue";
import { useFlowStore } from "@/stores/flowStore";
import { flowApi } from "@/apis";
import NodePanel from "@/components/NodePanel.vue";
import FlowCanvasRelation from "@/components/FlowCanvasRelation.vue";
import ConfigPanel from "@/components/ConfigPanel.vue";

// 状态管理
const flowStore = useFlowStore();

// 组件引用
const flowCanvasRef = ref(null);

// 对话框状态
const saveDialogVisible = ref(false);
const loadDialogVisible = ref(false);

// 面板显示状态
const showLeftPanel = ref(true);
const showRightPanel = ref(true);

// 表单数据
const saveForm = reactive({
  name: "",
  description: "",
});

const flowList = ref([]);
const selectedFlowId = ref(null);

// 事件处理
const handleAddNode = (nodeData, position) => {
  // 获取画布容器的位置信息
  const canvasElement = flowCanvasRef.value?.$el;
  if (!canvasElement) return;

  const rect = canvasElement.getBoundingClientRect();
  const clientX = position.x - rect.left;
  const clientY = position.y - rect.top;

  // 获取relation-graph实例
  const graphInstance =
    flowCanvasRef.value?.relationGraphRef.value?.getInstance();
  if (!graphInstance) return;

  // 获取画布的变换矩阵
  const mapElement = graphInstance.$dom.querySelector(".rel-map");
  const canvasTransform = window.getComputedStyle(mapElement).transform;
  const matrix = new DOMMatrix(canvasTransform);

  // 逆变换将屏幕坐标转换为画布坐标
  const point = new DOMPoint(clientX, clientY);
  const canvasPoint = point.matrixTransform(matrix.inverse());

  // 添加节点到画布
  flowStore.addNode(nodeData, { x: canvasPoint.x, y: canvasPoint.y });

  // 刷新画布
  if (flowCanvasRef.value?.refreshGraph) {
    flowCanvasRef.value.refreshGraph();
  }
};

const handleNodeClick = (node) => {
  console.log("Node clicked:", node);
  flowStore.selectNode(node);
  console.log("Selected node after click:", flowStore.selectedNode);
};

const handleEdgeClick = (edge) => {
  flowStore.selectEdge(edge);
};

const handleCanvasClick = () => {
  flowStore.clearSelection();
};

// 面板切换函数
const toggleLeftPanel = () => {
  showLeftPanel.value = !showLeftPanel.value;
};

const toggleRightPanel = () => {
  showRightPanel.value = !showRightPanel.value;
};

const handleUpdateNode = (updatedNode) => {
  flowStore.updateNode(updatedNode);
};

const handleExecuteNode = async (node) => {
  try {
    // 显示执行开始消息
    ElMessage.info(`开始执行节点: ${node.text}`);
    
    // 准备节点数据
    const nodeData = {
      id: node.id,
      type: node.type,
      config: node.config || {},
      position: node.position || { x: 0, y: 0 }
    };
    
    // 获取输入数据（从连接的上游节点）
    const inputData = getNodeInputData(node);
    
    // 调用后端API执行节点
    const result = await flowApi.executeNode(nodeData, inputData);
    
    if (result.success) {
      // 执行成功
      ElMessage.success(`节点 ${node.text} 执行成功`);
      
      // 更新节点状态
      const updatedNode = {
        ...node,
        status: 'success',
        output_data: result.output_data,
        execution_time: result.execution_time,
        metrics: result.metrics,
        last_executed: new Date().toISOString()
      };
      
      // 更新store中的节点
      flowStore.updateNode(updatedNode);
      
      // 如果有输出数据，可以显示预览
      if (result.output_data && Object.keys(result.output_data).length > 0) {
        console.log('节点输出数据:', result.output_data);
      }
      
    } else {
      // 执行失败
      ElMessage.error(`节点 ${node.text} 执行失败: ${result.error || '未知错误'}`);
      
      // 更新节点状态为错误
      const updatedNode = {
        ...node,
        status: 'error',
        error: result.error,
        last_executed: new Date().toISOString()
      };
      
      flowStore.updateNode(updatedNode);
    }
    
  } catch (error) {
    console.error('执行节点时发生错误:', error);
    ElMessage.error(`执行节点失败: ${error.message || '网络错误'}`);
    
    // 更新节点状态为错误
    const updatedNode = {
      ...node,
      status: 'error',
      error: error.message || '执行失败',
      last_executed: new Date().toISOString()
    };
    
    flowStore.updateNode(updatedNode);
  }
};

// 获取节点的输入数据
const getNodeInputData = (node) => {
  const inputData = {};
  
  // 获取连接到当前节点的边
  const incomingEdges = flowStore.edges.filter(edge => edge.target === node.id);
  
  // 遍历每个输入连接
  incomingEdges.forEach(edge => {
    // 找到源节点
    const sourceNode = flowStore.nodes.find(n => n.id === edge.source);
    if (sourceNode && sourceNode.output_data) {
      // 根据端口映射输入数据
      const inputPort = edge.targetPort || 'data';
      const outputPort = edge.sourcePort || 'data';
      
      if (sourceNode.output_data[outputPort]) {
        inputData[inputPort] = sourceNode.output_data[outputPort];
      }
    }
  });
  
  return inputData;
};

const handleDeleteNode = (node) => {
  flowStore.removeNode(node.id);
  // 删除节点需要完全重建画布（因为涉及连线的清理）
  if (flowCanvasRef.value && flowCanvasRef.value.refreshGraph) {
    flowCanvasRef.value.refreshGraph();
  }
};

const handleDeleteEdge = (edge) => {
  flowStore.removeEdge(edge.id);
  // 删除连线需要完全重建画布
  if (flowCanvasRef.value && flowCanvasRef.value.refreshGraph) {
    flowCanvasRef.value.refreshGraph();
  }
};

const handleValidateFlow = () => {
  const errors = flowStore.validateFlow();
  if (errors.length === 0) {
    ElMessage.success("流程验证通过");
  } else {
    ElMessage.error(`流程验证失败: ${errors.join(", ")}`);
  }
};

const handleExecuteFlow = async () => {
  const success = await flowStore.executeFlow();
  if (success) {
    // 执行成功的处理逻辑
  }
};

const handleSaveFlow = () => {
  if (flowStore.nodeCount === 0) {
    ElMessage.warning("流程为空，无法保存");
    return;
  }
  saveForm.name = "";
  saveForm.description = "";
  saveDialogVisible.value = true;
};

const confirmSaveFlow = async () => {
  if (!saveForm.name.trim()) {
    ElMessage.warning("请输入流程名称");
    return;
  }

  const flowId = await flowStore.saveFlow(saveForm.name, saveForm.description);
  if (flowId) {
    saveDialogVisible.value = false;
  }
};

const handleLoadFlow = async () => {
  try {
    const result = await flowApi.listFlows();
    if (result.success) {
      flowList.value = result.flows || [];
      selectedFlowId.value = null;
      loadDialogVisible.value = true;
    } else {
      ElMessage.error("获取流程列表失败");
    }
  } catch (error) {
    ElMessage.error("获取流程列表出错");
  }
};

const selectFlow = (flow) => {
  selectedFlowId.value = flow.id;
};

const confirmLoadFlow = async () => {
  if (!selectedFlowId.value) {
    ElMessage.warning("请选择要加载的流程");
    return;
  }

  const success = await flowStore.loadFlow(selectedFlowId.value);
  if (success) {
    loadDialogVisible.value = false;
    // 通知FlowCanvasRelation组件更新图数据
    if (flowCanvasRef.value && flowCanvasRef.value.refreshGraph) {
      flowCanvasRef.value.refreshGraph();
    }
  }
};

const handleClearFlow = () => {
  if (flowStore.nodeCount === 0) {
    ElMessage.info("流程已经是空的");
    return;
  }

  ElMessageBox.confirm(
    "确定要清空当前流程吗？所有未保存的更改将丢失。",
    "确认清空",
    {
      confirmButtonText: "清空",
      cancelButtonText: "取消",
      type: "warning",
    },
  )
    .then(() => {
      flowStore.clearFlow();
      ElMessage.success("流程已清空");
      // 通知FlowCanvasRelation组件更新图数据
      if (flowCanvasRef.value && flowCanvasRef.value.refreshGraph) {
        flowCanvasRef.value.refreshGraph();
      }
    })
    .catch(() => {
      // 用户取消清空
    });
};

// 生命周期
onMounted(() => {
  // 组件挂载后的初始化逻辑
});
</script>

<style scoped>
.flow-designer {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background-color: #1a1a1a;
}

.toolbar {
  height: 60px;
  background: #2a2a2a;
  border-bottom: 1px solid #404040;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.toolbar-left .title {
  display: flex;
  align-items: center;
  font-size: 18px;
  color: #ffffff;
  margin: 0;
}

.toolbar-left .title .el-icon {
  margin-right: 8px;
  color: #00d4ff;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.panel-toggles {
  margin-right: 12px;
}

.panel-toggle {
  font-size: 12px;
}

.panel-placeholder {
  padding: 40px 20px;
  text-align: center;
  color: #999999;
  font-size: 14px;
}

.main-content {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.left-panel {
  width: 280px;
  background: #2a2a2a;
  border-right: 1px solid #404040;
  overflow-y: auto;
}

.center-canvas {
  flex: 1;
  background: #1a1a1a;
  position: relative;
  overflow: hidden;
}

.right-panel {
  width: 320px;
  background: #2a2a2a;
  border-left: 1px solid #404040;
  overflow-y: auto;
}
</style>
