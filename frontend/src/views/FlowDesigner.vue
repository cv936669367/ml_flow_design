<template>
  <div class="flow-designer">
    <!-- 顶部工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <h1 class="title">
          <img src="@/assets/logo.png" alt="Logo" class="logo" />
          幻想机器学习低代码流程设计器
        </h1>
      </div>
      <div class="toolbar-center">
        <el-button-group>
          <el-button @click="handleSaveFlow" :icon="Document" :disabled="flowStore.isExecuting">保存实例</el-button>
          <el-button @click="handleLoadFlow" :icon="FolderOpened" :disabled="flowStore.isExecuting">加载实例</el-button>
          <el-button @click="handleClearFlow" :icon="Delete" :disabled="flowStore.isExecuting">清空</el-button>
        </el-button-group>
      </div>
      <div class="toolbar-right">
        <el-button-group class="panel-toggles">
          <el-button @click="toggleLeftPanel" :icon="Menu" size="small" class="panel-toggle">节点库</el-button>
          <el-button @click="toggleRightPanel" :icon="Setting" size="small" class="panel-toggle">配置</el-button>
        </el-button-group>

        <!-- WebSocket连接状态 -->
        <div class="ws-status">
          <el-tooltip :content="flowStore.wsConnected ? 'WebSocket已连接' : 'WebSocket未连接'
            " placement="bottom">
            <el-icon :class="['ws-indicator', { connected: flowStore.wsConnected }]">
              <Connection v-if="flowStore.wsConnected" />
              <Close v-else />
            </el-icon>
          </el-tooltip>
        </div>

        <!-- 系统资源状态 -->
        <div class="system-status" v-if="flowStore.wsConnected">
          <el-popover
            placement="bottom"
            :width="320"
            trigger="hover"
            popper-class="system-status-popover"
          >
            <template #reference>
              <div class="thread-usage">
                <el-icon class="cpu-icon">
                  <Monitor />
                </el-icon>
                <el-progress
                  :percentage="systemStatus.threadUsage"
                  :stroke-width="6"
                  :show-text="false"
                  :color="getProgressColor(systemStatus.threadUsage)"
                  class="usage-progress"
                />
                <span class="usage-text">{{ systemStatus.threadUsage }}%</span>
              </div>
            </template>
            
            <!-- 简化的Popover内容 -->
            <div class="system-details">
              <div class="detail-header">
                <el-icon><Monitor /></el-icon>
                <span>运行中的实例</span>
              </div>
              
              <!-- 运行中的实例 -->
              <div class="execution-list" v-if="systemStatus.runningExecutions && systemStatus.runningExecutions.length > 0">
                <div 
                  v-for="execution in systemStatus.runningExecutions" 
                  :key="execution.name || execution.execution_id"
                  class="execution-item"
                >
                  <div class="execution-name">{{ execution.name || '未命名实例' }}</div>
                  <div class="execution-progress">
                    <el-progress
                      :percentage="execution.progress || 0"
                      :stroke-width="4"
                      :show-text="false"
                      color="#409eff"
                    />
                    <span class="progress-text">{{ execution.progress || 0 }}%</span>
                  </div>
                </div>
              </div>
              
              <div class="no-executions" v-else>
                <el-icon><Check /></el-icon>
                <span>当前无运行中的实例</span>
              </div>
            </div>
          </el-popover>
        </div>
        <el-button-group>
          <el-button @click="handleValidateFlow" :icon="Check" :disabled="flowStore.isExecuting">验证流程</el-button>
          <el-button @click="handleClearExecutionResults" :icon="Delete" :disabled="flowStore.isExecuting" v-if="hasExecutionResults">清空结果</el-button>
          <el-button type="primary" @click="handleExecuteFlow" :loading="flowStore.isExecuting" :icon="VideoPlay">
            {{ flowStore.isExecuting ? "执行中..." : "执行流程" }}
          </el-button>
        </el-button-group>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-content">
      <!-- 左侧节点面板 -->
      <div class="left-panel" :class="{ show: showLeftPanel, disabled: flowStore.isExecuting }" v-show="showLeftPanel">
        <NodePanel :disabled="flowStore.isExecuting" />
      </div>

      <!-- 中央画布 -->
      <div class="center-canvas" :class="{ disabled: flowStore.isExecuting }">
        <FlowCanvasRelation ref="flowCanvasRef" :disabled="flowStore.isExecuting" @execute-node="handleExecuteNode" />
      </div>

      <!-- 右侧配置面板 -->
      <div class="right-panel" :class="{ show: showRightPanel, disabled: flowStore.isExecuting }"
        v-show="showRightPanel || flowStore.selectedNode">
        <ConfigPanel v-if="flowStore.selectedNode || flowStore.selectedEdge" :selectedNode="flowStore.selectedNode"
          :selectedEdge="flowStore.selectedEdge" @update-node="handleUpdateNode" @delete-node="handleDeleteNode"
          @delete-edge="handleDeleteEdge" @execute-node="handleExecuteNode" :disabled="flowStore.isExecuting" />
        <div v-else class="panel-placeholder">
          <p>请选择一个节点来查看配置选项</p>
        </div>
      </div>
    </div>

    <!-- 保存流程实例对话框 -->
    <el-dialog v-model="saveDialogVisible" title="保存流程实例" width="500px">
      <el-form :model="saveForm" label-width="80px">
        <el-form-item label="实例名称">
          <el-input v-model="saveForm.name" placeholder="请输入流程实例名称" />
        </el-form-item>
        <el-form-item label="实例描述">
          <el-input v-model="saveForm.description" type="textarea" placeholder="请输入流程实例描述" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="saveDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmSaveFlow">保存</el-button>
      </template>
    </el-dialog>

    <!-- 加载流程实例对话框 -->
    <el-dialog v-model="loadDialogVisible" title="加载流程实例" width="600px">
      <div v-if="selectedFlowId" style="
          margin-bottom: 16px;
          padding: 8px;
          background: #f0f9ff;
          border: 1px solid #0ea5e9;
          border-radius: 4px;
          color: #0369a1;
        ">
        已选择实例ID: {{ selectedFlowId }}
      </div>
      <el-table :data="flowList" @row-click="selectFlow" highlight-current-row :row-class-name="tableRowClassName"
        style="cursor: pointer">
        <el-table-column prop="name" label="实例名称" />
        <el-table-column prop="description" label="描述" show-overflow-tooltip />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'active' ? 'success' : 'info'">{{
              row.status
              }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column prop="updated_at" label="更新时间" width="180" />
      </el-table>
      <template #footer>
        <el-button @click="loadDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmLoadFlow" :disabled="!selectedFlowId" :loading="loadingFlow">
          {{ loadingFlow ? "加载中..." : "加载" }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onBeforeUnmount } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import {
  Document,
  FolderOpened,
  Delete,
  Check,
  VideoPlay,
  Menu,
  Setting,
  Connection,
  Close,
  Monitor,
} from "@element-plus/icons-vue";
import { useFlowStore } from "@/stores/flowStore";
import { flowApi } from "@/api";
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
const loadingFlow = ref(false);

