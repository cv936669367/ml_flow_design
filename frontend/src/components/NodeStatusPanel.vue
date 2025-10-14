<template>
  <div class="node-status-panel" v-if="node && (flowStore.currentExecutionId || hasExecutionData)" @wheel.stop
    @scroll.stop>
    <!-- 状态头部 -->
    <div class="status-header" @click="toggleExpanded">
      <div class="status-info">
        <el-icon class="expand-icon" :class="{ expanded: isExpanded }">
          <ArrowRight />
        </el-icon>
        <span class="node-name">{{ node.text }}</span>
        <el-tag :type="getStatusType(getCurrentStatus())" size="small" class="status-tag">
          {{ getStatusText(getCurrentStatus()) }}
        </el-tag>
      </div>
      <div class="status-actions">
        <el-button v-if="getCurrentStatus() !== 'running'" size="small" type="primary"
          @click.stop="$emit('execute-node', node)" :disabled="disabled">
          执行
        </el-button>
      </div>
    </div>

    <!-- 展开内容 -->
    <div class="status-content" v-show="isExpanded">
      <!-- 执行信息 -->
      <div class="info-section" v-if="hasExecutionInfo">
        <h4>执行信息</h4>
        <div class="info-item">
          <span class="label">状态:</span>
          <span class="value">{{ getStatusText(getCurrentStatus()) }}</span>
        </div>
        <div class="info-item" v-if="node.executionData?.execution_id">
          <span class="label">执行ID:</span>
          <span class="value">{{ node.executionData.execution_id }}</span>
        </div>
        <div class="info-item" v-if="node.executionData?.node_type">
          <span class="label">节点类型:</span>
          <span class="value">{{ node.executionData.node_type }}</span>
        </div>
        <div class="info-item" v-if="node.executionData?.category">
          <span class="label">分类:</span>
          <span class="value">{{ node.executionData.category }}</span>
        </div>
        <div class="info-item" v-if="node.executionData?.start_time">
          <span class="label">开始时间:</span>
          <span class="value">{{ formatTime(node.executionData.start_time) }}</span>
        </div>
        <div class="info-item" v-if="node.executionData?.end_time">
          <span class="label">结束时间:</span>
          <span class="value">{{ formatTime(node.executionData.end_time) }}</span>
        </div>
        <div class="info-item" v-if="node.executionData?.duration">
          <span class="label">执行时长:</span>
          <span class="value">{{ node.executionData.duration }}</span>
        </div>
        <!-- 调试信息 -->
        <!-- <div class="info-item" style="color: #666; font-size: 10px;">
          <span class="label">调试:</span>
          <span class="value" style="width: 100%;height: 200px;overflow: auto;">{{ JSON.stringify(node.executionData,
            null, 2)
          }}</span>
        </div> -->
      </div>

      <!-- 输入参数 -->
      <div class="info-section">
        <h4>输入参数</h4>
        <div class="params-container">
          <div v-for="input in node.data?.inputs || []" :key="input.name" class="param-item">
            <div class="param-header">
              <span class="param-name">{{ input.label || input.name }}</span>
              <el-tag size="small" class="param-type">{{ input.type }}</el-tag>
            </div>
            <!-- <div class="param-value">
              <template v-if="getInputValue(input.name)">
                <pre class="value-display">{{
                  formatValue(getInputValue(input.name))
                }}</pre>
              </template>
