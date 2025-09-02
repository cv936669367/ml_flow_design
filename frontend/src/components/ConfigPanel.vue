<template>
  <div class="config-panel">
    <div class="panel-header">
      <h3>配置面板</h3>
      <el-button
        v-if="selectedNode"
        type="danger"
        size="small"
        @click="deleteNode"
      >
        删除节点
      </el-button>
    </div>

    <div class="panel-content">
      <!-- 节点配置 -->
      <div v-if="selectedNode" class="node-config">
        <div class="config-section">
          <h4>基本信息</h4>
          <el-form :model="nodeConfig" label-width="80px" size="small">
            <el-form-item label="节点id">
              <el-input
                v-model="nodeConfig.id"
                disabled
                @input="updateNodeConfig"
                placeholder="请输入节点id"
              />
            </el-form-item>
            <el-form-item label="节点名称">
              <el-input
                v-model="nodeConfig.name"
                disabled
                @input="updateNodeConfig"
                placeholder="请输入节点名称"
              />
            </el-form-item>
            <el-form-item label="节点类型">
              <el-input :value="nodeConfig.type" disabled />
            </el-form-item>
            <el-form-item label="描述">
              <el-input
                v-model="nodeConfig.description"
                type="textarea"
                :rows="2"
                @input="updateNodeConfig"
                placeholder="请输入节点描述"
              />
            </el-form-item>
          </el-form>
        </div>

        <!-- 参数配置 -->
        <div class="config-section" v-if="nodeParameters.length > 0">
          <h4>参数配置</h4>
          <el-form :model="nodeConfig.config" label-width="100px" size="small">
            <el-form-item
              v-for="param in nodeParameters"
              :key="param.name"
              :label="param.label"
              :required="param.required"
            >
              <!-- 参数连接端口 -->
              <div
                v-if="isParameterConnectable(param)"
                class="parameter-connection-wrapper"
              >
                <div class="parameter-input-port">
                  <div
                    class="port-dot parameter-port"
                    :class="{ connected: isParameterConnected(param.name) }"
                    :data-node="selectedNode?.id"
                    :data-port="param.name"
                    :data-port-type="'parameter'"
                    @mousedown="handleParameterPortMouseDown($event, param)"
                    :title="
                      isParameterConnected(param.name)
                        ? '已连接参数'
                        : '可连接参数'
                    "
                  ></div>
                  <span class="parameter-label">{{ param.label }}</span>
                  <el-button
                    v-if="isParameterConnected(param.name)"
                    type="text"
                    size="small"
                    @click="disconnectParameter(param.name)"
                    class="disconnect-btn"
                  >
                    断开连接
                  </el-button>
                </div>

                <!-- 当参数已连接时，显示连接值而不是输入框 -->
                <div
                  v-if="isParameterConnected(param.name)"
                  class="connected-parameter-value"
                >
                  <el-input
                    :value="getConnectedParameterValue(param.name)"
                    disabled
                    :placeholder="'来自连接的值'"
                  />
                </div>

                <!-- 当参数未连接时，显示正常的输入控件 -->
                <div v-else>
                  <!-- 字符串输入 -->
                  <el-input
                    v-if="param.type === 'string'"
                    v-model="nodeConfig.config[param.name]"
                    :placeholder="param.placeholder || param.default"
                    @input="updateNodeConfig"
                  />

                  <!-- 数字输入 -->
                  <el-input-number
                    v-else-if="param.type === 'number'"
                    v-model="nodeConfig.config[param.name]"
                    :min="param.min"
                    :max="param.max"
                    :step="param.step || 1"
                    :precision="param.precision"
                    @change="updateNodeConfig"
                    style="width: 100%"
                  />

                  <!-- 布尔值选择 -->
                  <el-switch
                    v-else-if="param.type === 'boolean'"
                    v-model="nodeConfig.config[param.name]"
                    @change="updateNodeConfig"
                  />

                  <!-- 选择器 -->
                  <el-select
                    v-else-if="param.type === 'select'"
                    v-model="nodeConfig.config[param.name]"
                    @change="updateNodeConfig"
                    style="width: 100%"
                    :placeholder="'请选择' + param.label"
                  >
                    <el-option
                      v-for="option in param.options"
                      :key="option.value"
                      :label="option.label"
                      :value="option.value"
                    />
                  </el-select>

                  <!-- 范围选择 -->
                  <el-slider
                    v-else-if="param.type === 'range'"
                    v-model="nodeConfig.config[param.name]"
                    :min="param.min || 0"
                    :max="param.max || 100"
                    :step="param.step || 1"
                    @change="updateNodeConfig"
                    show-input
                  />
                </div>
              </div>

              <!-- 不可连接的参数，使用原有的渲染方式 -->
              <div style="width:100%" v-else>
                <!-- 字符串输入 -->
                <el-input
                  v-if="param.type === 'string'"
                  v-model="nodeConfig.config[param.name]"
                  :placeholder="param.placeholder || param.default"
                  @input="updateNodeConfig"
                />

                <!-- 数字输入 -->
                <el-input-number
                  v-else-if="param.type === 'number'"
                  v-model="nodeConfig.config[param.name]"
                  :min="param.min"
                  :max="param.max"
                  :step="param.step || 1"
                  :precision="param.precision"
                  @change="updateNodeConfig"
                  style="width: 100%"
                />

                <!-- 布尔值选择 -->
                <el-switch
                  v-else-if="param.type === 'boolean'"
                  v-model="nodeConfig.config[param.name]"
                  @change="updateNodeConfig"
                />

                <!-- 选择器 -->
                <el-select
                  v-else-if="param.type === 'select'"
                  v-model="nodeConfig.config[param.name]"
                  @change="updateNodeConfig"
                  style="width: 100%"
                  :placeholder="'请选择' + param.label"
                >
                  <el-option
                    v-for="option in param.options"
                    :key="option.value"
                    :label="option.label"
                    :value="option.value"
                  />
                </el-select>

                <!-- 多选器 -->
                <el-select
                  v-else-if="param.type === 'multiselect'"
                  v-model="nodeConfig.config[param.name]"
                  multiple
                  @change="updateNodeConfig"
                  style="width: 100%"
                  :placeholder="'请选择' + param.label"
                >
                  <el-option
                    v-for="option in param.options"
                    :key="option.value"
                    :label="option.label"
                    :value="option.value"
                  />
                </el-select>

                <!-- 文件选择 -->
                <div v-else-if="param.type === 'file'" class="file-input">
                  <div
                    class="file-drop-zone"
                    :class="{ 'drag-over': dragOver }"
                    @dragover.prevent="handleDragOver"
                    @dragleave.prevent="handleDragLeave"
                    @drop.prevent="handleDrop($event, param)"
                  >
                    <el-input
                      v-model="nodeConfig.config[param.name]"
                      :placeholder="
                        param.placeholder || '请选择文件或拖拽到此处'
                      "
                      readonly
                    />
                    <el-button
                      type="primary"
                      size="small"
                      @click="selectFile(param)"
                      style="margin-left: 8px"
                    >
                      选择文件
                    </el-button>
                  </div>
                  <div class="file-hint">
                    支持格式: {{ param.accept || "*" }}
                  </div>
                </div>

                <!-- 范围选择 -->
                <el-slider
                  v-else-if="param.type === 'range'"
                  v-model="nodeConfig.config[param.name]"
                  :min="param.min || 0"
                  :max="param.max || 100"
                  :step="param.step || 1"
                  @change="updateNodeConfig"
                  show-input
                />

                <!-- 文本区域 -->
                <el-input
                  v-else-if="param.type === 'textarea'"
                  v-model="nodeConfig.config[param.name]"
                  type="textarea"
                  :rows="param.rows || 3"
                  :placeholder="param.placeholder"
                  @input="updateNodeConfig"
                />

                <!-- 默认文本输入 -->
                <el-input
                  v-else
                  v-model="nodeConfig.config[param.name]"
                  :placeholder="param.placeholder || param.default"
                  @input="updateNodeConfig"
                />
              </div>

              <!-- 参数说明 -->
              <div v-if="param.description" class="param-description">
                {{ param.description }}
              </div>
            </el-form-item>
          </el-form>
        </div>

        <!-- 执行状态 -->
        <div class="config-section">
          <h4>执行状态</h4>
          <div class="status-info">
            <el-tag
              :type="getStatusType(selectedNode.data.status)"
              size="small"
            >
              {{ getStatusText(selectedNode.data.status) }}
            </el-tag>
            <div v-if="selectedNode.data.error" class="error-message">
              <el-alert
                :title="selectedNode.data.error"
                type="error"
                :closable="false"
                show-icon
              />
            </div>
            <div v-if="selectedNode.data.result" class="result-info">
              <el-collapse>
                <el-collapse-item title="执行结果" name="result">
                  <pre class="result-content">{{
                    formatResult(selectedNode.data.result)
                  }}</pre>
                </el-collapse-item>
              </el-collapse>
            </div>
          </div>
        </div>

        <!-- 操作按钮 -->
        <div class="config-section">
          <h4>操作</h4>
          <div class="action-buttons">
            <el-button
              type="primary"
              size="small"
              @click="executeNode"
              :loading="selectedNode.data.status === 'running'"
              :disabled="!canExecuteNode"
            >
              执行节点
            </el-button>
            <el-button
              size="small"
              @click="resetNode"
              :disabled="selectedNode.data.status === 'running'"
            >
              重置状态
            </el-button>
            <el-button size="small" @click="duplicateNode">
              复制节点
            </el-button>
          </div>
        </div>
      </div>

      <!-- 连线配置 -->
      <div v-else-if="selectedEdge" class="edge-config">
        <div class="config-section">
          <h4>连线信息</h4>
          <el-descriptions :column="1" size="small">
            <el-descriptions-item label="起始节点">
              {{ getNodeName(selectedEdge.from) }}
            </el-descriptions-item>
            <el-descriptions-item label="起始端口">
              {{ selectedEdge.fromPort }}
            </el-descriptions-item>
            <el-descriptions-item label="目标节点">
              {{ getNodeName(selectedEdge.to) }}
            </el-descriptions-item>
            <el-descriptions-item label="目标端口">
              {{ selectedEdge.toPort }}
            </el-descriptions-item>
          </el-descriptions>

          <div class="action-buttons" style="margin-top: 16px">
            <el-button type="danger" size="small" @click="deleteEdge">
              删除连线
            </el-button>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-else class="empty-state">
        <el-empty description="请选择节点或连线进行配置" :image-size="100" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { useFlowStore } from "@/stores/flowStore";
