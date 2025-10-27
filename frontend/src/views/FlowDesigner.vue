<template>
  <div class="flow-designer">
    <!-- 顶部工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <h1 class="title">
          <svg viewBox="0 0 24 24" style=" width: 28px;height: 28px;color: #722ed1;margin-right: 4px;">
            <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none" />
            <path d="M9 9h6v6H9z" fill="currentColor" opacity="0.3" />
            <circle cx="7.5" cy="7.5" r="1.5" fill="currentColor" />
            <circle cx="16.5" cy="7.5" r="1.5" fill="currentColor" />
            <circle cx="7.5" cy="16.5" r="1.5" fill="currentColor" />
            <circle cx="16.5" cy="16.5" r="1.5" fill="currentColor" />
          </svg>
          幻想机器学习低代码流程设计器
        </h1>
      </div>
      <div class="toolbar-center">
        <el-button-group>
          <el-tooltip content="保存实例" effect="dark" placement="bottom">
            <el-button @click="handleSaveFlow" :icon="Document" :disabled="flowStore.isExecuting"></el-button>
          </el-tooltip>
          <el-tooltip content="加载实例" effect="dark" placement="bottom">
            <el-button @click="handleLoadFlow(1)" :icon="FolderOpened" :disabled="flowStore.isExecuting"></el-button>
          </el-tooltip>
          <el-tooltip content="清空" effect="dark" placement="bottom">
            <el-button @click="handleClearFlow" :icon="Delete" :disabled="flowStore.isExecuting"></el-button>
          </el-tooltip>
          <el-tooltip content="一键Excel→X-Y" effect="dark" placement="bottom">
            <el-button @click="handleAddExcelXY" :icon="Plus" :disabled="flowStore.isExecuting"></el-button>
          </el-tooltip>
        </el-button-group>
      </div>
      <div class="toolbar-right">
        <el-button-group class="panel-toggles">
          <el-button @click="toggleLeftPanel" :icon="Menu" size="small" class="panel-toggle"></el-button>
          <el-button @click="toggleRightPanel" :icon="Setting" size="small" class="panel-toggle"></el-button>
        </el-button-group>

        <!-- WebSocket连接状态 -->
        <div class="ws-status">
          <el-tooltip :content="flowStore.wsConnected ? 'WebSocket已连接' : 'WebSocket未连接'" effect="dark"
            placement="bottom">
            <el-icon :class="['ws-indicator', { connected: flowStore.wsConnected }]">
              <Connection v-if="flowStore.wsConnected" />
              <Close v-else />
            </el-icon>
          </el-tooltip>
        </div>

        <!-- 内存状态 -->
        <div class="memory-status">
          <el-popover placement="bottom" :width="200" trigger="hover" popper-class="memory-status-popover">
            <template #reference>
              <div class="memory-usage">
                <i class="el-icon-monitor"></i>
                <div class="usage-info">
                  <div class="usage-stats">
                    <span class="usage-rate">{{ memoryStatus.usage_rate }}%</span>
                    <span class="memory-size">{{ memoryStatus.used_gb }}/{{ memoryStatus.total_gb }}GB</span>
                  </div>
                  <div class="usage-bar">
                    <div class="usage-fill" :style="{ width: memoryStatus.usage_rate + '%' }"></div>
                  </div>
                </div>
              </div>
            </template>

            <div class="memory-content">
              <div class="memory-grid">
                <div class="memory-item">
                  <span class="label">使用率</span>
                  <span class="value">{{ memoryStatus.usage_rate }}%</span>
                </div>
                <div class="memory-item">
                  <span class="label">已使用</span>
                  <span class="value">{{ memoryStatus.used_gb }} GB</span>
                </div>
                <div class="memory-item">
                  <span class="label">总容量</span>
                  <span class="value">{{ memoryStatus.total_gb }} GB</span>
                </div>
              </div>
            </div>
          </el-popover>
        </div>

        <!-- 系统状态 -->
        <div class="system-status">
          <el-popover placement="bottom" :width="280" trigger="hover" popper-class="system-status-popover">
            <template #reference>
              <div class="thread-usage">
                <i class="el-icon-cpu"></i>
                <div class="usage-info">
                  <div class="usage-stats">
                    <span class="usage-rate">{{ systemStatus.threadUsage }}%</span>
                    <span class="thread-count">{{ systemStatus.currentThreads }}/{{ systemStatus.maxWorkers }}</span>
                  </div>
                  <div class="usage-bar">
                    <div class="usage-fill" :style="{ width: systemStatus.threadUsage + '%' }"></div>
                  </div>
                </div>
              </div>
            </template>

            <div class="status-content">
              <!-- 线程池状态 -->
              <div class="status-section">
                <div class="section-title">线程池</div>
                <div class="status-grid">
                  <div class="status-item">
                    <span class="label">使用率</span>
                    <span class="value">{{ systemStatus.threadUsage }}%</span>
                  </div>
                  <div class="status-item">
                    <span class="label">运行任务</span>
                    <span class="value">{{ systemStatus.currentThreads }}</span>
                  </div>
                  <div class="status-item">
                    <span class="label">总线程</span>
                    <span class="value">{{ systemStatus.maxWorkers }}</span>
                  </div>
                  <div class="status-item">
                    <span class="label">队列大小</span>
                    <span class="value">{{ systemStatus.queueSize }}</span>
                  </div>
                </div>
              </div>

              <!-- 内存状态 -->
              <!-- <div class="status-section">
                <div class="section-title">内存</div>
                <div class="status-grid">
                  <div class="status-item">
                    <span class="label">使用率</span>
                    <span class="value">{{ memoryStatus.usage_rate }}%</span>
                  </div>
                  <div class="status-item">
                    <span class="label">已使用</span>
                    <span class="value">{{ memoryStatus.used_gb }} GB</span>
                  </div>
                  <div class="status-item">
                    <span class="label">总容量</span>
                    <span class="value">{{ memoryStatus.total_gb }} GB</span>
                  </div>
                </div>
              </div> -->

              <!-- GPU状态 -->
              <div class="status-section" v-if="gpuStatus.available">
                <div class="section-title">GPU ({{ gpuStatus.type }})</div>
                <div class="status-grid">
                  <div class="status-item">
                    <span class="label">使用率</span>
                    <span class="value">{{ gpuStatus.usage_rate }}%</span>
                  </div>
                  <div class="status-item">
                    <span class="label">已使用</span>
                    <span class="value">{{ gpuStatus.used_gb }} GB</span>
                  </div>
                  <div class="status-item">
                    <span class="label">总容量</span>
                    <span class="value">{{ gpuStatus.total_gb }} GB</span>
                  </div>
                </div>
              </div>
              <div class="status-section" v-else-if="gpuStatus.error">
                <div class="section-title">GPU</div>
                <div class="status-error">{{ gpuStatus.error }}</div>
              </div>

              <div class="running-executions" v-if="systemStatus.runningExecutions.length > 0">
                <div class="section-title">运行中的实例</div>
                <div class="execution-list">
                  <div v-for="execution in systemStatus.runningExecutions" :key="execution.execution_id"
                    class="execution-item">
                    <div class="execution-info">
                      <span class="execution-name">{{ execution.instance_name }}</span>
                      <span class="execution-progress-text">{{ execution.progress }}%</span>
                    </div>
                    <div class="execution-progress">
                      <div class="progress-bar" :style="{ width: execution.progress + '%' }"></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-popover>
        </div>
        <el-button-group>
          <el-button @click="handleValidateFlow" :icon="Check" :disabled="flowStore.isExecuting">verify</el-button>
          <el-button type="primary" @click="handleExecuteFlow" :loading="flowStore.isExecuting" :icon="VideoPlay">
            {{ flowStore.isExecuting ? "execing..." : "exec" }}
          </el-button>
        </el-button-group>
      </div>
    </div>

    <!-- 主要内容区域 -->
    <div class="main-content">
      <!-- 左侧节点面板 -->
      <div class="left-panel" :class="{ show: showLeftPanel, disabled: flowStore.isExecuting }" v-show="showLeftPanel">
        <NodeMenu :disabled="flowStore.isExecuting" />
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
          @delete-edge="handleDeleteEdge" @execute-node="handleExecuteNode"
          @execute-previous-nodes="handleExecutePreviousNodes" :disabled="flowStore.isExecuting" />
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
    <el-dialog v-model="loadDialogVisible" title="加载流程实例" width="900px">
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
            <el-tag :type="row.status === 1 ? 'success' : 'info'">{{
              row.status === 1 ? "启用" : "停用"
            }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="创建时间" width="180" />
        <el-table-column prop="update_time" label="更新时间" width="180" />
        <el-table-column label="操作" width="100" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click.stop="copyFlow(row)" title="复制流程">
              复制
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <!-- 分页器 -->
      <div class="flow-pagination-wrapper">
        <el-pagination v-model:current-page="currentPage" v-model:page-size="pageSize" :total="totalItems"
          :page-sizes="[10, 20, 50, 100]" layout="total, sizes, prev, pager, next, jumper"
          @current-change="handlePageChange" @size-change="handleSizeChange" />
      </div>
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
  Plus,
} from "@element-plus/icons-vue";
import { useFlowStore } from "@/stores/flowStore";
import { flowApi } from "@/api";
import NodeMenu from "@/components/NodeMenu.vue";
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
// 列表分页状态
const currentPage = ref(1);
const pageSize = ref(10);
const totalItems = ref(0);
const totalPages = ref(0);
const hasNext = ref(false);
const hasPrev = ref(false);

