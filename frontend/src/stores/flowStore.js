import { defineStore } from "pinia";
import { ref, reactive, computed } from "vue";
import { flowAPI } from "@/utils/api";
import { getNodeDefinition, generateNodeId } from "@/utils/nodeTypes";
import { ElMessage } from "element-plus";

export const useFlowStore = defineStore("flow", () => {
  // 状态定义
  const nodes = ref([]);
  const edges = ref([]);
  const selectedNode = ref(null);
  const selectedEdge = ref(null);
  const flowData = reactive({});
  const isExecuting = ref(false);
  const executionResults = reactive({});

  // 计算属性
  const nodeCount = computed(() => nodes.value.length);
  const edgeCount = computed(() => edges.value.length);

  // 添加节点
  const addNode = (nodeData, position = { x: 100, y: 100 }) => {
    const nodeDefinition = getNodeDefinition(nodeData.type);
    if (!nodeDefinition) {
      ElMessage.error("未知的节点类型");
      return null;
    }

    const newNode = {
      id: generateNodeId(),
      text: nodeDefinition.label,
      x: position.x,
      y: position.y,
      data: {
        type: nodeData.type,
        category: nodeDefinition.category,
        config: getDefaultConfig(nodeDefinition),
        inputs: [...nodeDefinition.inputs],
        outputs: [...nodeDefinition.outputs],
        status: "pending", // pending, running, success, error
        result: null,
        error: null,
      },
      styleClass: `node-${nodeDefinition.category}`,
      color: nodeDefinition.color,
    };

    nodes.value.push(newNode);
    return newNode;
  };

  // 删除节点
  const removeNode = (nodeId) => {
    const nodeIndex = nodes.value.findIndex((n) => n.id === nodeId);
    if (nodeIndex > -1) {
      nodes.value.splice(nodeIndex, 1);
      // 删除相关连线
      edges.value = edges.value.filter(
        (e) => e.from !== nodeId && e.to !== nodeId,
      );
      // 清除选中状态
      if (selectedNode.value?.id === nodeId) {
        selectedNode.value = null;
      }
    }
  };

  // 添加连线
  const addEdge = (edgeData) => {
    const fromNode = nodes.value.find((n) => n.id === edgeData.from);
    const toNode = nodes.value.find((n) => n.id === edgeData.to);

    if (!fromNode || !toNode) {
      ElMessage.error("无效的连接节点");
      return null;
    }

    // 检查是否已存在相同连接
    const existingEdge = edges.value.find(
      (e) =>
        e.from === edgeData.from &&
        e.to === edgeData.to &&
        e.fromPort === edgeData.fromPort &&
        e.toPort === edgeData.toPort &&
        e.connectionType === edgeData.connectionType,
    );

    if (existingEdge) {
      ElMessage.warning("连接已存在");
      return null;
    }

    // 验证参数连接的类型兼容性
    if (edgeData.connectionType === "parameter") {
      const isValid = validateParameterConnection(fromNode, toNode, edgeData);
      if (!isValid) {
        return null;
      }
    }

    const newEdge = {
      id: `edge_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      from: edgeData.from,
      to: edgeData.to,
      fromPort: edgeData.fromPort || "output",
      toPort: edgeData.toPort || "input",
      connectionType: edgeData.connectionType || "data", // 'data' or 'parameter'
      parameterName: edgeData.parameterName, // 参数连接时的参数名
      text: "",
    };

    edges.value.push(newEdge);
    return newEdge;
  };

  // 验证参数连接的类型兼容性
  const validateParameterConnection = (fromNode, toNode, edgeData) => {
    const nodeDefinition = getNodeDefinition(toNode.data.type);
    if (!nodeDefinition) {
      ElMessage.error("目标节点类型未定义");
      return false;
    }

    const paramConfig = nodeDefinition.config[edgeData.parameterName];
    if (!paramConfig) {
      ElMessage.error("目标参数不存在");
      return false;
    }

    if (!paramConfig.connectable) {
      ElMessage.error("目标参数不支持连接");
      return false;
    }

    // 检查输出端口类型是否被接受
    const fromOutput = fromNode.data.outputs.find(
      (o) => o.name === edgeData.fromPort,
    );
    if (!fromOutput) {
      ElMessage.error("源节点输出端口不存在");
      return false;
    }

    if (
      paramConfig.acceptedTypes &&
      !paramConfig.acceptedTypes.includes(fromOutput.type)
    ) {
      ElMessage.error(
        `参数类型不匹配：需要 ${paramConfig.acceptedTypes.join("或")}，但得到 ${fromOutput.type}`,
      );
      return false;
    }

    return true;
  };

  // 删除连线
  const removeEdge = (edgeId) => {
    const edgeIndex = edges.value.findIndex((e) => e.id === edgeId);
    if (edgeIndex > -1) {
      edges.value.splice(edgeIndex, 1);
      if (selectedEdge.value?.id === edgeId) {
        selectedEdge.value = null;
      }
    }
  };

  // 更新连线
  const updateEdge = (edgeId, updatedEdgeData) => {
    const edgeIndex = edges.value.findIndex((e) => e.id === edgeId);
    if (edgeIndex > -1) {
      edges.value[edgeIndex] = {
        ...edges.value[edgeIndex],
        ...updatedEdgeData,
      };
      // 如果当前选中的是这条边，也要更新选中状态
      if (selectedEdge.value?.id === edgeId) {
        selectedEdge.value = edges.value[edgeIndex];
      }
      return edges.value[edgeIndex];
    }
    return null;
  };

  // 添加参数连接
  const addParameterConnection = (connectionData) => {
    const fromNode = nodes.value.find((n) => n.id === connectionData.from);
    const toNode = nodes.value.find((n) => n.id === connectionData.to);

    if (!fromNode || !toNode) {
      ElMessage.error("无效的连接节点");
      return null;
    }

    // 检查是否已存在相同的参数连接
    const existingConnection = edges.value.find(
      (e) =>
        e.to === connectionData.to &&
        e.connectionType === "parameter" &&
        e.parameterName === connectionData.toPort,
    );

    if (existingConnection) {
      ElMessage.warning("该参数已有连接，将替换现有连接");
      removeEdge(existingConnection.id);
    }

    // 验证参数连接
    const edgeData = {
      ...connectionData,
      connectionType: "parameter",
      parameterName: connectionData.toPort,
    };

    const isValid = validateParameterConnection(fromNode, toNode, edgeData);
    if (!isValid) {
      return null;
    }

    const newEdge = {
      id: `param_edge_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      from: connectionData.from,
      to: connectionData.to,
      fromPort: connectionData.fromPort,
      toPort: connectionData.toPort,
      connectionType: "parameter",
      parameterName: connectionData.toPort,
      text: "",
    };

    edges.value.push(newEdge);
    ElMessage.success("参数连接创建成功");
    return newEdge;
  };

  // 获取节点的参数连接
  const getParameterConnections = (nodeId) => {
    return edges.value.filter(
      (e) => e.to === nodeId && e.connectionType === "parameter",
    );
  };

  // 获取参数的连接值
  const getParameterValue = (nodeId, parameterName) => {
    const paramConnection = edges.value.find(
      (e) =>
        e.to === nodeId &&
        e.connectionType === "parameter" &&
        e.parameterName === parameterName,
    );

    if (paramConnection) {
      const sourceNode = nodes.value.find((n) => n.id === paramConnection.from);
      if (sourceNode && sourceNode.data.result) {
        // 从源节点的执行结果中获取值
        const outputData = sourceNode.data.result[paramConnection.fromPort];
        return outputData;
      }
    }

    return null;
  };

  // 检查参数是否已连接
  const isParameterConnected = (nodeId, parameterName) => {
    return edges.value.some(
      (e) =>
        e.to === nodeId &&
        e.connectionType === "parameter" &&
        e.parameterName === parameterName,
    );
  };

  // 更新节点配置
  const updateNodeConfig = (nodeId, config) => {
    const node = nodes.value.find((n) => n.id === nodeId);
    if (node) {
      node.data.config = { ...node.data.config, ...config };
    }
  };

  // 更新节点
  const updateNode = (updatedNode) => {
    const nodeIndex = nodes.value.findIndex((n) => n.id === updatedNode.id);
    if (nodeIndex > -1) {
      nodes.value[nodeIndex] = { ...nodes.value[nodeIndex], ...updatedNode };
    }
  };

  // 更新节点状态
  const updateNodeStatus = (nodeId, status, result = null, error = null) => {
    const node = nodes.value.find((n) => n.id === nodeId);
    if (node) {
      node.data.status = status;
      node.data.result = result;
      node.data.error = error;
    }
  };

  // 选择节点
  const selectNode = (node) => {
    selectedNode.value = node;
    selectedEdge.value = null;
  };

  // 选择连线
  const selectEdge = (edge) => {
    selectedEdge.value = edge;
    selectedNode.value = null;
  };

  // 清除选择
  const clearSelection = () => {
    selectedNode.value = null;
    selectedEdge.value = null;
  };

  // 验证流程
  const validateFlow = () => {
    const errors = [];

    // 检查是否有节点
    if (nodes.value.length === 0) {
      errors.push("流程中没有节点");
      return errors;
    }

    // 检查节点配置
    nodes.value.forEach((node) => {
      const nodeDefinition = getNodeDefinition(node.data.type);
      if (nodeDefinition) {
        Object.entries(nodeDefinition.config).forEach(([key, configDef]) => {
          if (configDef.required && !node.data.config[key]) {
            errors.push(`节点 "${node.text}" 缺少必需配置: ${configDef.label}`);
          }
        });
      }
    });

    // 检查连接
    nodes.value.forEach((node) => {
      if (node.data.inputs.length > 0) {
        const hasInput = edges.value.some((edge) => edge.to === node.id);
        if (!hasInput) {
          errors.push(`节点 "${node.text}" 缺少输入连接`);
        }
      }
    });

    return errors;
  };

  // 执行流程
  const executeFlow = async () => {
    const errors = validateFlow();
    if (errors.length > 0) {
      ElMessage.error(`流程验证失败: ${errors.join(", ")}`);
      return false;
    }

    isExecuting.value = true;

    try {
      // 重置所有节点状态
      nodes.value.forEach((node) => {
        updateNodeStatus(node.id, "pending");
      });

      const flowConfig = {
        nodes: nodes.value.map((node) => ({
          id: node.id,
          type: node.data.type,
          config: node.data.config,
        })),
        edges: edges.value.map((edge) => ({
          from: edge.from,
          to: edge.to,
          fromPort: edge.fromPort,
          toPort: edge.toPort,
        })),
      };

      const result = await flowAPI.executeFlow(flowConfig);

      // 更新执行结果
      if (result.success) {
        Object.entries(result.node_results || {}).forEach(
          ([nodeId, nodeResult]) => {
            updateNodeStatus(
              nodeId,
              nodeResult.success ? "success" : "error",
              nodeResult.result,
              nodeResult.error,
            );
          },
        );

        executionResults.value = result;
        ElMessage.success("流程执行成功");
        return true;
      } else {
        ElMessage.error(`流程执行失败: ${result.error}`);
        return false;
      }
    } catch (error) {
      console.error("Flow execution error:", error);
      ElMessage.error("流程执行出错");
      return false;
    } finally {
      isExecuting.value = false;
    }
  };

  // 保存流程
  const saveFlow = async (flowName, description = "") => {
    try {
      const flowData = {
        name: flowName,
        description,
        nodes: nodes.value,
        edges: edges.value,
        created_at: new Date().toISOString(),
      };

      const result = await flowAPI.saveFlow(flowData);
      if (result.success) {
        ElMessage.success("流程保存成功");
        return result.flow_id;
      } else {
        ElMessage.error(`流程保存失败: ${result.error}`);
        return null;
      }
    } catch (error) {
      console.error("Save flow error:", error);
      ElMessage.error("流程保存出错");
      return null;
    }
  };

  // 加载流程
  const loadFlow = async (flowId) => {
    try {
      const result = await flowAPI.loadFlow(flowId);
      if (result.success) {
        nodes.value = result.flow.nodes || [];
        edges.value = result.flow.edges || [];
        clearSelection();
        ElMessage.success("流程加载成功");
        return true;
      } else {
        ElMessage.error(`流程加载失败: ${result.error}`);
        return false;
      }
    } catch (error) {
      console.error("Load flow error:", error);
      ElMessage.error("流程加载出错");
      return false;
    }
  };

  // 清空流程
  const clearFlow = () => {
    nodes.value = [];
    edges.value = [];
    clearSelection();
    Object.keys(executionResults).forEach((key) => {
      delete executionResults[key];
    });
  };

  // 获取节点默认配置
  const getDefaultConfig = (nodeDefinition) => {
    const config = {};
    Object.entries(nodeDefinition.config).forEach(([key, configDef]) => {
      if (configDef.default !== undefined) {
        config[key] = configDef.default;
      }
    });
    return config;
  };

  // 获取节点的输入数据
  const getNodeInputData = (nodeId) => {
    const inputEdges = edges.value.filter((edge) => edge.to === nodeId);
    const inputData = {};

    inputEdges.forEach((edge) => {
      const fromNode = nodes.value.find((n) => n.id === edge.from);
      if (fromNode && fromNode.data.result) {
        inputData[edge.toPort] = fromNode.data.result;
      }
    });

    return inputData;
  };

  return {
    // 状态
    nodes,
    edges,
    selectedNode,
    selectedEdge,
    flowData,
    isExecuting,
    executionResults,

    // 计算属性
    nodeCount,
    edgeCount,

    // 方法
    addNode,
    removeNode,
    addEdge,
    removeEdge,
    updateEdge,
    updateNode,
    updateNodeConfig,
    updateNodeStatus,
    selectNode,
    selectEdge,
    clearSelection,
    validateFlow,
    executeFlow,
    saveFlow,
    loadFlow,
    clearFlow,
    getNodeInputData,

    // 参数连接相关方法
    addParameterConnection,
    validateParameterConnection,
    getParameterConnections,
    getParameterValue,
    isParameterConnected,
  };
});