import { getNodeDefinition } from "@/utils/nodeTypes";

const props = defineProps({
  selectedNode: {
    type: Object,
    default: null,
  },
  selectedEdge: {
    type: Object,
    default: null,
  },
});

const emit = defineEmits([
  "update-node",
  "delete-node",
  "delete-edge",
  "execute-node",
]);

// 状态管理
const flowStore = useFlowStore();

// 节点配置数据
const nodeConfig = ref({
  id: "",
  name: "",
  type: "",
  description: "",
  config: {},
});

// 拖拽状态
const dragOver = ref(false);

// 计算属性
const nodeParameters = computed(() => {
  if (!props.selectedNode) return [];

  const nodeDefinition = getNodeDefinition(props.selectedNode.data.type);
  if (!nodeDefinition?.config) return [];

  // 将config对象转换为parameters数组格式
  return Object.entries(nodeDefinition.config).map(([name, config]) => ({
    name,
    label: config.label,
    type: config.type,
    required: config.required || false,
    default: config.default,
    options: config.options,
    min: config.min,
    max: config.max,
    step: config.step,
    precision: config.precision,
    placeholder: config.placeholder,
    description: config.description,
    accept: config.accept,
    multiple: config.multiple,
    rows: config.rows,
    connectable: config.connectable || false,
    acceptedTypes: config.acceptedTypes || [],
  }));
});