<span v-else class="no-value">暂无数据</span>
</div> -->
          </div>
          <div v-if="!node.data?.inputs?.length" class="no-params">
            该节点无输入参数
          </div>
        </div>
      </div>

      <!-- 输出结果 -->
      <div class="info-section">
        <h4>输出结果</h4>
        <div class="params-container">
          <div v-for="output in node.data?.outputs || []" :key="output.name" class="param-item">
            <div class="param-header">
              <span class="param-name">{{ output.name || output.label }}</span>
              <el-tag size="small" class="param-type">{{ output.type }}</el-tag>
            </div>
            <div class="param-value">
              <template v-if="getOutputValue(output.name)">
                <template v-if="isMinioRef(getOutputValue(output.name))">
                  <el-button style="width: 100%;" size="small" type="primary"
                    @click.stop="downloadData(getOutputValue(output.name))">
                    下载文件
                  </el-button>
                </template>
                <template v-else>
                  <div class="value-display-wrapper">
                    <pre class="value-display">{{
                      formatValue(getOutputValue(output.name))
                    }}</pre>
                    <el-button class="copy-btn" circle size="small"
                      @click.stop="copyText(formatValue(getOutputValue(output.name)))" title="复制">
                      <el-icon>
                        <CopyDocument />
                      </el-icon>
                    </el-button>
                  </div>
                </template>
              </template>
              <span v-else class="no-value">暂无数据</span>
            </div>
          </div>
          <div v-if="!node.data?.outputs?.length" class="no-params">
            该节点无输出结果
          </div>
        </div>
      </div>

      <!-- executionData中的输出 -->
      <div class="info-section" v-if="node.executionData?.output">
        <h4>执行输出</h4>
        <div class="output-content">
          <pre class="value-display">{{ formatValue(node.executionData.output) }}</pre>
        </div>
      </div>

      <!-- 执行日志 -->
      <div class="info-section">
        <h4>执行日志</h4>
        <div class="logs-container">
          <template v-if="node.executionData?.message">
            <div class="log-item log-success">
              <span class="log-level">[SUCCESS]</span>
              <span class="log-message">{{ node.executionData.message }}</span>
            </div>
          </template>
          <template v-else-if="node.executionData?.error">
            <div class="log-item log-error">
              <span class="log-level">[ERROR]</span>
              <span class="log-message">{{ node.executionData.error }}</span>
            </div>
          </template>
          <div v-else class="no-logs">暂无执行日志</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from "vue";
import { ArrowRight, CopyDocument } from "@element-plus/icons-vue";
import { useFlowStore } from "@/stores/flowStore";
import { ElMessage } from "element-plus";
import { api } from "@/api";

// Props
const props = defineProps({
  node: {
    type: Object,
    required: true,
  },
  disabled: {
    type: Boolean,
    default: false,
  },
});

// Emits
defineEmits(["execute-node"]);

// Store
const flowStore = useFlowStore();

// 状态
const isExpanded = ref(false);

// 计算属性：检查节点是否有执行数据
const hasExecutionData = computed(() => {
  if (!props.node?.data) return false;

  // 检查是否有状态、输出数据、日志或错误信息，或者executionData
  return (
    !!props.node?.executionData
  );
});

// 计算属性：检查是否有执行信息
const hasExecutionInfo = computed(() => {
  console.log('hasExecutionInfo检查:', {
    hasExecutionData: !!props.node?.executionData,
    executionData: props.node?.executionData,
    status: props.node?.executionData?.status,
    dataStatus: props.node?.data?.status
  });

  return props.node?.executionData &&
    Object.keys(props.node.executionData).length > 0;
});

// 方法
const toggleExpanded = () => {
  isExpanded.value = !isExpanded.value;
};

const getStatusType = (status) => {
  const statusMap = {
    pending: "",
    running: "warning",
    success: "success",
    error: "danger",
  };
  return statusMap[status] || "";
};

const getStatusText = (status) => {
  const statusMap = {
    pending: "待执行",
    running: "执行中",
    success: "成功",
    error: "失败",
  };
  return statusMap[status] || "未知";
};

const formatTime = (timestamp) => {
  if (!timestamp) return "";
  return new Date(timestamp).toLocaleString("zh-CN");
};

const formatValue = (value) => {
  if (value === null || value === undefined) return "null";
  if (typeof value === "object") {
    return JSON.stringify(value, null, 2);
  }
  return String(value);
};

const getInputValue = (inputName) => {
  // 从连接的上游节点获取输入数据
  const incomingEdges = flowStore.edges.filter(
    (edge) => edge.to === props.node.id && edge.toPort === inputName,
  );

  if (incomingEdges.length > 0) {
    const sourceEdge = incomingEdges[0];
    const sourceNode = flowStore.nodes.find((n) => n.id === sourceEdge.from);
    if (sourceNode && sourceNode.data?.output_data) {
      return sourceNode.data.output_data[sourceEdge.fromPort];
    }
  }

  return null;
};