// 使用flowStore中的系统状态
const systemStatus = computed(() => flowStore.systemStatus);

// 面板切换函数
const toggleLeftPanel = () => {
  showLeftPanel.value = !showLeftPanel.value;
};

const toggleRightPanel = () => {
  showRightPanel.value = !showRightPanel.value;
};

// 计算属性：检查是否有执行结果
const hasExecutionResults = computed(() => {
  return flowStore.nodes.some(node => {
    return node.data && (
      (node.data.status && node.data.status !== 'idle') ||
      node.data.output_data ||
      node.data.logs?.length > 0 ||
      node.data.error ||
      node.data.execution_time
    );
  });
});

// 清空执行结果
const handleClearExecutionResults = () => {
  ElMessageBox.confirm(
    '确定要清空所有节点的执行结果吗？此操作不可撤销。',
    '确认清空',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }
  ).then(() => {
    flowStore.clearExecutionResults();
  }).catch(() => {
    // 用户取消操作
  });
};

// 获取进度条颜色
const getProgressColor = (percentage) => {
  if (percentage < 50) {
    return '#67c23a'; // 绿色
  } else if (percentage < 80) {
    return '#e6a23c'; // 橙色
  } else {
    return '#f56c6c'; // 红色
  }
};

// 格式化时间
const formatTime = (timestamp) => {
  if (!timestamp) return '--';
  return new Date(timestamp).toLocaleTimeString('zh-CN');
};