// 使用flowStore中的系统状态
const systemStatus = computed(() => flowStore.systemStatus);
const gpuStatus = computed(() => flowStore.gpuStatus);
const memoryStatus = computed(() => flowStore.memoryStatus);
// 面板切换函数
const toggleLeftPanel = () => {
  showLeftPanel.value = !showLeftPanel.value;
};

const toggleRightPanel = () => {
  showRightPanel.value = !showRightPanel.value;
};


// 一键添加：Excel导入 → X-Y分离，并连线
const handleAddExcelXY = () => {
  if (flowStore.isExecuting) {
    ElMessage.warning("流程执行中，无法修改节点");
    return;
  }

  // 添加Excel导入节点
  const excelNode = flowStore.addNode(
    { type: "excel_import" },
    { x: 120, y: 220 }
  );
  if (!excelNode) {
    ElMessage.error("添加Excel导入节点失败");
    return;
  }

  // 添加X-Y分离节点
  const xyNode = flowStore.addNode(
    { type: "xy_split" },
    { x: 420, y: 220 }
  );
  if (!xyNode) {
    ElMessage.error("添加X-Y分离节点失败");
    return;
  }

  // 连接数据端口：excel_import.data -> xy_split.data
  const edge = flowStore.addEdge({
    from: excelNode.id,
    to: xyNode.id,
    fromPort: "data",
    toPort: "data",
    connectionType: "data",
  });

  if (!edge) {
    ElMessage.error("创建连线失败：data -> data");
    return;
  }

  // 可选：连接列信息（如需）
  // flowStore.addEdge({ from: excelNode.id, to: xyNode.id, fromPort: "columns", toPort: "columns", connectionType: "data" });

  // 触发画布刷新
  // flowStore.triggerCanvasRefresh();

  ElMessage.success("已添加并连线：Excel导入 → X-Y分离");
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
      flowStore.currentExecutionId,
      node.id,
      inputData,
    );

    if (result.success) {
      // 执行成功
      ElMessage.success(`节点 ${node.text} 开始执行`);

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

// 执行前置节点
const handleExecutePreviousNodes = async (targetNode) => {
  try {
    // 检查是否有当前流程实例
    if (!flowStore.currentInstanceId) {
      ElMessage.warning("请先保存流程实例后再执行节点");
      return;
    }

    // 获取前置节点列表
    const previousNodes = getPreviousNodes(targetNode);

    if (previousNodes.length === 0) {
      ElMessage.info("当前节点没有前置节点");
      return;
    }

    ElMessage.info(`开始执行 ${previousNodes.length} 个前置节点`);

    // 按拓扑顺序执行前置节点
    const sortedNodes = topologicalSort(previousNodes);

    for (const node of sortedNodes) {
      // 跳过已经成功执行的节点
      if (node.data.status === 'success') {
        continue;
      }

      await executeNodeWithRetry(node);
    }

    ElMessage.success("所有前置节点执行完成");
  } catch (error) {
    console.error("执行前置节点时发生错误:", error);
    ElMessage.error(`执行前置节点失败: ${error.message || "未知错误"}`);
  }
};

// 获取前置节点（递归获取所有依赖节点）
const getPreviousNodes = (targetNode) => {
  const visited = new Set();
  const previousNodes = [];

  const traverse = (nodeId) => {
    if (visited.has(nodeId)) return;
    visited.add(nodeId);

    // 获取连接到当前节点的边
    const incomingEdges = flowStore.edges.filter(edge => edge.target === nodeId);

    incomingEdges.forEach(edge => {
      const sourceNode = flowStore.nodes.find(n => n.id === edge.source);
      if (sourceNode) {
        previousNodes.push(sourceNode);
        // 递归获取源节点的前置节点
        traverse(sourceNode.id);
      }
    });
  };

  traverse(targetNode.id);

  // 去重并返回
  return [...new Map(previousNodes.map(node => [node.id, node])).values()];
};

// 拓扑排序，确保按依赖顺序执行
const topologicalSort = (nodes) => {
  const nodeMap = new Map(nodes.map(node => [node.id, node]));
  const visited = new Set();
  const visiting = new Set();
  const result = [];

  const visit = (nodeId) => {
    if (visiting.has(nodeId)) {
      throw new Error("检测到循环依赖");
    }
    if (visited.has(nodeId)) return;

    visiting.add(nodeId);

    // 获取当前节点的依赖节点
    const incomingEdges = flowStore.edges.filter(edge =>
      edge.target === nodeId && nodeMap.has(edge.source)
    );

    incomingEdges.forEach(edge => {
      visit(edge.source);
    });

    visiting.delete(nodeId);
    visited.add(nodeId);

    const node = nodeMap.get(nodeId);
    if (node) {
      result.push(node);
    }
  };

  nodes.forEach(node => {
    if (!visited.has(node.id)) {
      visit(node.id);
    }
  });

  return result;
};

// 执行单个节点（带重试机制）
const executeNodeWithRetry = async (node, maxRetries = 1) => {
  for (let attempt = 0; attempt <= maxRetries; attempt++) {
    try {
      // 更新节点状态为执行中
      flowStore.updateNodeStatus(node.id, "running");

      // 获取输入数据
      const inputData = getNodeInputData(node);

      // 调用后端API执行节点
      const result = await flowApi.executeNode(
        flowStore.currentInstanceId,
        node.id,
        inputData,
      );

      if (result.success) {
        // 执行成功
        flowStore.updateNodeStatus(node.id, "success", {
          output_data: result.data?.output_data,
          execution_time: result.data?.execution_time,
          metrics: result.data?.metrics,
          logs: result.data?.logs,
        });
        return;
      } else {
        throw new Error(result.error || "执行失败");
      }
    } catch (error) {
      if (attempt === maxRetries) {
        // 最后一次尝试失败
        flowStore.updateNodeStatus(node.id, "error", {
          error: error.message || "执行失败",
        });
        throw error;
      }
      // 等待一段时间后重试
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
  }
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
    flowStore.isUpdateInstanceSender = true;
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
      nodes: flowStore.nodes.map(i => {
        return { ...i, executionData: null }
      }),
      edges: flowStore.edges,
    };
    // 执行前保存
    await flowApi.updateFlowData(flowStore.currentInstanceId, {
      flow_data: flowData,
    });
    await flowStore.executeFlowInstance();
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
  flowStore.isUpdateInstanceSender = true;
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

const copyFlow = async (row) => {
  try {
    // 加载要复制的流程数据
    const { data } = await flowApi.getFlowInstance(row.id);

    // 清空当前实例ID，这样保存时会走新增逻辑
    flowStore.currentInstanceId = null;

    // 设置表单数据，名称后面加 _copy
    saveForm.name = `${data.name}_copy`;
    saveForm.description = data.description;

    // 加载流程数据到画布
    // if (data.flow_data) {
    //   await flowStore.loadFlowData(data.flow_data);
    // }

    // 关闭加载对话框
    loadDialogVisible.value = false;

    // 打开保存对话框
    saveDialogVisible.value = true;

    ElMessage.success("流程已复制到画布，请修改名称后保存");
  } catch (error) {
    console.error("复制流程失败:", error);
    ElMessage.error("复制流程失败");
  }
};

const handleLoadFlow = async (page = 1) => {
  try {
    const safePage = typeof page === 'number' && isFinite(page) ? page : 1;
    const result = await flowApi.getFlowInstances(safePage, pageSize.value);

    if (result.success) {
      // Handle different API response structures
      let flowData = [];

      if (result.data) {
        // Check if it's a paginated response with items array
        if (Array.isArray(result.data.items)) {
          flowData = result.data.items;
          // 同步分页信息
          currentPage.value = result.data.page ?? page;
          pageSize.value = result.data.per_page ?? pageSize.value;
          totalItems.value = result.data.total ?? flowData.length;
          totalPages.value = result.data.pages ?? Math.ceil(totalItems.value / pageSize.value);
          hasNext.value = !!result.data.has_next;
          hasPrev.value = !!result.data.has_prev;
        }
        // Check if it's a direct array
        else if (Array.isArray(result.data)) {
          flowData = result.data;
          // 无分页信息时，按当前设置计算
          totalItems.value = flowData.length;
          totalPages.value = Math.ceil(totalItems.value / pageSize.value);
          currentPage.value = page;
        }
        // Handle other possible structures
        else if (result.data.data && Array.isArray(result.data.data)) {
          flowData = result.data.data;
          totalItems.value = flowData.length;
          totalPages.value = Math.ceil(totalItems.value / pageSize.value);
          currentPage.value = page;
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
    totalItems.value = 0;
  }
};

// 分页事件处理
const handlePageChange = (page) => {
  handleLoadFlow(page);
};

const handleSizeChange = (size) => {
  pageSize.value = size;
  // 切换每页数量后回到第一页
  handleLoadFlow(1);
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

  // 注册画布刷新回调
  flowStore.setCanvasRefreshCallback(() => {
    if (flowCanvasRef.value && flowCanvasRef.value.refreshGraph) {
      console.log('执行画布刷新回调', flowCanvasRef.value);
      flowCanvasRef.value.refreshGraph();
    }
  });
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
.right-panel.disabled {
  pointer-events: none;
  opacity: 0.6;
  position: relative;
}

.left-panel.disabled::after,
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

/* 内存状态组件 */
.memory-status {
  display: flex;
  align-items: center;
  margin-right: 12px;
}

.memory-usage {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  min-width: 140px;
}

.memory-usage:hover {
  background: rgba(255, 255, 255, 0.15);
  transform: translateY(-1px);
}

.memory-usage .el-icon-monitor {
  color: #67c23a;
  font-size: 16px;
}

.memory-usage .usage-info {
  flex: 1;
}

.memory-usage .usage-info .usage-stats {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.memory-usage .usage-info .usage-stats .usage-rate {
  color: #ffffff;
  font-size: 12px;
  font-weight: 600;
}

.memory-usage .usage-info .usage-stats .memory-size {
  color: rgba(255, 255, 255, 0.8);
  font-size: 11px;
}

.memory-usage .usage-info .usage-bar {
  width: 100%;
  height: 3px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 2px;
  overflow: hidden;
}

.memory-usage .usage-info .usage-bar .usage-fill {
  height: 100%;
  background: linear-gradient(90deg, #67c23a, #409eff);
  border-radius: 2px;
  transition: width 0.3s ease;
}

/* 内存状态Popover样式 */
:deep(.memory-status-popover) {
  background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%) !important;
  border: 1px solid #404040 !important;
  border-radius: 12px !important;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3) !important;
  color: #ffffff !important;
  padding: 16px !important;
}

:deep(.memory-status-popover .el-popover__content) {
  padding: 0 !important;
}

.memory-content {
  color: #ffffff;
}

.memory-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}

.memory-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.memory-item:last-child {
  border-bottom: none;
}

.memory-item .label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
}

.memory-item .value {
  font-size: 14px;
  font-weight: 600;
  color: #ffffff;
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
  padding: 8px 12px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
  min-width: 120px;
}

.thread-usage:hover {
  background: rgba(255, 255, 255, 0.15);
  transform: translateY(-1px);
}

.thread-usage .el-icon-cpu {
  color: #409eff;
  font-size: 16px;
}

.thread-usage .usage-info {
  flex: 1;
}

.thread-usage .usage-info .usage-stats {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.thread-usage .usage-info .usage-stats .usage-rate {
  color: #ffffff;
  font-size: 12px;
  font-weight: 600;
}

.thread-usage .usage-info .usage-stats .thread-count {
  color: rgba(255, 255, 255, 0.8);
  font-size: 11px;
}

.thread-usage .usage-info .usage-bar {
  width: 100%;
  height: 3px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 2px;
  overflow: hidden;
}

.thread-usage .usage-info .usage-bar .usage-fill {
  height: 100%;
  background: linear-gradient(90deg, #409eff, #67c23a);
  border-radius: 2px;
  transition: width 0.3s ease;
}

/* Popover样式 - 现代黑色主题 */
:deep(.system-status-popover) {
  background: linear-gradient(135deg, #1a1a1a 0%, #2d2d2d 100%) !important;
  border: 1px solid #404040 !important;
  border-radius: 12px !important;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3) !important;
  color: #ffffff !important;
  padding: 16px !important;
}

:deep(.system-status-popover .el-popover__content) {
  padding: 0 !important;
}

.status-content {
  color: #ffffff;
}

.status-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
  margin-bottom: 5px;
}

.status-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.status-item .label {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.6);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.status-item .value {
  font-size: 14px;
  font-weight: 600;
  color: #ffffff;
}

.running-executions {
  border-top: 1px solid #404040;
  padding-top: 12px;
}

.section-title {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.8);
  margin-bottom: 8px;
  font-weight: 500;
}

.status-section {
  margin-bottom: 16px;
}

.status-section:last-child {
  margin-bottom: 0;
}

.status-section .section-title {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 10px;
  font-weight: 600;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding-bottom: 4px;
}

.status-error {
  font-size: 12px;
  color: #f56c6c;
  padding: 8px;
  background: rgba(245, 108, 108, 0.1);
  border-radius: 4px;
  border: 1px solid rgba(245, 108, 108, 0.3);
}



.execution-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.execution-item .execution-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.execution-item .execution-info .execution-name {
  font-size: 12px;
  color: #ffffff;
  font-weight: 500;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.execution-item .execution-info .execution-progress-text {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.8);
  min-width: 35px;
  text-align: right;
}

.execution-item .execution-progress {
  width: 100%;
  height: 4px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 2px;
  overflow: hidden;
}

.execution-item .execution-progress .progress-bar {
  height: 100%;
  background: linear-gradient(90deg, #409eff, #67c23a);
  border-radius: 2px;
  transition: width 0.3s ease;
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
