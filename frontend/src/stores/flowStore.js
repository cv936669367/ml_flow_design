import { defineStore } from "pinia";
import { ref, reactive, computed, onUnmounted } from "vue";
import { flowApi } from "@/api";
import { getNodeDefinition, generateNodeId } from "@/utils/nodeTypes";
import { ElMessage } from "element-plus";
import wsClient from "@/utils/websocket";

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
      nodes.value[nodeIndex] = updatedNode
    }
  };

  // 更新节点状态
  const updateNodeStatus = (nodeId, status, additionalData = {}) => {
    const node = nodes.value.find((n) => n.id === nodeId);
    if (node) {
      node.data.status = status;

      // 处理额外数据
      if (additionalData.output_data) {
        node.data.output_data = additionalData.output_data;
        node.data.result = additionalData.output_data; // 保持向后兼容
      }

      if (additionalData.execution_time) {
        node.data.execution_time = additionalData.execution_time;
        node.data.duration = additionalData.execution_time;
      }

      if (additionalData.logs) {
        node.data.logs = additionalData.logs;
      }

      if (additionalData.error) {
        node.data.error = additionalData.error;
      }

      // 更新时间戳
      if (status === 'running') {
        node.data.startTime = new Date().toISOString();
      } else if (status === 'success' || status === 'error') {
        node.data.endTime = new Date().toISOString();
        node.data.last_executed = new Date().toISOString();
      }

      console.log(`节点 ${nodeId} 状态更新为 ${status}:`, node.data);
    }
  };

  // 获取节点状态
  const getNodeStatus = (nodeId) => {
    const node = nodes.value.find((n) => n.id === nodeId);
    if (!node) {
      return null;
    }

    return {
      status: node.data.status || "idle",
      result: node.data.result,
      error: node.data.error,
      inputs: node.data.inputs,
      outputs: node.data.outputs,
      logs: node.data.logs || [],
      startTime: node.data.startTime,
      endTime: node.data.endTime,
      duration: node.data.duration,
    };
  };

  // 选择节点
  const selectNode = (node) => {
    console.log(node, 'node')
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
          if (configDef.required && (node.data.config[key] === undefined || node.data.config[key] === null || node.data.config[key] === '')) {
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

  // 执行流程实例
  const executeFlowInstance = async () => {
    if (!currentInstanceId.value) {
      ElMessage.error("没有当前流程实例");
      return false;
    }

    const errors = validateFlow();
    if (errors.length > 0) {
      ElMessage.error(`流程验证失败: ${errors.join(", ")}`);
      return false;
    }

    isExecuting.value = true;

    try {
      // 只在开始新执行时重置节点状态，保留之前的执行结果
      nodes.value.forEach((node) => {
        // 只重置正在运行的节点，保留已完成节点的结果
        if (node.data.status === 'running') {
          updateNodeStatus(node.id, "pending");
        } else if (!node.data.status || node.data.status === 'idle') {
          updateNodeStatus(node.id, "pending");
        }
        // 保留success、error状态的节点，让用户能看到之前的执行结果
      });

      // 使用流程实例执行
      const result = await flowApi.executeFlowInstance(currentInstanceId.value);
      console.log(result, 'result')
      // 更新执行结果
      if (result.success) {
        // 处理执行结果
        if (result.data?.execution_id) {
          executionResults.value = result.data;
          currentExecutionId.value = result.data.execution_id;

          // 订阅WebSocket执行状态更新
          if (wsConnected.value) {
            // 使用execution_id订阅流程执行状态
            console.log('订阅WebSocket执行状态:', result.data.execution_id);
            wsClient.send({
              type: 'subscribe_flow',
              payload: {
                instance_id: currentInstanceId.value,
                execution_id: result.data.execution_id
              }
            });
          }
        }

        // 更新节点状态（如果有节点结果）
        if (result.data?.node_results) {
          Object.entries(result.data.node_results).forEach(
            ([nodeId, nodeResult]) => {
              updateNodeStatus(
                nodeId,
                nodeResult.success ? "success" : "error",
                {
                  output_data: nodeResult.result,
                  error: nodeResult.error
                }
              );
            },
          );
        }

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

  // 执行流程（兼容旧API）
  const executeFlow = async () => {
    console.warn("executeFlow is deprecated, use executeFlowInstance instead");
    if (currentInstanceId.value) {
      return executeFlowInstance();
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

      const result = await flowApi.executeFlow(flowConfig);

      // 更新执行结果
      if (result.success) {
        Object.entries(result.node_results || {}).forEach(
          ([nodeId, nodeResult]) => {
            updateNodeStatus(
              nodeId,
              nodeResult.success ? "success" : "error",
              {
                output_data: nodeResult.result,
                error: nodeResult.error
              }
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

  // ========== 流程实例管理 ==========
  // 当前流程实例ID
  const currentInstanceId = ref(null);

  // WebSocket连接状态
  const wsConnected = ref(false);
  const currentExecutionId = ref(null);

  // 系统状态
  const systemStatus = ref({
    threadUsage: 0,
    currentThreads: 0,
    maxWorkers: 5,
    queueSize: 0,
    totalExecutions: 0,
    runningExecutions: [],
    timestamp: null
  });

  // 保存流程实例
  const saveFlowInstance = async (name, description = "") => {
    try {
      const flowData = {
        nodes: nodes.value,
        edges: edges.value,
      };

      let result;
      if (currentInstanceId.value) {
        // 更新现有实例
        result = await flowApi.updateFlowInstance(currentInstanceId.value, {
          name,
          description,
          flow_data: flowData,
        });
      } else {
        // 创建新实例
        result = await flowApi.createFlowInstance(name, description, flowData);
      }

      if (result.success) {
        currentInstanceId.value = result.data?.id || result.id;
        ElMessage.success("流程实例保存成功");
        return currentInstanceId.value;
      } else {
        ElMessage.error(`流程实例保存失败: ${result.error}`);
        return null;
      }
    } catch (error) {
      console.error("Save flow instance error:", error);
      return null;
    }
  };

  // 加载流程实例
  const loadFlowInstance = async (instanceId) => {
    try {
      console.log("Loading flow instance:", instanceId);
      const result = await flowApi.getFlowInstance(instanceId);
      console.log("API response:", result);

      if (result.success) {
        const instanceData = result.data;
        currentInstanceId.value = instanceData.id;
        console.log("Instance data:", instanceData);

        // 增强数据结构兼容性 - 支持多种可能的数据格式
        let flowData = null;

        // 尝试不同的数据结构路径
        if (instanceData.flow_data) {
          flowData = instanceData.flow_data;
        } else if (instanceData.data) {
          flowData = instanceData.data;
        } else {
          // 如果没有嵌套结构，直接使用instanceData
          flowData = instanceData;
        }

        console.log("Extracted flow data:", flowData);

        // 提取节点和边数据
        let nodesData = [];
        let edgesData = [];

        if (flowData) {
          nodesData = flowData.nodes || [];
          edgesData = flowData.edges || [];
        }

        console.log("Nodes data:", nodesData);
        console.log("Edges data:", edgesData);

        // 数据格式验证和转换
        if (Array.isArray(nodesData)) {
          // 确保节点数据格式正确
          nodes.value = nodesData.map((node) => {
            // 如果节点缺少必要的data字段，创建默认结构
            if (!node.data) {
              node.data = {
                type: node.type || "default",
                category: node.category || "default",
                config: node.config || {},
                inputs: node.inputs || [],
                outputs: node.outputs || [],
                status: "pending",
                result: null,
                error: null,
              };
            }
            return node;
          });
        } else {
          console.warn("Nodes data is not an array:", nodesData);
          nodes.value = [];
        }

        if (Array.isArray(edgesData)) {
          edges.value = edgesData;
        } else {
          console.warn("Edges data is not an array:", edgesData);
          edges.value = [];
        }

        currentInstanceId.value = instanceId;
        clearSelection();

        console.log("Flow instance loaded successfully");
        console.log("Final nodes:", nodes.value);
        console.log("Final edges:", edges.value);

        return true;
      } else {
        console.error("API returned error:", result.error);
        ElMessage.error(`流程实例加载失败: ${result.error}`);
        return false;
      }
    } catch (error) {
      console.error("Load flow instance error:", error);
      ElMessage.error(`流程实例加载出错: ${error.message || "未知错误"}`);
      return false;
    }
  };


  // 清空流程
  const clearFlow = () => {
    // 断开WebSocket订阅
    if (currentExecutionId.value) {
      wsClient.send({
        type: "unsubscribe_flow",
        payload: {
          instance_id: currentInstanceId.value,
          execution_id: currentExecutionId.value
        }
      });
      currentExecutionId.value = null;
    }

    nodes.value = [];
    edges.value = [];
    currentInstanceId.value = null;
    clearSelection();
    executionResults.value = null;
  };

  // 清空执行结果
  const clearExecutionResults = () => {
    nodes.value.forEach((node) => {
      if (node.data) {
        node.data.status = 'idle';
        node.data.output_data = null;
        node.data.logs = [];
        node.data.error = null;
        node.data.execution_time = null;
        node.data.last_executed = null;
      }
    });
    Object.keys(executionResults).forEach((key) => {
      delete executionResults[key];
    });
    currentExecutionId.value = null;
    ElMessage.success('执行结果已清空');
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

  // ========== WebSocket集成 ==========
  // 初始化WebSocket连接
  const initWebSocket = () => {
    // 使用环境变量VITE_API_BASE_URL构建Socket.IO URL
    const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5001';
    const wsUrl = apiBaseUrl; // Socket.IO客户端会自动处理协议和路径
    console.log(wsUrl, 'Socket.IO URL')
    wsClient.connect(wsUrl);

    // 监听连接状态
    wsClient.on("connect", () => {
      wsConnected.value = true;
      console.log("Socket.IO连接成功");

      // 订阅系统状态
      if (wsClient.socket) {
        wsClient.socket.emit('subscribe_system_status');
      }
    });

    wsClient.on("disconnect", () => {
      wsConnected.value = false;
      console.log("Socket.IO连接断开");
    });

    // 监听节点状态更新
    wsClient.on("node_status_update", (data) => {
      console.log("收到节点状态更新:", data);
      if (data.node_id && data.status) {
        updateNodeStatus(data.node_id, data.status, {
          output_data: data.output_data,
          execution_time: data.execution_time,
          logs: data.logs,
          error: data.error,
        });
      }
    });

    // 监听流程执行状态更新
    wsClient.on("flow_status_update", (data) => {
      console.log("收到流程执行状态更新:", data);

      // 更新执行状态
      if (data.status === "running") {
        isExecuting.value = true;
        if (data.progress !== undefined) {
          // 可以在这里更新进度条
          console.log(`流程执行进度: ${data.progress}%`);
        }
        if (data.current_node) {
          console.log(`当前执行节点: ${data.current_node}`);
          // 更新当前执行节点的状态为运行中
          updateNodeStatus(data.current_node, "running");
        }
      } else if (data.status === "completed") {
        isExecuting.value = false;
        ElMessage.success("流程执行完成");
        // 取消订阅但保留execution_id，让用户能继续查看结果
        if (currentExecutionId.value) {
          wsClient.send({
            type: 'unsubscribe_flow',
            payload: {
              instance_id: currentInstanceId.value,
              execution_id: currentExecutionId.value
            }
          });
          // 延迟清空execution_id，给用户时间查看结果
          setTimeout(() => {
            // 只有在没有新的执行时才清空
            if (!isExecuting.value) {
              currentExecutionId.value = null;
            }
          }, 30000); // 30秒后清空
        }
      } else if (data.status === "error") {
        isExecuting.value = false;
        ElMessage.error(`流程执行失败: ${data.error || "未知错误"}`);
        // 取消订阅但保留execution_id，让用户能查看错误信息
        if (currentExecutionId.value) {
          wsClient.send({
            type: 'unsubscribe_flow',
            payload: {
              instance_id: currentInstanceId.value,
              execution_id: currentExecutionId.value
            }
          });
          // 延迟清空execution_id，给用户时间查看错误信息
          setTimeout(() => {
            if (!isExecuting.value) {
              currentExecutionId.value = null;
            }
          }, 30000); // 30秒后清空
        }
      } else if (data.status === "unlocked") {
        console.log("流程实例已解锁");
        // 取消订阅
        if (currentExecutionId.value) {
          wsClient.send({
            type: 'unsubscribe_flow',
            payload: {
              instance_id: currentInstanceId.value,
              execution_id: currentExecutionId.value
            }
          });
          currentExecutionId.value = null;
        }
      }
    });

    // 监听节点执行日志
    wsClient.on("node_execution_log", (data) => {
      console.log("收到节点执行日志:", data);
      if (data.node_id) {
        const node = nodes.value.find((n) => n.id === data.node_id);
        if (node) {
          if (!node.data.logs) {
            node.data.logs = [];
          }
          node.data.logs.push({
            timestamp: data.timestamp,
            level: data.level,
            message: data.message,
          });
        }
      }
    });

    // 监听系统状态更新
    wsClient.on("system_status_update", (data) => {
      console.log("收到系统状态更新:", data);
      if (data.thread_pool) {
        systemStatus.value = {
          threadUsage: data.thread_pool.usage_rate || 0,
          currentThreads: data.thread_pool.current_threads || 0,
          maxWorkers: data.thread_pool.max_workers || 5,
          queueSize: data.thread_pool.queue_size || 0,
          totalExecutions: data.thread_pool.total_executions || 0,
          runningExecutions: data.thread_pool.running_executions || [],
          timestamp: data.timestamp
        };
      }
    });
  };

  // 断开WebSocket连接
  const disconnectWebSocket = () => {
    if (currentExecutionId.value) {
      wsClient.send({
        type: 'unsubscribe_flow',
        payload: {
          instance_id: currentInstanceId.value,
          execution_id: currentExecutionId.value
        }
      });
    }

    // 取消系统状态订阅
    if (wsClient.socket) {
      wsClient.socket.emit('unsubscribe_system_status');
    }

    wsClient.close();
    wsConnected.value = false;
  };

  // 组件卸载时清理
  onUnmounted(() => {
    disconnectWebSocket();
  });

  return {
    // 状态
    nodes,
    edges,
    selectedNode,
    selectedEdge,
    flowData,
    isExecuting,
    executionResults,
    currentInstanceId,
    wsConnected,
    currentExecutionId,
    systemStatus,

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
    getNodeStatus,
    selectNode,
    selectEdge,
    clearSelection,
    validateFlow,
    executeFlow,
    clearFlow,
    clearExecutionResults,
    getNodeInputData,

    // 流程实例管理
    saveFlowInstance,
    loadFlowInstance,
    executeFlowInstance,

    // WebSocket管理
    initWebSocket,
    disconnectWebSocket,


    // 参数连接相关方法
    validateParameterConnection,
  };
});