const handleUpdateNode = (updatedNode) => {
  // 检查是否正在执行
  if (flowStore.isExecuting) {
    ElMessage.warning("流程执行中，无法修改节点");
    return;
  }
  flowStore.updateNode(updatedNode);

  // 不再需要手动刷新画布，FlowCanvasRelation.vue已经实现了响应式更新
  // 当flowStore.nodes发生变化时，会自动触发局部更新
};

const handleExecuteNode = async (node) => {
  try {
    // 检查是否有当前流程实例
    if (!flowStore.currentInstanceId) {
      ElMessage.warning("请先保存流程实例后再执行节点");
      return;
    }

    // 显示执行开始消息
    ElMessage.info(`开始执行节点: ${node.text}`);

    // 更新节点状态为执行中
    flowStore.updateNodeStatus(node.id, "running");

    // 获取输入数据（从连接的上游节点）
    const inputData = getNodeInputData(node);

    // 调用后端API执行单个节点
    const result = await flowApi.executeNode(
      flowStore.currentInstanceId,
      node.id,
      inputData,
    );

    if (result.success) {
      // 执行成功
      ElMessage.success(`节点 ${node.text} 执行成功`);

      // 更新节点状态和结果
      flowStore.updateNodeStatus(node.id, "success", {
        output_data: result.data?.output_data,
        execution_time: result.data?.execution_time,
        metrics: result.data?.metrics,
        logs: result.data?.logs,
      });

      // 如果有输出数据，可以显示预览
      if (
        result.data?.output_data &&
        Object.keys(result.data.output_data).length > 0
      ) {
        // 节点输出数据已保存到状态中
      }
    } else {
      // 执行失败
      ElMessage.error(
        `节点 ${node.text} 执行失败: ${result.error || "未知错误"}`,
      );

      // 更新节点状态为错误
      flowStore.updateNodeStatus(node.id, "error", {
        error: result.error,
        logs: result.data?.logs,
      });
    }
  } catch (error) {
    console.error("执行节点时发生错误:", error);
    ElMessage.error(`执行节点失败: ${error.message || "网络错误"}`);

    // 更新节点状态为错误
    flowStore.updateNodeStatus(node.id, "error", {
      error: error.message || "执行失败",
    });
  }
};

// 获取节点的输入数据
const getNodeInputData = (node) => {
  const inputData = {};

  // 获取连接到当前节点的边
  const incomingEdges = flowStore.edges.filter(
    (edge) => edge.target === node.id,
  );

  // 遍历每个输入连接
  incomingEdges.forEach((edge) => {
    // 找到源节点
    const sourceNode = flowStore.nodes.find((n) => n.id === edge.source);
    if (sourceNode && sourceNode.output_data) {
      // 根据端口映射输入数据
      const inputPort = edge.targetPort || "data";
      const outputPort = edge.sourcePort || "data";

      if (sourceNode.output_data[outputPort]) {
        inputData[inputPort] = sourceNode.output_data[outputPort];
      }
    }
  });

  return inputData;
};

const handleDeleteNode = (node) => {
  // 检查是否正在执行
  if (flowStore.isExecuting) {
    ElMessage.warning("流程执行中，无法删除节点");
    return;
  }
  flowStore.removeNode(node.id);
  // 删除节点需要完全重建画布（因为涉及连线的清理）
  if (flowCanvasRef.value && flowCanvasRef.value.refreshGraph) {
    flowCanvasRef.value.refreshGraph();
  }
};

const handleDeleteEdge = (edge) => {
  // 检查是否正在执行
  if (flowStore.isExecuting) {
    ElMessage.warning("流程执行中，无法删除连线");
    return;
  }
  flowStore.removeEdge(edge.id);
  // 删除连线需要完全重建画布
  if (flowCanvasRef.value && flowCanvasRef.value.refreshGraph) {
    flowCanvasRef.value.refreshGraph();
  }
};

const handleValidateFlow = async () => {
  try {
    // 本地验证
    const localErrors = flowStore.validateFlow();
    if (localErrors.length > 0) {
      ElMessage.error(`本地验证失败: ${localErrors.join(", ")}`);
      return;
    }

    // 如果有流程实例，进行服务端验证
    if (flowStore.currentInstanceId) {
      const result = await flowApi.validateFlowInstance(
        flowStore.currentInstanceId,
      );
      if (result.success) {
        ElMessage.success("流程验证通过");
      } else {
        ElMessage.error(`服务端验证失败: ${result.error}`);
      }
    } else {
      ElMessage.success("本地验证通过");
    }
  } catch (error) {
    console.error("验证流程时发生错误:", error);
    ElMessage.error(`验证流程失败: ${error.message || "网络错误"}`);
  }
};