const canExecuteNode = computed(() => {
  if (!props.selectedNode) return false;

  // 检查必需参数是否已填写
  const requiredParams = nodeParameters.value.filter((p) => p.required);
  return requiredParams.every((param) => {
    const value = nodeConfig.value.config[param.name];
    return value !== undefined && value !== null && value !== "";
  });
});

// 监听选中节点变化
watch(
  () => props.selectedNode,
  (newNode) => {
    if (newNode) {
      nodeConfig.value = {
        id: newNode.id || "",
        name: newNode.text || "",
        type: newNode.data.type || "",
        description: newNode.data.description || "",
        config: { ...newNode.data.config },
      };

      // 初始化默认参数值
      nodeParameters.value.forEach((param) => {
        if (
          nodeConfig.value.config[param.name] === undefined &&
          param.default !== undefined
        ) {
          nodeConfig.value.config[param.name] = param.default;
        }
      });
    }
  },
  { immediate: true },
);

// 更新节点配置
const updateNodeConfig = () => {
  if (!props.selectedNode) return;

  const updatedNode = {
    ...props.selectedNode,
    text: nodeConfig.value.name,
    data: {
      ...props.selectedNode.data,
      description: nodeConfig.value.description,
      config: { ...nodeConfig.value.config },
    },
  };

  emit("update-node", updatedNode);
};