const getOutputValue = (outputName) => {
  // 优先从executionData中获取输出数据
  if (props.node.executionData?.output) {
    return props.node.executionData.output[outputName];
  }
  // 回退到原有的output_data
  return props.node.data?.output_data?.[outputName];
};


// 获取执行时长
const getExecutionDuration = () => {
  if (props.node.executionData?.duration) {
    return props.node.executionData.duration;
  }
  if (props.node.data?.execution_time) {
    return `${props.node.data.execution_time}ms`;
  }
  return null;
};

// 获取开始时间
const getStartTime = () => {
  return props.node.executionData?.start_time;
};

// 获取结束时间
const getEndTime = () => {
  return props.node.executionData?.end_time;
};

// 获取执行ID
const getExecutionId = () => {
  return props.node.executionData?.execution_id;
};

// 获取当前状态
const getCurrentStatus = () => {
  return props.node?.executionData?.status;
};

// ====== MinIO下载相关 ======
const isMinioRef = (val) => {
  if (!val || typeof val !== 'object') return false;
  // 支持 object_name 或 objectName 两种键名
  const hasBucket = 'bucket' in val;
  const hasObjectName = ('object_name' in val) || ('objectName' in val);
  return hasBucket && hasObjectName;
};

const downloadData = async (val) => {
  try {
    const bucket = val.bucket;
    const objectName = val.object_name || val.objectName;
    const resp = await api.fileStorage.getDownloadUrl(bucket, objectName);
    if (resp?.success && resp?.data?.downloadUrl) {
      const url = resp.data.downloadUrl;
      window.open(url, '_blank');
    } else {
      ElMessage.error('获取下载链接失败');
    }
  } catch (e) {
    console.error('下载失败', e);
    ElMessage.error('下载失败，请稍后重试');
  }
};

// 复制到剪贴板
const copyText = async (text) => {
  try {
    await navigator.clipboard.writeText(text || "");
    ElMessage.success("已复制到剪贴板");
  } catch (e) {
    console.error("复制失败", e);
    ElMessage.error("复制失败，请稍后重试");
  }
};
</script>

<style scoped>
.node-status-panel {
  background: linear-gradient(135deg, #2a2a2a 0%, #1e1e1e 100%);
  border: 1px solid #404040;
  border-radius: 12px;
  margin-bottom: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
  transition: all 0.3s ease;
}

.node-status-panel:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
}

.status-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 20px;
  background: linear-gradient(135deg, #3a3a3a 0%, #2d2d2d 100%);
  cursor: pointer;
  transition: all 0.3s ease;
  border-bottom: 1px solid rgba(64, 64, 64, 0.5);
}