const handleExecuteFlow = async () => {
  try {
    // 检查是否有当前流程实例
    if (!flowStore.currentInstanceId) {
      ElMessage.warning("请先保存流程实例后再执行流程");
      return;
    }

    // 验证流程
    const errors = flowStore.validateFlow();
    if (errors.length > 0) {
      ElMessage.error(`流程验证失败: ${errors.join(", ")}`);
      return;
    }
    const flowData = {
      nodes: flowStore.nodes,
      edges: flowStore.edges,
    };
    // 执行前保存
    await flowApi.updateFlowData(flowStore.currentInstanceId, {
      flow_data: flowData,
    });
    const success = await flowStore.executeFlowInstance();
    if (success) {
      ElMessage.success("流程执行完成");
    }
  } catch (error) {
    console.error("执行流程时发生错误:", error);
    // ElMessage.error(`执行流程失败: ${error.message || "网络错误"}`);
  }
};

const handleSaveFlow = async () => {
  if (flowStore.nodeCount === 0) {
    ElMessage.warning("流程为空，无法保存");
    return;
  }
  saveForm.name = "";
  saveForm.description = "";
  if (flowStore.currentInstanceId) {
    const { data } = await flowApi.getFlowInstance(flowStore.currentInstanceId);
    saveForm.name = data.name;
    saveForm.description = data.description;
  }
  saveDialogVisible.value = true;
};

const confirmSaveFlow = async () => {
  if (!saveForm.name.trim()) {
    ElMessage.warning("请输入流程名称");
    return;
  }

  const instanceId = await flowStore.saveFlowInstance(
    saveForm.name,
    saveForm.description,
  );
  if (instanceId) {
    saveDialogVisible.value = false;
  }
};

const handleLoadFlow = async () => {
  try {
    const result = await flowApi.getFlowInstances();

    if (result.success) {
      // Handle different API response structures
      let flowData = [];

      if (result.data) {
        // Check if it's a paginated response with items array
        if (Array.isArray(result.data.items)) {
          flowData = result.data.items;
        }
        // Check if it's a direct array
        else if (Array.isArray(result.data)) {
          flowData = result.data;
        }
        // Handle other possible structures
        else if (result.data.data && Array.isArray(result.data.data)) {
          flowData = result.data.data;
        }
      }

      // Ensure flowList is always an array
      flowList.value = flowData;
      selectedFlowId.value = null;
      loadDialogVisible.value = true;
    } else {
      ElMessage.error("获取流程实例列表失败");
    }
  } catch (error) {
    console.error("Error loading flow list:", error);
    ElMessage.error("获取流程实例列表出错");
    // Ensure flowList is reset to empty array on error
    flowList.value = [];
  }
};

const selectFlow = (flow) => {
  selectedFlowId.value = flow.id;
};

const confirmLoadFlow = async () => {
  if (!selectedFlowId.value) {
    ElMessage.warning("请选择要加载的流程实例");
    return;
  }

  loadingFlow.value = true;

  try {
    ElMessage.info("正在加载流程实例...");
    const success = await flowStore.loadFlowInstance(selectedFlowId.value);

    if (success) {
      loadDialogVisible.value = false;
      selectedFlowId.value = null;
      ElMessage.success("流程实例加载成功！");

      // 通知FlowCanvasRelation组件更新图数据
      if (flowCanvasRef.value && flowCanvasRef.value.refreshGraph) {
        flowCanvasRef.value.refreshGraph();
      }

      // 流程实例加载完成，画布已刷新
    } else {
      ElMessage.error("流程实例加载失败，请重试");
    }
  } catch (error) {
    console.error("加载流程实例时发生错误:", error);
    ElMessage.error("加载过程中发生错误");
  } finally {
    loadingFlow.value = false;
  }
};

// 表格行样式
const tableRowClassName = ({ row }) => {
  return selectedFlowId.value === row.id ? "selected-row" : "";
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
  // 初始化WebSocket连接
  flowStore.initWebSocket();
});