// 删除节点
const deleteNode = async () => {
  try {
    await ElMessageBox.confirm(
      "确定要删除这个节点吗？这将同时删除相关的连线。",
      "确认删除",
      {
        confirmButtonText: "确定",
        cancelButtonText: "取消",
        type: "warning",
      },
    );

    emit("delete-node", props.selectedNode);
    ElMessage.success("节点已删除");
  } catch {
    // 用户取消删除
  }
};

// 删除连线
const deleteEdge = async () => {
  try {
    await ElMessageBox.confirm("确定要删除这条连线吗？", "确认删除", {
      confirmButtonText: "确定",
      cancelButtonText: "取消",
      type: "warning",
    });

    emit("delete-edge", props.selectedEdge);
    ElMessage.success("连线已删除");
  } catch {
    // 用户取消删除
  }
};

// 执行节点
const executeNode = () => {
  if (!props.selectedNode) return;

  emit("execute-node", props.selectedNode);
};

// 重置节点状态
const resetNode = () => {
  if (!props.selectedNode) return;

  const updatedNode = {
    ...props.selectedNode,
    data: {
      ...props.selectedNode.data,
      status: "pending",
      error: null,
      result: null,
    },
  };

  emit("update-node", updatedNode);
  ElMessage.success("节点状态已重置");
};

// 参数连接相关方法
const isParameterConnectable = (param) => {
  return param.connectable === true;
};

const isParameterConnected = (paramName) => {
  if (!props.selectedNode) return false;
  return flowStore.isParameterConnected(props.selectedNode.id, paramName);
};

const getParameterConnectionSource = (paramName) => {
  if (!props.selectedNode) return "";
  const connections = flowStore.getParameterConnections(props.selectedNode.id);
  const connection = connections.find(
    (conn) => conn.parameterName === paramName,
  );
  if (connection) {
    const sourceNode = flowStore.nodes.find(
      (node) => node.id === connection.from,
    );
    return sourceNode ? sourceNode.text || sourceNode.data.type : "未知节点";
  }
  return "";
};

const getConnectedParameterValue = (paramName) => {
  if (!props.selectedNode) return "";
  const value = flowStore.getParameterValue(props.selectedNode.id, paramName);
  return value !== undefined ? String(value) : "等待连接值";
};

const disconnectParameter = (paramName) => {
  if (!props.selectedNode) return;

  const connections = flowStore.getParameterConnections(props.selectedNode.id);
  const connection = connections.find(
    (conn) => conn.parameterName === paramName,
  );

  if (connection) {
    flowStore.removeEdge(connection.id);
    ElMessage.success("参数连接已断开");
  }
};

// 处理参数端口鼠标按下事件
const handleParameterPortMouseDown = (event, param) => {
  // 阻止事件冒泡，避免触发其他事件
  event.preventDefault();
  event.stopPropagation();

  // 获取端口位置
  const rect = event.target.getBoundingClientRect();
  const portPosition = {
    x: rect.left + rect.width / 2,
    y: rect.top + rect.height / 2,
  };

  // 创建自定义事件
  const customEvent = new CustomEvent("parameter-port-mousedown", {
    detail: {
      nodeId: props.selectedNode.id,
      parameterName: param.name,
      portPosition: portPosition,
    },
    bubbles: true,
  });

  // 触发自定义事件
  document.dispatchEvent(customEvent);
};