.status-header:hover {
  background: linear-gradient(135deg, #4a4a4a 0%, #3d3d3d 100%);
  border-bottom-color: rgba(64, 64, 64, 0.8);
}

.status-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.expand-icon {
  transition: all 0.3s ease;
  color: #999999;
  font-size: 16px;
}

.expand-icon.expanded {
  transform: rotate(90deg);
  color: #00d4ff;
}

.node-name {
  font-weight: 600;
  color: #ffffff;
  font-size: 15px;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
}

.status-tag {
  margin-left: 12px;
  border-radius: 20px;
  padding: 4px 12px;
  font-weight: 500;
  text-transform: uppercase;
  font-size: 11px;
  letter-spacing: 0.5px;
}

.status-content {
  padding: 20px;
  background: linear-gradient(135deg, #1a1a1a 0%, #0f0f0f 100%);
}

.info-section {
  margin-bottom: 24px;
  background: rgba(42, 42, 42, 0.6);
  border-radius: 8px;
  padding: 16px;
  border: 1px solid rgba(64, 64, 64, 0.3);
}

.info-section:last-child {
  margin-bottom: 0;
}

.info-section h4 {
  margin: 0 0 16px 0;
  color: #00d4ff;
  font-size: 14px;
  font-weight: 600;
  border-bottom: 2px solid rgba(0, 212, 255, 0.3);
  padding-bottom: 8px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 12px;
}

.info-item .label {
  color: #999999;
}

.info-item .value {
  color: #ffffff;
}

.params-container {
  max-height: 200px;
  overflow-y: auto;
}

.param-item {
  margin-bottom: 16px;
  padding: 12px;
  background: linear-gradient(135deg, #1a1a1a 0%, #0d0d0d 100%);
  border-radius: 8px;
  border: 1px solid rgba(64, 64, 64, 0.5);
  transition: all 0.3s ease;
}

.param-item:hover {
  border-color: rgba(0, 212, 255, 0.3);
  box-shadow: 0 2px 8px rgba(0, 212, 255, 0.1);
}

.param-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.param-name {
  font-weight: 600;
  color: #ffffff;
  font-size: 13px;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
}

.param-type {
  font-size: 10px;
  background: linear-gradient(135deg, #00d4ff 0%, #0099cc 100%);
  color: #000;
  padding: 2px 8px;
  border-radius: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.3px;
}

.param-value {
  font-size: 11px;
}

.value-display {
  background: linear-gradient(135deg, #0a0a0a 0%, #000000 100%);
  border: 1px solid rgba(0, 212, 255, 0.2);
  border-radius: 6px;
  padding: 10px;
  margin: 0;
  color: #e6e6e6;
  font-family: "JetBrains Mono", "Fira Code", "Courier New", monospace;
  font-size: 11px;
  line-height: 1.5;
  max-height: 120px;
  overflow-y: auto;
  white-space: pre-wrap;
  word-break: break-all;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.3);
}

.value-display-wrapper {
  position: relative;
}

.copy-btn {
  position: absolute;
  top: 6px;
  left: 6px;
  opacity: 0;
  transition: opacity 0.2s ease;
  background: rgba(85, 0, 255, 0.15);
  border: 1px solid rgba(0, 213, 255, 0.3);
}

.value-display-wrapper:hover .copy-btn {
  opacity: 1;
}

.no-value,
.no-params,
.no-logs {
  color: #666666;
  font-style: italic;
  font-size: 11px;
  text-align: center;
  padding: 12px;
}

.logs-container {
  max-height: 180px;
  overflow-y: auto;
  background: linear-gradient(135deg, #1a1a1a 0%, #0d0d0d 100%);
  border: 1px solid rgba(64, 64, 64, 0.5);
  border-radius: 8px;
  padding: 12px;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.3);
}

.log-item {
  display: flex;
  gap: 12px;
  margin-bottom: 6px;
  font-size: 11px;
  line-height: 1.5;
  padding: 4px 8px;
  border-radius: 4px;
  transition: background-color 0.2s ease;
}

.log-item:hover {
  background: rgba(42, 42, 42, 0.3);
}

.log-time {
  color: #888888;
  min-width: 90px;
  font-family: "JetBrains Mono", monospace;
  font-size: 10px;
}

.log-level {
  min-width: 60px;
  font-weight: 600;
  padding: 2px 6px;
  border-radius: 4px;
  text-align: center;
  font-size: 9px;
  text-transform: uppercase;
  letter-spacing: 0.3px;
}

.log-message {
  flex: 1;
  color: #e6e6e6;
  font-family: "JetBrains Mono", monospace;
}

.log-info .log-level {
  background: linear-gradient(135deg, #409eff 0%, #3388dd 100%);
  color: #ffffff;
}

.log-warning .log-level {
  background: linear-gradient(135deg, #e6a23c 0%, #cc8800 100%);
  color: #ffffff;
}

.log-error .log-level {
  background: linear-gradient(135deg, #f56c6c 0%, #dd4444 100%);
  color: #ffffff;
}

.log-success .log-level {
  background: linear-gradient(135deg, #67c23a 0%, #55aa22 100%);
  color: #ffffff;
}
</style>
