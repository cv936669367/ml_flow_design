<template>
  <div class="config-panel">
    <div class="panel-header">
      <h3>配置面板</h3>
      <el-button v-if="selectedNode" type="danger" size="small" @click="deleteNode">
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
              <el-input v-model="nodeConfig.id" disabled @input="updateNodeConfig" placeholder="请输入节点id" />
            </el-form-item>
            <el-form-item label="节点名称">
              <el-input v-model="nodeConfig.name" disabled @input="updateNodeConfig" placeholder="请输入节点名称" />
            </el-form-item>
            <el-form-item label="节点类型">
              <el-input :value="nodeConfig.type" disabled />
            </el-form-item>
            <el-form-item label="描述">
              <el-input v-model="nodeConfig.description" type="textarea" :rows="2" @input="updateNodeConfig"
                placeholder="请输入节点描述" />
            </el-form-item>
          </el-form>
        </div>

        <!-- 参数配置 -->
        <div class="config-section" v-if="nodeParameters.length > 0">
          <h4>参数配置</h4>
          <el-form :model="nodeConfig.config" label-width="100px" size="small">
            <template v-for="param in nodeParameters">
              <el-form-item :key="param.name" v-if="param.show != false" :label="param.label"
                :required="param.required">
                <div style="width:100%">
                  <!-- 字符串输入 -->
                  <el-input v-if="param.type === 'string'" v-model="nodeConfig.config[param.name]"
                    :placeholder="param.placeholder || param.default" @input="updateNodeConfig" />
                  <!-- 字符串输入 -->
                  <el-input v-else-if="param.type === 'password'" type="password" show-password
                    v-model="nodeConfig.config[param.name]" :placeholder="param.placeholder || param.default"
                    @input="updateNodeConfig" />
                  <!-- 数字输入 -->
                  <el-input-number v-else-if="param.type === 'number'" v-model="nodeConfig.config[param.name]"
                    :min="param.min" :max="param.max" :step="param.step || 1" :precision="param.precision"
                    @change="updateNodeConfig" style="width: 100%" />

                  <!-- 布尔值选择 -->
                  <el-switch v-else-if="param.type === 'boolean'" v-model="nodeConfig.config[param.name]"
                    @change="updateNodeConfig" />

                  <!-- 选择器 -->
                  <div v-else-if="param.type === 'select'" class="multiselect-with-refresh">
                    <el-select filterable clearable v-model="nodeConfig.config[param.name]" @change="updateNodeConfig"
                      style="width: 100%" :placeholder="'请选择' + param.label">
                      <el-option v-for="option in param.options" :key="option.value" :label="option.label"
                        :value="option.value" />
                    </el-select>
                    <el-button v-if="param.refresh_button" type="primary" size="small" :icon="Refresh"
                      :loading="refreshLoading[param.name]" @click="refreshOptions(param)"
                      style="margin-left: 8px; margin-top: 4px;">
                      刷新选项
                    </el-button>
                  </div>

                  <!-- 多选器 -->
                  <div v-else-if="param.type === 'multiselect'" class="multiselect-with-refresh">
                    <el-select filterable clearable v-model="nodeConfig.config[param.name]" multiple collapse-tags
                      collapse-tags-tooltip :max-collapse-tags="1" @change="handleMultiselectChange(param)"
                      style="width: 100%" :placeholder="'请选择' + param.label" popper-class="custom-multiselect-header">
                      <template #header>
                        <el-checkbox :model-value="getCheckAllState(param).checkAll"
                          :indeterminate="getCheckAllState(param).indeterminate"
                          @change="handleCheckAll(param, $event)">
                          全选
                        </el-checkbox>
                      </template>
                      <el-option v-for="option in param.options" :key="option.value" :label="option.label"
                        :value="option.value" />
                    </el-select>
                    <el-button v-if="param.refresh_button" type="primary" size="small" :icon="Refresh"
                      :loading="refreshLoading[param.name]" @click="refreshOptions(param)"
                      style="margin-left: 8px; margin-top: 4px;">
                      刷新选项
                    </el-button>
                  </div>

                  <!-- 文件选择 -->
                  <div v-else-if="param.type === 'file'" class="file-upload-container">
                    <!-- 空状态：显示拖拽区域 -->
                    <div v-if="!nodeConfig.config[param.name]" class="file-drop-zone" :class="{ 'drag-over': dragOver }"
                      @dragover.prevent="handleDragOver" @dragleave.prevent="handleDragLeave"
                      @drop.prevent="handleDrop($event, param)" @click="selectFile(param)">
                      <div class="drop-zone-content">
                        <el-icon class="upload-icon" :size="32">
                          <Upload />
                        </el-icon>
                        <div class="upload-text">
                          <div class="primary-text">点击选择文件或拖拽到此处</div>
                          <div class="secondary-text">支持格式: {{ param.accept || "所有格式" }}</div>
                        </div>
                      </div>
                    </div>

                    <!-- 已上传状态：显示文件信息 -->
                    <div v-else class="file-uploaded">
                      <div class="file-info">
                        <el-icon class="file-icon" :size="20">
                          <Document />
                        </el-icon>
                        <div class="file-details">
                          <div class="file-name">{{ nodeConfig.config.file_name }}</div>
                          <!-- <div class="file-path">{{ nodeConfig.config[param.name] }}</div> -->
                        </div>
                        <el-button type="danger" size="small" :icon="Delete" circle @click="removeFile(param)"
                          class="delete-btn">
                        </el-button>
                      </div>
                    </div>
                  </div>

                  <!-- 范围选择 -->
                  <el-slider v-else-if="param.type === 'range'" v-model="nodeConfig.config[param.name]"
                    :min="param.min || 0" :max="param.max || 100" :step="param.step || 1" @change="updateNodeConfig"
                    show-input />

                  <!-- 文本区域 -->
                  <el-input v-else-if="param.type === 'textarea'" v-model="nodeConfig.config[param.name]"
                    type="textarea" :rows="param.rows || 3" :placeholder="param.placeholder"
                    @input="updateNodeConfig" />

                  <!-- Excel行列选择器 -->
                  <ExcelSelectColRow v-else-if="param.type === 'excelSelectColRow'" :min="param.min || 0"
                    v-model="nodeConfig.config[param.name]" :excel-config="getExcelConfig()"
                    :selection-type="param.selectionType || 'row'"
                    @update:modelValue="updateExcelSelection(param.name, $event)"
                    @selection-change="updateNodeConfig" />

                  <!-- 目标函数输入 -->
                  <ObjectiveFunctionInput v-else-if="param.type === 'objective_function'"
                    v-model="nodeConfig.config[param.name]" :placeholder="param.placeholder"
                    @update:modelValue="updateNodeConfig" />

                  <!-- 变量边界输入 -->
                  <BoundsInput v-else-if="param.type === 'bounds'" v-model="nodeConfig.config[param.name]"
                    :excel-config="getExcelConfig()" :nodeParams="param" @update:modelValue="updateNodeConfig" />

                  <!-- 约束条件输入 -->
                  <ConstraintsInput v-else-if="param.type === 'constraints'" v-model="nodeConfig.config[param.name]"
                    @update:modelValue="updateNodeConfig" />
                  <AddDeriveColumnsInput v-else-if="param.type === 'addDeriveColumns'" :nodeParams="param"
                    v-model="nodeConfig.config[param.name]" @update:modelValue="updateNodeConfig" />
                  <!-- 默认文本输入 -->
                  <el-input v-else v-model="nodeConfig.config[param.name]"
                    :placeholder="param.placeholder || param.default" @input="updateNodeConfig" />
                </div>

                <!-- 参数说明 -->
                <div v-if="param.description" class="param-description">
                  {{ param.description }}
                </div>
              </el-form-item>
            </template>
          </el-form>
        </div>

        <!-- 执行状态 -->
        <div class="config-section">
          <h4>执行状态</h4>
          <div class="status-info">
            <el-tag :type="getStatusType(selectedNode?.executionData?.status)" size="small">
              {{ getStatusText(getCurrentStatus()) }}
            </el-tag>
            <div v-if="selectedNode.data.error" class="error-message">
              <el-alert :title="selectedNode.data.error" type="error" :closable="false" show-icon />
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
            <div class="button-row">
              <el-button type="success" size="small" @click="executePreviousNodes" :loading="isExecutingPrevious"
                :disabled="!canExecutePreviousNodes" class="action-btn">
                <el-icon>
                  <CaretRight />
                </el-icon>
                执行前置节点
              </el-button>
              <el-button type="primary" size="small" @click="executeNode" :loading="getCurrentStatus() === 'running'"
                :disabled="!canExecuteNode" class="action-btn">
                <el-icon>
                  <VideoPlay />
                </el-icon>
                执行节点
              </el-button>
            </div>
            <div class="button-row">
              <el-button type="warning" size="small" @click="duplicateNode" class="action-btn">
                <el-icon>
                  <CopyDocument />
                </el-icon>
                复制节点
              </el-button>
              <el-button type="danger" size="small" @click="resetNode" :disabled="getCurrentStatus() === 'running'"
                class="action-btn">
                <el-icon>
                  <RefreshLeft />
                </el-icon>
                重置状态
              </el-button>
            </div>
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
import { Upload, Document, Delete, Refresh, VideoPlay, CaretRight, RefreshLeft, CopyDocument } from "@element-plus/icons-vue";
import { useFlowStore } from "@/stores/flowStore";
import { getNodeDefinition } from "@/utils/nodeTypes";
import { uploadFileToMinio, delFileFromMinio } from "@/api/uploadApi";
import { nodeUtilsApi } from "@/api/nodeUtilsApi";
import ExcelSelectColRow from "@/components/formItem/ExcelSelectColRow.vue";
import ObjectiveFunctionInput from "@/components/formItem/ObjectiveFunctionInput.vue";
import BoundsInput from "@/components/formItem/BoundsInput.vue";
import ConstraintsInput from "@/components/formItem/ConstraintsInput.vue";
import AddDeriveColumnsInput from "@/components/formItem/addDeriveColumnsInput.vue";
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