// 复制节点
const duplicateNode = () => {
  if (!props.selectedNode) return;

  const newNode = {
    ...props.selectedNode,
    id: undefined, // 让系统生成新ID
    text: props.selectedNode.text + " (副本)",
    x: props.selectedNode.x + 20,
    y: props.selectedNode.y + 20,
    data: {
      ...props.selectedNode.data,
      status: "pending",
      error: null,
      result: null,
    },
  };

  flowStore.addNode(newNode.data, { x: newNode.x, y: newNode.y });
  ElMessage.success("节点已复制");
};

// 选择文件
const selectFile = (param) => {
  // 创建文件输入元素
  const input = document.createElement("input");
  input.type = "file";
  input.accept = param.accept || "*";
  input.multiple = param.multiple || false;
  input.onchange = (event) => {
    const files = event.target.files;
    console.log(files, "files");
    if (files && files.length == 1) {
      nodeConfig.value.config[param.name] = files[0].name;
      updateNodeConfig();
    } else {
      ElMessage.error("请选择一个文件");
    }
  };

  input.click();
};

// 拖拽处理方法
const handleDragOver = (event) => {
  event.preventDefault();
  dragOver.value = true;
};

const handleDragLeave = (event) => {
  event.preventDefault();
  dragOver.value = false;
};

const handleDrop = (event, param) => {
  event.preventDefault();
  dragOver.value = false;

  const files = event.dataTransfer.files;
  if (files && files.length > 0) {
    // 检查文件类型
    const file = files[0];
    const fileName = file.name;
    const fileExtension = "." + fileName.split(".").pop().toLowerCase();

    // 验证文件格式
    if (param.accept && param.accept !== "*") {
      const acceptedTypes = param.accept.split(",").map((type) => type.trim());
      const isValidType = acceptedTypes.some((type) => {
        if (type.startsWith(".")) {
          return fileExtension === type;
        }
        return file.type.includes(type);
      });

      if (!isValidType) {
        ElMessage.error(`不支持的文件格式，请选择 ${param.accept} 格式的文件`);
        return;
      }
    }

    // 设置文件路径
    if (param.multiple) {
      nodeConfig.value.config[param.name] = Array.from(files)
        .map((f) => f.name)
        .join(", ");
    } else {
      nodeConfig.value.config[param.name] = fileName;
    }

    updateNodeConfig();
    ElMessage.success("文件上传成功");
  }
};

// 获取状态类型
const getStatusType = (status) => {
  const statusMap = {
    pending: "",
    running: "warning",
    success: "success",
    error: "danger",
  };
  return statusMap[status] || "";
};

// 获取状态文本
const getStatusText = (status) => {
  const statusMap = {
    pending: "待执行",
    running: "执行中",
    success: "执行成功",
    error: "执行失败",
  };
  return statusMap[status] || "未知状态";
};

// 获取节点名称
const getNodeName = (nodeId) => {
  const node = flowStore.nodes.find((n) => n.id === nodeId);
  return node ? node.text : nodeId;
};

// 格式化结果
const formatResult = (result) => {
  if (typeof result === "object") {
    return JSON.stringify(result, null, 2);
  }
  return String(result);
};
</script>

<style scoped>
.config-panel {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #2a2a2a;
}

.panel-header {
  padding: 16px;
  border-bottom: 1px solid #404040;
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #333333;
}

.panel-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 500;
  color: #ffffff;
}

.panel-content {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
  background: #2a2a2a;
}

.config-section {
  margin-bottom: 24px;
}

.config-section h4 {
  margin: 0 0 12px 0;
  font-size: 14px;
  font-weight: 500;
  color: #cccccc;
  border-bottom: 1px solid #404040;
  padding-bottom: 8px;
}

.file-input {
  display: flex;
  align-items: center;
}

.param-description {
  font-size: 12px;
  color: #aaaaaa;
  margin-top: 4px;
  line-height: 1.4;
}