// 组件卸载时清理
onBeforeUnmount(() => {
  flowStore.disconnectWebSocket();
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

.toolbar-left .title .logo {
  width: 55px;
  height: 55px;
  margin-right: 8px;
  object-fit: contain;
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

/* 执行时禁用状态样式 */
.left-panel.disabled,
.center-canvas.disabled,
.right-panel.disabled {
  pointer-events: none;
  opacity: 0.6;
  position: relative;
}

.left-panel.disabled::after,
.center-canvas.disabled::after,
.right-panel.disabled::after {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.1);
  z-index: 999;
  pointer-events: none;
}

.center-canvas.disabled {
  cursor: not-allowed;
}

.left-panel.disabled .node-item,
.right-panel.disabled .config-item {
  cursor: not-allowed;
}

/* WebSocket状态指示器 */
.ws-status {
  display: flex;
  align-items: center;
  margin-right: 12px;
}

.ws-indicator {
  font-size: 16px;
  transition: color 0.3s;
}

.ws-indicator.connected {
  color: #67c23a;
}

.ws-indicator:not(.connected) {
  color: #f56c6c;
}

/* 系统状态组件 */
.system-status {
  display: flex;
  align-items: center;
  margin-right: 12px;
}

.thread-usage {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 4px 8px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.3s;
}

.thread-usage:hover {
  background: rgba(255, 255, 255, 0.1);
  transform: translateY(-1px);
}

.cpu-icon {
  font-size: 14px;
  color: #409eff;
}

.usage-progress {
  width: 40px;
}

.usage-text {
  font-size: 12px;
  color: #ffffff;
  font-weight: 500;
  min-width: 30px;
}

/* Popover样式 - 现代黑色主题 */
:deep(.system-status-popover) {
  background: linear-gradient(135deg, #1a1a1a 0%, #0f0f0f 100%) !important;
  border: 1px solid rgba(0, 212, 255, 0.3) !important;
  border-radius: 12px !important;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6), 0 0 20px rgba(0, 212, 255, 0.1) !important;
  backdrop-filter: blur(10px) !important;
  color: #ffffff !important;
  padding: 0 !important;
}

:deep(.system-status-popover .el-popover__content) {
  padding: 0 !important;
}

.system-details {
  color: #ffffff;
  padding: 16px;
  background: linear-gradient(135deg, #1a1a1a 0%, #0f0f0f 100%);
  border-radius: 12px;
  min-width: 200px;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 1px solid rgba(0, 212, 255, 0.3);
  color: #00d4ff;
}

.detail-header .el-icon {
  color: #00d4ff;
  font-size: 18px;
  filter: drop-shadow(0 0 8px rgba(0, 212, 255, 0.5));
}



.execution-list {
  max-height: 180px;
  overflow-y: auto;
}

.execution-list::-webkit-scrollbar {
  width: 6px;
}

.execution-list::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
}

.execution-list::-webkit-scrollbar-thumb {
  background: linear-gradient(135deg, #00d4ff, #0099cc);
  border-radius: 3px;
}

.execution-item {
  padding: 8px 12px;
  background: rgba(42, 42, 42, 0.6);
  border-radius: 6px;
  margin-bottom: 8px;
  border: 1px solid rgba(64, 64, 64, 0.3);
  transition: all 0.2s ease;
}



.execution-item:hover {
  border-color: rgba(0, 212, 255, 0.4);
  background: rgba(42, 42, 42, 0.8);
}

.execution-name {
  font-size: 13px;
  color: #ffffff;
  font-weight: 500;
  margin-bottom: 6px;
  text-overflow: ellipsis;
  overflow: hidden;
  white-space: nowrap;
}

.execution-progress {
  display: flex;
  align-items: center;
  gap: 8px;
}

.execution-progress .el-progress {
  flex: 1;
}

.progress-text {
  font-size: 11px;
  color: #ffffff;
  min-width: 30px;
  font-weight: 500;
}



.no-executions {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 20px;
  color: #888888;
  font-size: 13px;
  text-align: center;
}

.no-executions .el-icon {
  color: #00d4ff;
  font-size: 16px;
}



/* 表格选中行样式 */
:deep(.el-table .selected-row) {
  background-color: #e6f7ff !important;
}

:deep(.el-table .selected-row:hover) {
  background-color: #bae7ff !important;
}

:deep(.el-table tbody tr:hover) {
  background-color: #f5f5f5;
}

:deep(.el-table tbody tr) {
  cursor: pointer;
}
</style>