const getStatusText = (status) => {
  const statusMap = {
    pending: "待执行",
    running: "执行中",
    success: "成功",
    error: "失败",
  };
  return statusMap[status] || "未知";
};
// 获取当前状态
const getCurrentStatus = () => {
  return props?.selectedNode?.executionData?.status;
};
const emit = defineEmits([
  "update-node",
  "delete-node",
  "delete-edge",
  "execute-node",
  "execute-previous-nodes",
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

// 刷新按钮loading状态
const refreshLoading = ref({});

// 执行前置节点loading状态
const isExecutingPrevious = ref(false);

// 存储动态获取的参数选项
const parameterOptions = ref({});

// 计算属性
const nodeParameters = computed(() => {
  if (!props.selectedNode) return [];

  const nodeDefinition = getNodeDefinition(props.selectedNode.data.type);
  if (!nodeDefinition?.config) return [];

  // 将config对象转换为parameters数组格式
  return Object.entries(nodeDefinition.config).map(([name, config]) => ({
    name,
    ...config,
    // 如果有动态获取的选项，则使用动态选项
    options: parameterOptions.value[name] || config.options || []
  }));
});

const canExecuteNode = computed(() => {
  if (!props.selectedNode) return false;
  if (!flowStore.currentExecutionId) return false;

  // 检查必需参数是否已填写
  const requiredParams = nodeParameters.value.filter((p) => p.required);
  return requiredParams.every((param) => {
    const value = nodeConfig.value.config[param.name];
    return value !== undefined && value !== null && value !== "";
  });
});

const canExecutePreviousNodes = computed(() => {
  if (!props.selectedNode) return false;

  // 检查是否有前置节点
  const edges = flowStore.edges || [];
  const hasIncomingEdges = edges.some(edge => edge.to === props.selectedNode.id);

  return hasIncomingEdges && !isExecutingPrevious.value;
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
        config: newNode.data.config,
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
  { deep: true, immediate: true },
);

// 更新节点配置
const updateNodeConfig = () => {
  if (!props.selectedNode) return;
  console.log(props.selectedNode, 'props.selectedNode')
  console.log(nodeConfig.value, 'props.selectedNode')
  const updatedNode = {
    ...props.selectedNode,
    text: nodeConfig.value.name,
    data: {
      ...props.selectedNode.data,
      description: nodeConfig.value.description,
      config: { ...nodeConfig.value.config },
    },
  };
  console.log(updatedNode, 'updatedNode')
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

// 执行前置节点
const executePreviousNodes = async () => {
  if (!props.selectedNode) return;

  try {
    isExecutingPrevious.value = true;
    await flowStore.executePreviousNodes(props.selectedNode.id);
    ElMessage.success('前置节点执行完成');
  } catch (error) {
    console.error('执行前置节点失败:', error);
    ElMessage.error('执行前置节点失败: ' + (error.message || '未知错误'));
  } finally {
    isExecutingPrevious.value = false;
  }
};

// 重置节点状态
const resetNode = () => {
  if (!props.selectedNode) return;
  flowStore.resetNodeConfig(props.selectedNode.id);
  ElMessage.success("节点状态已重置");
};





// 复制节点
const duplicateNode = () => {
  if (!props.selectedNode) return;

  const newNode = {
    ...props.selectedNode,
    id: undefined, // 让系统生成新ID
    x: props.selectedNode.x + 20,
    y: props.selectedNode.y + 20,
    data: {
      ...props.selectedNode.data,
    },
  };

  flowStore.addNode(newNode.data, { x: newNode.x, y: newNode.y }, 'copy');
  ElMessage.success("节点已复制");
};

// 选择文件
const selectFile = (param) => {
  const input = document.createElement("input");
  input.type = "file";
  input.accept = param.accept || "*";
  input.multiple = false; // 强制单文件上传
  input.onchange = async (event) => {
    const files = event.target.files;
    if (files && files.length === 1) {
      const file = files[0];
      await uploadSingleFile(file, param)
    } else {
      ElMessage.error("请选择一个文件");
    }
  };

  input.click();
};

// 单文件上传处理
const uploadSingleFile = async (file, param) => {
  // 显示上传中消息
  ElMessage.info("正在上传文件...");

  // 使用uploadFileToMinio上传文件
  const bucket = "ai-instance-files";
  if (!flowStore.currentInstanceId) {
    ElMessage.error("请先保存流程实例");
    return;
  }
  const path = `${flowStore.currentInstanceId}/${props.selectedNode.id}`;

  uploadFileToMinio(file, bucket, path).then((res) => {
    nodeConfig.value.config.object_name = res.data.objectName
    nodeConfig.value.config.bucket = res.data.bucket
    nodeConfig.value.config[param.name] = res.data.originalName
    updateNodeConfig();
    ElMessage.success("文件上传成功");
  }).catch((error) => {
    console.error("文件上传失败:", error);
    ElMessage.error(error);
  })
};

// 刷新选项方法
const refreshOptions = async (param) => {
  console.log(param, 'refreshOptions called')
  if (!props.selectedNode || !param.input_param_name) {
    ElMessage.warning("缺少必要参数");
    return;
  }

  try {
    // 设置loading状态
    refreshLoading.value[param.name] = true;
    console.log(props.selectedNode, 'props.selectedNode')
    // 调用API获取选项
    const response = await nodeUtilsApi.get_temp_input_options({
      flow_instance_id: flowStore.currentInstanceId,
      node_id: props.selectedNode.id,
      input_param_name: param.input_param_name,
      flow_execution_id: flowStore.currentExecutionId
    });

    if (response.data && response.data.options) {
      // 将获取的选项存储到parameterOptions中
      parameterOptions.value[param.name] = response.data.options;
      ElMessage.success(response.message);
    } else {
      ElMessage.warning("未获取到选项数据");
    }
  } catch (error) {
    console.error("刷新选项失败:", error);
  } finally {
    // 清除loading状态
    refreshLoading.value[param.name] = false;
  }
};

// 多选器全选相关方法
const handleMultiselectChange = (param) => {
  updateNodeConfig();
};

const getCheckAllState = (param) => {
  const selectedValues = nodeConfig.value.config[param.name] || [];
  const allOptions = param.options || [];

  if (selectedValues.length === 0) {
    return { checkAll: false, indeterminate: false };
  } else if (selectedValues.length === allOptions.length) {
    return { checkAll: true, indeterminate: false };
  } else {
    return { checkAll: false, indeterminate: true };
  }
};

const handleCheckAll = (param, checked) => {
  if (checked) {
    // 全选：选择所有选项
    nodeConfig.value.config[param.name] = param.options.map(option => option.value);
  } else {
    // 取消全选：清空选择
    nodeConfig.value.config[param.name] = [];
  }
  updateNodeConfig();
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

const handleDrop = async (event, param) => {
  event.preventDefault();
  dragOver.value = false;

  const files = event.dataTransfer.files;
  if (files && files.length > 0) {
    // 只处理第一个文件（单文件上传）
    const file = files[0];

    // 如果拖拽了多个文件，给出提示
    if (files.length > 1) {
      ElMessage.warning("只能上传一个文件，将处理第一个文件");
    }

    // 验证文件格式
    if (param.accept && param.accept !== "*") {
      const fileName = file.name;
      const fileExtension = "." + fileName.split(".").pop().toLowerCase();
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

    // 使用统一的上传方法
    await uploadSingleFile(file, param);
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


// 删除文件
const removeFile = (param) => {
  ElMessageBox.confirm(
    "确定要删除这个文件吗？",
    "删除确认",
    {
      confirmButtonText: "确定",
      cancelButtonText: "取消",
      type: "warning",
    }
  ).then(() => {
    delFileFromMinio(nodeConfig.value.config.bucket, nodeConfig.value.config.object_name).then(res => {
      console.log(res, '删除成功')
      if (res.success) {
        delete nodeConfig.value.config[param.name]
        delete nodeConfig.value.config.object_name
        delete nodeConfig.value.config.bucket
        updateNodeConfig();
        console.log(nodeConfig.value, 'nodeConfig.value')
      }
    })
    ElMessage.success("文件已删除");
  }).catch(() => {
    // 用户取消删除
  });
};

// 获取Excel配置对象
const getExcelConfig = () => {
  return {
    bucket: nodeConfig.value.config.bucket || "ai-instance-files",
    column_name_row: nodeConfig.value.config.column_name_row || 2,
    column_row: nodeConfig.value.config.column_row || 1,
    data_start_col: nodeConfig.value.config.data_start_col || 2,
    data_start_row: nodeConfig.value.config.data_start_row || 3,
    file_name: nodeConfig.value.config.file_name || "训练数据.xlsx",
    object_name: nodeConfig.value.config.object_name || "",
    sheet_name: nodeConfig.value.config.sheet_name || "Sheet1"
  };
};

// 更新Excel选择的值
const updateExcelSelection = (paramName, value) => {
  nodeConfig.value.config[paramName] = value;
  updateNodeConfig();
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
  flex-direction: column;
  gap: 12px;
}

.button-row {
  display: flex;
  gap: 8px;
  width: 100%;
}

.action-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-height: 32px;
  font-size: 12px;
  font-weight: 500;
  border-radius: 6px;
  transition: all 0.3s ease;
  border: 1px solid transparent;
}

.action-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.action-btn .el-icon {
  font-size: 14px;
}

/* 按钮类型特定样式 */
.action-btn.el-button--primary {
  background: linear-gradient(135deg, #409eff 0%, #337ecc 100%);
  border-color: #409eff;
}

.action-btn.el-button--primary:hover {
  background: linear-gradient(135deg, #66b1ff 0%, #409eff 100%);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
}

.action-btn.el-button--success {
  background: linear-gradient(135deg, #67c23a 0%, #5daf34 100%);
  border-color: #67c23a;
}

.action-btn.el-button--success:hover {
  background: linear-gradient(135deg, #85ce61 0%, #67c23a 100%);
  box-shadow: 0 4px 12px rgba(103, 194, 58, 0.3);
}

.action-btn.el-button--danger {
  background: linear-gradient(135deg, #f56c6c 0%, #f04747 100%);
  border-color: #f56c6c;
}

.action-btn.el-button--danger:hover {
  background: linear-gradient(135deg, #f78989 0%, #f56c6c 100%);
  box-shadow: 0 4px 12px rgba(245, 108, 108, 0.3);
}

.action-btn.el-button--warning {
  background: linear-gradient(135deg, #e6a23c 0%, #d4922a 100%);
  border-color: #e6a23c;
}

.action-btn.el-button--warning:hover {
  background: linear-gradient(135deg, #ebb563 0%, #e6a23c 100%);
  box-shadow: 0 4px 12px rgba(230, 162, 60, 0.3);
}

/* 禁用状态 */
.action-btn.is-disabled {
  opacity: 0.5;
  transform: none !important;
  box-shadow: none !important;
  cursor: not-allowed;
}

/* 加载状态 */
.action-btn.is-loading {
  pointer-events: none;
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

/* 文件上传组件样式 */
.file-upload-container {
  width: 100%;
}

/* 拖拽区域样式 */
.file-drop-zone {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  border: 2px dashed #505050;
  border-radius: 8px;
  background: #3a3a3a;
  transition: all 0.3s ease;
  cursor: pointer;
  min-height: 120px;
}

.file-drop-zone:hover {
  border-color: #00d4ff;
  background: #404040;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 212, 255, 0.15);
}

.file-drop-zone.drag-over {
  border-color: #00d4ff;
  background: #404040;
  box-shadow: 0 0 0 3px rgba(0, 212, 255, 0.2);
  transform: scale(1.02);
}

.drop-zone-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  text-align: center;
}

.upload-icon {
  color: #00d4ff;
  opacity: 0.8;
}

.upload-text {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.primary-text {
  font-size: 14px;
  color: #ffffff;
  font-weight: 500;
}

.secondary-text {
  font-size: 12px;
  color: #aaaaaa;
}

/* 已上传文件样式 */
.file-uploaded {
  border: 1px solid #4caf50;
  border-radius: 8px;
  background: #2d4a2d;
  padding: 12px;
}

.file-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.file-icon {
  color: #4caf50;
  flex-shrink: 0;
}

.file-details {
  flex: 1;
  min-width: 0;
}

/* 多选器全选样式 */
.custom-multiselect-header .el-checkbox {
  display: flex;
  height: unset;
  padding: 8px 12px;
  margin: 0;
  border-bottom: 1px solid #333;
  background: #2a2a2a;
}

.custom-multiselect-header .el-checkbox__label {
  color: #ffffff;
  font-weight: 500;
}

.file-name {
  font-size: 14px;
  color: #ffffff;
  font-weight: 500;
  margin-bottom: 4px;
  word-break: break-all;
}

.file-path {
  font-size: 11px;
  color: #a5d6a7;
  opacity: 0.8;
  word-break: break-all;
}

.delete-btn {
  flex-shrink: 0;
  width: 28px !important;
  height: 28px !important;
  padding: 0 !important;
}

.delete-btn:hover {
  background-color: #ff4757 !important;
  border-color: #ff4757 !important;
  transform: scale(1.1);
}
</style>