.status-info {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.error-message {
  margin-top: 8px;
}

.result-content {
  background: #1a1a1a;
  padding: 12px;
  border-radius: 4px;
  font-size: 12px;
  line-height: 1.4;
  max-height: 200px;
  overflow-y: auto;
  white-space: pre-wrap;
  word-break: break-all;
  color: #ffffff;
  border: 1px solid #404040;
}

.action-buttons {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.empty-state {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 200px;
}

.node-config,
.edge-config {
  height: 100%;
}

/* 滚动条样式 */
.panel-content::-webkit-scrollbar {
  width: 6px;
}

.panel-content::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.panel-content::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.panel-content::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 表单样式调整 */
:deep(.el-form-item) {
  margin-bottom: 16px;
}

:deep(.el-form-item__label) {
  font-size: 12px;
  color: #cccccc;
}

:deep(.el-input__inner),
:deep(.el-textarea__inner) {
  font-size: 12px;
  background-color: #3a3a3a !important;
  border-color: #505050 !important;
  color: #ffffff !important;
}

:deep(.el-input__inner:focus),
:deep(.el-textarea__inner:focus) {
  border-color: #00d4ff !important;
  box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.2) !important;
}

:deep(.el-select) {
  width: 100%;
}

:deep(.el-select .el-input__inner) {
  background-color: #3a3a3a !important;
  border-color: #505050 !important;
  color: #ffffff !important;
  height: 32px !important;
  line-height: 32px !important;
}

:deep(.el-select .el-input__inner:focus) {
  border-color: #00d4ff !important;
  box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.2) !important;
}

:deep(.el-select-dropdown) {
  background-color: #3a3a3a !important;
  border-color: #505050 !important;
}

:deep(.el-select-dropdown .el-select-dropdown__item) {
  background-color: #3a3a3a !important;
  color: #ffffff !important;
  font-size: 12px !important;
  height: 32px !important;
  line-height: 32px !important;
}

:deep(.el-select-dropdown .el-select-dropdown__item:hover) {
  background-color: #4a4a4a !important;
}

:deep(.el-select-dropdown .el-select-dropdown__item.selected) {
  background-color: #00d4ff !important;
  color: #ffffff !important;
}

/* 折叠面板样式 */
:deep(.el-collapse) {
  border: none;
}

:deep(.el-collapse-item__header) {
  font-size: 12px;
  background: #333333 !important;
  border: 1px solid #505050 !important;
  border-radius: 4px;
  padding: 0 12px;
  color: #ffffff !important;
}

:deep(.el-collapse-item__content) {
  padding: 0;
  border: none;
  background: #2a2a2a !important;
}

/* 描述列表样式 */
:deep(.el-descriptions__label) {
  font-size: 12px;
  color: #aaaaaa;
}

/* 参数连接样式 */
.parameter-connection-wrapper {
  width: 100%;
}

.parameter-input-port {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  padding: 8px;
  background: #333333;
  border-radius: 4px;
  border: 1px solid #404040;
}

.parameter-port {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: #666666;
  border: 2px solid #888888;
  cursor: pointer;
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.parameter-port:hover {
  background: #4caf50;
  border-color: #4caf50;
  transform: scale(1.1);
}

.parameter-port.connected {
  background: #4caf50;
  border-color: #4caf50;
}

.parameter-label {
  color: #ffffff;
  font-size: 14px;
  flex: 1;
}

.disconnect-btn {
  color: #ff6b6b !important;
  padding: 0 !important;
  min-height: auto !important;
}

.connected-parameter-value {
  margin-top: 4px;
}

.connected-parameter-value .el-input {
  opacity: 0.8;
}

.connected-parameter-value .el-input__inner {
  background-color: #2d4a2d !important;
  border-color: #4caf50 !important;
  color: #a5d6a7 !important;
}

:deep(.el-descriptions__content) {
  font-size: 12px;
  color: #ffffff;
}

/* 文件拖拽区域样式 */
.file-input {
  width: 100%;
}

.file-drop-zone {
  display: flex;
  align-items: center;
  padding: 8px;
  border: 2px dashed #505050;
  border-radius: 6px;
  background: #3a3a3a;
  transition: all 0.3s ease;
  cursor: pointer;
}

.file-drop-zone:hover {
  border-color: #00d4ff;
  background: #404040;
}

.file-drop-zone.drag-over {
  border-color: #00d4ff;
  background: #404040;
  box-shadow: 0 0 0 2px rgba(0, 212, 255, 0.2);
}

.file-hint {
  font-size: 11px;
  color: #aaaaaa;
  margin-top: 4px;
  text-align: center;
}
</style>
