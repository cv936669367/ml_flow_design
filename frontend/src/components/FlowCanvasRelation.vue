<template>
  <div class="flow-canvas-relation" ref="canvasContainer">
    <RelationGraph ref="relationGraphRef" :options="graphOptions" :on-node-click="handleNodeClick"
      :on-line-click="handleLineClick" :on-canvas-click="handleCanvasClick" @drop="handleDrop"
      @dragover="handleDragOver" :on-node-drag-end="onNodeDragEnd">
      <template #node="{ node }">
        <NodeCard :node="node" :dataTypeColorMap="dataTypeColorMap" :disabled="props.disabled"
          @port-mousedown="handlePortMouseDown" @execute-node="handleNodeSlotEvent" />
      </template>
      <template #graph-plug>
        <RGMiniView width="300px" height="130px" position="tr" />
        <RGEditingReferenceLine />
        <RGBackground>
          <div :style="{
            width: '100%',
            height: '100%',
            backgroundImage: `url('/watermark.png')`,
            backgroundSize: '200px 200px',
            backgroundRepeat: 'repeat',
            backgroundColor: '#25242ce6'
          }" />
        </RGBackground>
      </template>
    </RelationGraph>
  </div>
</template>

<script setup>
import {
  ref,
  reactive,
  computed,
  onMounted,
  onUnmounted,
  watch,
  nextTick,
} from "vue";
import { ElMessage } from "element-plus";
import {
  RelationGraph,
  RGMiniView,
  RGEditingReferenceLine,
  RGBackground
} from "relation-graph-vue3";

import { useFlowStore } from "@/stores/flowStore";
import { getNodeDefinition } from "@/utils/nodeTypes";
import NodeCard from "./NodeCard.vue";

// 接收props
const props = defineProps({
  disabled: {
    type: Boolean,
    default: false,
  },
});

// 组件引用
const relationGraphRef = ref(null);
const canvasContainer = ref(null);

// 状态管理
const flowStore = useFlowStore();

// 数据类型颜色映射（与demo保持一致，使用数字索引）
const dataTypeColorMap = {
  0: "#4CAF50", // dataframe/string/any
  1: "#9C27B0", // array
  2: "#2196F3", // model
  3: "#FF9800", // int/number
  4: "#F44336", // boolean
  5: "#ed7334", // scaler
  6: "#795548", // object
  7: "#00BCD4", // IMAGE/image/file
  8: "#607D8B", // CONTEXT_OPTIONS
  9: "#E91E63", // MOTION_LORA
  10: "#f2ff50",
  default: "#9E9E9E",
};
// 数据类型到数字的映射（与demo保持一致）
const dataTypeToNumber = {
  dataframe: 0,
  string: 10,
  text: 10,
  array: 1,
  model: 2,
  int: 3,
  number: 3,
  boolean: 4,
  scaler: 5,

  object: 6,
  file: 7,
  any: 0,
  default: 0,
};

// relation-graph配置
const graphOptions = computed(() => ({
  debug: false,
  defaultJunctionPoint: "border",
  backgroundColor: "transparent",
  defaultNodeColor: "#404040",
  // defaultNodeBorderColor: "#666666",
  defaultLineColor: "#0b8ee1",
  defaultLineWidth: 2,
  defaultLineMarker: {
    markerWidth: 12,
    markerHeight: 12,
    refX: 6,
    refY: 3,
    data: "M 0 0, V 6, L 6 3, Z",
  },
  defaultShowLineLabel: false,
  defaultNodeShape: 1,
  defaultNodeWidth: 200,
  defaultNodeHeight: 120,
  layout: {
    layoutName: "fixed",
    distance_coefficient: 0.3,
  },
  allowSwitchLineShape: false,
  allowSwitchJunctionPoint: false,
  isMoveByParentNode: false,
  defaultExpandHolderPosition: "right",
  moveToCenterWhenRefresh: false,
  zoomToFitWhenRefresh: false,
  useAnimationWhenRefresh: false,
  // 根据disabled状态动态设置节点交互
  disableDragNode: props.disabled,
  disableNodeClickEffect: props.disabled,
}));

// 连线拖拽状态
const connectionState = reactive({
  isDragging: false,
  startNode: null,
  startPort: null,
  startPortType: null,
  currentX: 0,
  currentY: 0,
  tempLine: null, // 临时连线元素
  startX: 0, // 拖拽起始X坐标
  startY: 0, // 拖拽起始Y坐标
});



const onNodeDragEnd = (node) => {
  flowStore.nodes.find((n) => n.id === node.id).x = node.x;
  flowStore.nodes.find((n) => n.id === node.id).y = node.y;
}
// 将flowStore节点数据转换为relation-graph格式
const convertNodesToRGFormat = () => {
  return flowStore.nodes.map((node) => {
    const nodeDefinition = getNodeDefinition(node.data.type);

    // 转换输入输出格式以匹配NodeCard，使用数字类型
    const inputs = (nodeDefinition?.inputs || []).map((input) => ({
      name: input.name,
      type: dataTypeToNumber[input.type] || dataTypeToNumber.default,
      typeName: input.type,
      tip: input.tip,
    }));

    const outputs = (nodeDefinition?.outputs || []).map((output) => ({
      name: output.name,
      type: dataTypeToNumber[output.type] || dataTypeToNumber.default,
      typeName: output.type,
    }));

    // 转换配置选项格式
    const options = [];
    if (node.data.config) {
      Object.entries(node.data.config).forEach(([key, value]) => {
        const option = {
          name: key,
          type: typeof value,
          value: typeof value === "object" ? JSON.stringify(value) : String(value),
        };
        options.push(option);
      });
    }
    return {
      id: node.id,
      text: node.text || node.data.type,
      x: node.x,
      y: node.y,
      width: "auto",
      height: "auto",
      color: node.color || "rgba(64,64,64,0.8)",
      fontColor: "#ffffff",
      nodeShape: 1,
      data: {
        ...node.data,
        input: inputs,
        output: outputs,
        options: options,
        status: node.data.status || "pending",
        error: node.data.error || null,
        result: node.data.result || null,
      },
      executionData: node.executionData || null,
    };
  });
};

// 将flowStore边数据转换为relation-graph的elementLines格式
const convertEdgesToRGFormat = () => {
  return flowStore.edges.map((edge) => {
    // 获取连线的数据类型以确定颜色
    const fromNode = flowStore.nodes.find((n) => n.id === edge.from);
    const fromNodeDef = getNodeDefinition(fromNode?.data.type);
    const fromPort = fromNodeDef?.outputs?.find(
      (p) => p.name === edge.fromPort,
    );
    const dataTypeString = fromPort?.type || "default";
    const dataTypeNumber =
      dataTypeToNumber[dataTypeString] || dataTypeToNumber.default;

    return {
      id: edge.id,
      from: `O_${edge.from}-${edge.fromPort}`,
      to: `I_${edge.to}-${edge.toPort}`,
      fromJunctionPoint: "right",
      toJunctionPoint: "left",
      color: dataTypeColorMap[dataTypeNumber] || dataTypeColorMap.default,
      lineWidth: 3,
      lineShape: 6, // 使用贝塞尔曲线
      text: "",
      data: {
        fromPort: edge.fromPort,
        toPort: edge.toPort,
        connectionType: edge.connectionType || "data",
      },
    };
  });
};

// 响应式节点数据 - 直接绑定到RelationGraph
const rgNodes = computed(() => {
  const result = convertNodesToRGFormat();
  return result;
});

// 响应式连线数据 - 直接绑定到RelationGraph  
const rgLines = computed(() => convertEdgesToRGFormat());

// 更新图数据 - 使用局部更新避免画布刷新
const updateGraphData = async () => {
  if (!relationGraphRef.value) return;

  try {
    const graphInstance = relationGraphRef.value.getInstance();
    const graphData = {
      rootId: rgNodes.value.length > 0 ? rgNodes.value[0].id : "",
      nodes: rgNodes.value,
      lines: [],
      elementLines: rgLines.value,
    };
    await graphInstance.setJsonData(graphData);
  } catch (error) {
    console.error("更新图数据失败:", error);
  }
};

// 局部更新节点数据 - 避免画布刷新
const updateNodesPartially = async (newNodes) => {
  if (!relationGraphRef.value) return;
  const graphInstance = relationGraphRef.value.getInstance();
  newNodes.forEach(node => {
    const existingNode = graphInstance.getNodeById(node.id);
    if (existingNode) {
      // 更新现有节点的属性（避免完全替换）
      existingNode.borderColor = node.borderColor;
      existingNode.borderWidth = node.borderWidth;
      existingNode.data = { ...existingNode.data, ...node.data };
      existingNode.executionData = node.executionData;
    } else {
      // 节点不存在，添加新节点
      graphInstance.addNodes([node]);
    }
  })
};

// 初始化图布局（仅在组件挂载时使用）
const initializeGraph = async () => {
  if (!relationGraphRef.value) return;

  try {
    await updateGraphData();


    const graphInstance = relationGraphRef.value.getInstance();
    // await graphInstance.moveToCenter(); // 根据节点分布找到画面中心并居中
    // await graphInstance.zoomToFit(); // 缩放到合适大小，以让所有节点可以在可见区域展示
  } catch (error) {
    console.error("初始化图布局失败:", error);
  }
};


// 监听节点数据变化 - 使用局部更新
watch(
  rgNodes,
  async (newNodes) => {
    await updateNodesPartially(newNodes);
  },
  { deep: true }
);

// 监听disabled属性变化，动态更新relation-graph选项
watch(
  () => props.disabled,
  async (newDisabled) => {
    const graphInstance = relationGraphRef.value?.getInstance();
    if (graphInstance) {
      try {
        // 保存当前的缩放和位置状态
        const currentZoom = graphInstance.options.canvasZoom;
        const currentOffset = graphInstance.options.canvasOffset;

        // 更新选项
        const updatedOptions = {
          ...graphOptions.value,
          disableDragNode: newDisabled,
          disableNodeClickEffect: newDisabled,
        };
        await graphInstance.setOptions(updatedOptions, true);

        // 恢复缩放和位置状态
        if (currentZoom !== undefined) {
          graphInstance.options.canvasZoom = currentZoom;
        }
        if (currentOffset) {
          graphInstance.options.canvasOffset = currentOffset;
        }

      } catch (error) {
        console.error("更新relation-graph选项失败:", error);
      }
    }
  }
);

// 轻量级刷新（仅在必要时使用，如删除操作）
const refreshGraph = async () => {
  await nextTick();
  initializeGraph();
};

// 处理拖拽放置
const handleDrop = async (event) => {
  event.preventDefault();
  try {
    const nodeType = event.dataTransfer.getData("application/json");
    const nodeData = JSON.parse(nodeType);

    // 获取relation-graph实例
    const graphInstance = relationGraphRef.value?.getInstance();
    if (!graphInstance) {
      console.error("Graph instance not available");
      return;
    }

    // 使用relation-graph的内置方法处理节点创建
    graphInstance.startCreatingNodePlot(event, {
      templateText: nodeData.label || nodeData.type,
      templateNode: JSON.parse(JSON.stringify(nodeData)),
      onCreateNode: (x, y) => {
        const nodeSize = { width: 350, height: 120 }; // 使用固定的节点尺寸

        // 计算节点位置（考虑节点宽高的一半偏移）
        const position = {
          x: x - nodeSize.width / 2,
          y: y - nodeSize.height / 2,
        };

        // 添加节点到flowStore（保持数据同步）
        flowStore.addNode(nodeData, position);

        // 获取新添加的节点
        const newNode = flowStore.nodes[flowStore.nodes.length - 1];
        const nodeDefinition = getNodeDefinition(newNode.data.type);

        // 转换为relation-graph格式
        const inputs = (nodeDefinition?.inputs || []).map((input) => ({
          name: input.name,
          type: dataTypeToNumber[input.type] || dataTypeToNumber.default,
          typeName: input.type,
        }));

        const outputs = (nodeDefinition?.outputs || []).map((output) => ({
          name: output.name,
          type: dataTypeToNumber[output.type] || dataTypeToNumber.default,
          typeName: output.type,
        }));

        const options = [];
        if (newNode.data.config) {
          Object.entries(newNode.data.config).forEach(([key, value]) => {
            options.push({
              name: key,
              type: typeof value === "number" ? "number" : "string",
              value: String(value),
            });
          });
        }

        // 直接使用addNodes添加到relation-graph，无需刷新整个画布
        const rgNode = {
          id: newNode.id,
          text: newNode.text || newNode.data.type,
          x: position.x,
          y: position.y,
          width: 'auto',
          height: "auto",
          color: newNode.color || "rgba(64,64,64,0.8)",
          fontColor: "#ffffff",
          borderColor: "#666666",
          borderWidth: 1,
          nodeShape: 1,
          data: {
            ...newNode.data,
            input: inputs,
            output: outputs,
            options: options,
            status: newNode.data.status || "pending",
            error: newNode.data.error || null,
            result: newNode.data.result || null,
          },
        };
        console.log(rgNode, 'node1')
        graphInstance.addNodes([rgNode]);
      },
    });
  } catch (error) {
    console.error("Drop error:", error);
  }
};

const handleDragOver = (event) => {
  console.log(12312321)
  event.preventDefault();
  event.dataTransfer.dropEffect = "copy";
};

// 处理节点点击
const handleNodeClick = (node, event) => {
  console.log(node, 'node2')
  const graphInstance = relationGraphRef.value.getInstance();
  const elLines = graphInstance.getElementLines();
  elLines.forEach((line) => {
    const keywords = `_${node.id}-`;
    const refed = line.from.includes(keywords) || line.to.includes(keywords);
    line.animation = refed ? 2 : undefined;
  });
  // 即使在执行状态下也允许选择节点查看状态
  flowStore.selectNode(node);
};

// 处理连线点击
const handleLineClick = (line, link, event) => {

  // 启用relation-graph内置的连线选中视觉效果
  if (relationGraphRef.value) {
    const graphInstance = relationGraphRef.value.getInstance();
    graphInstance.setEditingLine(line, link);
  }

  // 即使在执行状态下也允许选择连线查看信息
  const edge = flowStore.edges.find((e) => e.id === line.id);
  if (edge) {
    flowStore.selectEdge(edge);
    emit("edge-click", edge);
  }
};

// 处理画布点击
const handleCanvasClick = (event) => {
  // 即使在执行状态下也允许清除选择
  flowStore.clearSelection();
  const graphInstance = relationGraphRef.value.getInstance();
  const elLines = graphInstance.getElementLines();
  elLines.forEach((line) => {
    line.animation = undefined;
  });
  if (graphInstance) {
    graphInstance.clearChecked();
  }
};

// 处理端口鼠标按下事件
const handlePortMouseDown = ({ event, node, port, portType }) => {
  // 检查是否被禁用
  if (props.disabled) {
    ElMessage.warning("流程执行中，无法创建连线");
    return;
  }

  // 强制阻止所有默认行为和事件传播
  event.preventDefault();
  event.stopPropagation();
  event.stopImmediatePropagation();

  // 阻止relation-graph的节点拖拽事件
  if (event.target) {
    event.target.style.pointerEvents = "none";
    setTimeout(() => {
      if (event.target) {
        event.target.style.pointerEvents = "auto";
      }
    }, 100);
  }

  connectionState.isDragging = true;
  connectionState.startNode = node;
  connectionState.startPort = port;
  connectionState.startPortType = portType;
  connectionState.currentX = event.clientX;
  connectionState.currentY = event.clientY;

  // 记录拖拽起始位置（相对于画布）
  const canvasRect = canvasContainer.value.getBoundingClientRect();
  connectionState.startX = event.clientX - canvasRect.left;
  connectionState.startY = event.clientY - canvasRect.top;

  // 添加全局鼠标事件监听
  document.addEventListener("mousemove", handleConnectionMouseMove, {
    capture: true,
  });
  document.addEventListener("mouseup", handleConnectionMouseUp, {
    capture: true,
  });
};

// 处理连线拖拽移动
const handleConnectionMouseMove = (event) => {
  if (!connectionState.isDragging) return;

  connectionState.currentX = event.clientX;
  connectionState.currentY = event.clientY;

  // 这里可以添加临时连线的视觉反馈
  // 删除之前的临时连线
  if (connectionState.tempLine) {
    connectionState.tempLine.remove();
    connectionState.tempLine = null;
  }

  // 获取画布容器
  const canvasRect = canvasContainer.value.getBoundingClientRect();

  // 将鼠标坐标转换为画布坐标
  const canvasX = event.clientX - canvasRect.left;
  const canvasY = event.clientY - canvasRect.top;

  // 使用记录的拖拽起始位置
  const startX = connectionState.startX;
  const startY = connectionState.startY;

  // 创建贝塞尔曲线路径
  const controlOffset = Math.abs(canvasX - startX) * 0.5;
  const pathData = `M ${startX} ${startY} C ${startX + controlOffset} ${startY}, ${canvasX - controlOffset} ${canvasY}, ${canvasX} ${canvasY}`;

  // 创建临时连线覆盖层（避免relation-graph SVG操作问题）
  let tempLineContainer = document.getElementById('temp-line-container');
  if (!tempLineContainer) {
    tempLineContainer = document.createElement('div');
    tempLineContainer.id = 'temp-line-container';
    tempLineContainer.style.position = 'absolute';
    tempLineContainer.style.top = '0';
    tempLineContainer.style.left = '0';
    tempLineContainer.style.width = '100%';
    tempLineContainer.style.height = '100%';
    tempLineContainer.style.pointerEvents = 'none';
    tempLineContainer.style.zIndex = '1000';
    canvasContainer.value.appendChild(tempLineContainer);
  }

  // 创建SVG容器
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.style.position = 'absolute';
  svg.style.top = '0';
  svg.style.left = '0';
  svg.style.width = '100%';
  svg.style.height = '100%';
  svg.style.pointerEvents = 'none';

  // 创建临时连线元素
  const tempPath = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  tempPath.setAttribute('d', pathData);
  tempPath.setAttribute('stroke', '#0b8ee1');
  tempPath.setAttribute('stroke-width', '3');
  tempPath.setAttribute('fill', 'none');
  tempPath.setAttribute('stroke-dasharray', '8,4');
  tempPath.style.opacity = '0.8';

  // 添加到SVG中
  svg.appendChild(tempPath);
  tempLineContainer.appendChild(svg);
  connectionState.tempLine = tempLineContainer;

};

// 处理连线拖拽结束
const handleConnectionMouseUp = (event) => {
  if (!connectionState.isDragging) return;

  // 查找目标端口
  const targetElement = document.elementFromPoint(event.clientX, event.clientY);

  const targetPortElement = findTargetPortElement(targetElement);

  if (targetPortElement) {
    const targetNodeId = targetPortElement.dataset.node;
    const targetPortName = targetPortElement.dataset.port;
    const targetNode = flowStore.nodes.find((n) => n.id === targetNodeId);

    if (
      targetNode &&
      validateConnection(connectionState, targetNode, targetPortName)
    ) {
      // 创建新的边
      const newEdge = {
        from: connectionState.startNode.id,
        to: targetNodeId,
        fromPort: connectionState.startPort.name,
        toPort: targetPortName,
        connectionType: "data",
      };

      flowStore.addEdge(newEdge);

      // 直接添加连线到relation-graph，无需刷新整个画布
      const edge = flowStore.edges[flowStore.edges.length - 1];
      const fromNode = flowStore.nodes.find((n) => n.id === edge.from);
      const fromNodeDef = getNodeDefinition(fromNode?.data.type);
      const fromPort = fromNodeDef?.outputs?.find(
        (p) => p.name === edge.fromPort,
      );
      const dataTypeString = fromPort?.type || "default";
      const dataTypeNumber =
        dataTypeToNumber[dataTypeString] || dataTypeToNumber.default;

      const rgLine = {
        id: edge.id,
        from: `O_${edge.from}-${edge.fromPort}`,
        to: `I_${edge.to}-${edge.toPort}`,
        fromJunctionPoint: "right",
        toJunctionPoint: "left",
        color: dataTypeColorMap[dataTypeNumber] || dataTypeColorMap.default,
        lineWidth: 3,
        lineShape: 6,
        text: "",
        data: {
          fromPort: edge.fromPort,
          toPort: edge.toPort,
          connectionType: edge.connectionType || "data",
        },
      };

      const graphInstance = relationGraphRef.value.getInstance();

      try {
        graphInstance.addElementLines([rgLine]);
        // 显示成功消息
        ElMessage.success("连线创建成功");
      } catch (error) {
        console.error("添加连线到relation-graph失败:", error);
        ElMessage.error("连线创建失败: " + error.message);
      }
    } else {
      // 显示错误消息
      // ElMessage.warning("无效的连接");
    }
  }

  // 删除临时连线
  if (connectionState.tempLine) {
    connectionState.tempLine.remove();
    connectionState.tempLine = null;
  }
  // 清理临时连线容器
  const tempLineContainer = document.getElementById('temp-line-container');
  if (tempLineContainer) {
    tempLineContainer.remove();
  }

  // 重置连线状态
  connectionState.isDragging = false;
  connectionState.startNode = null;
  connectionState.startPort = null;
  connectionState.startPortType = null;

  // 移除全局事件监听
  document.removeEventListener("mousemove", handleConnectionMouseMove, {
    capture: true,
  });
  document.removeEventListener("mouseup", handleConnectionMouseUp, {
    capture: true,
  });
};

// 查找目标端口元素
const findTargetPortElement = (element) => {
  let current = element;
  while (current && current !== document.body) {
    if (current.classList && current.classList.contains("node-port")) {
      return current;
    }
    current = current.parentElement;
  }
  return null;
};

// 验证连接是否有效
const validateConnection = (connectionState, targetNode, targetPortName) => {

  // 不能连接到自己
  if (connectionState.startNode.id === targetNode.id) {
    ElMessage.error("不能连接到同一个节点");
    return false;
  }

  const startNodeDef = getNodeDefinition(connectionState.startNode.data.type);
  const targetNodeDef = getNodeDefinition(targetNode.data.type);

  if (!startNodeDef || !targetNodeDef) {
    ElMessage.error("节点类型定义不存在");
    return false;
  }

  // 输出端口只能连接到输入端口
  if (connectionState.startPortType === "output") {
    const sourcePort = startNodeDef.outputs?.find(
      (p) => p.name === connectionState.startPort.name,
    );
    const targetPort = targetNodeDef.inputs?.find(
      (p) => p.name === targetPortName,
    );

    if (!sourcePort) {
      ElMessage.error("源端口不存在");
      return false;
    }

    if (!targetPort) {
      ElMessage.error("目标端口不是输入端口或不存在");
      return false;
    }

    // 检查数据类型兼容性
    if (!isDataTypeCompatible(sourcePort.type, targetPort.type)) {
      ElMessage.error(
        `数据类型不兼容：${sourcePort.type} 无法连接到 ${targetPort.type}`,
      );
      return false;
    }

    // 检查是否已存在连接到该输入端口（除非是特殊节点）
    if (!isSpecialNode(targetNode.data.type)) {
      const existingConnection = flowStore.edges.find(
        (edge) => edge.to === targetNode.id && edge.toPort === targetPortName,
      );
      if (existingConnection) {
        ElMessage.error("该输入端口已有连接，请先删除现有连接");
        return false;
      }
    }

    return true;
  }

  // 输入端口只能连接到输出端口
  if (connectionState.startPortType === "input") {
    const sourcePort = startNodeDef.inputs?.find(
      (p) => p.name === connectionState.startPort.name,
    );
    const targetPort = targetNodeDef.outputs?.find(
      (p) => p.name === targetPortName,
    );

    if (!sourcePort) {
      ElMessage.error("源端口不存在");
      return false;
    }

    if (!targetPort) {
      ElMessage.error("目标端口不是输出端口或不存在");
      return false;
    }

    // 检查数据类型兼容性
    if (!isDataTypeCompatible(targetPort.type, sourcePort.type)) {
      ElMessage.error(
        `数据类型不兼容：${targetPort.type} 无法连接到 ${sourcePort.type}`,
      );
      return false;
    }

    return true;
  }

  ElMessage.error("未知的端口类型");
  return false;
};

// 检查数据类型兼容性
const isDataTypeCompatible = (sourceType, targetType) => {
  // 相同类型直接兼容
  if (sourceType === targetType) {
    return true;
  }

  // 定义类型兼容性规则
  const compatibilityRules = {
    // dataframe 
    dataframe: ["dataframe"],
    // array 可以连接到 array
    array: ["array"],
    // model 只能连接到 model
    model: ["model"],
    // number 可以连接到 number
    number: ["number"],
    // string 只能连接到 string
    string: ["string"]
  };

  const compatibleTypes = compatibilityRules[sourceType] || [sourceType];
  return compatibleTypes.includes(targetType);
};

// 检查是否为特殊节点（允许多连接）
const isSpecialNode = (nodeType) => {
  const specialNodes = ["table_view", "chart_view"];
  return specialNodes.includes(nodeType);
};


// 简化的选中节点监听 - 避免频繁DOM操作
watch(
  () => flowStore.selectedNode?.id,
  (newSelectedNodeId, oldSelectedNodeId) => {
    // 只在选中节点真正改变时更新，避免频繁操作
    if (newSelectedNodeId !== oldSelectedNodeId && relationGraphRef.value) {
      nextTick(() => {
        const graphInstance = relationGraphRef.value;

        // 移除所有选中状态
        const allNodes = graphInstance.$el.querySelectorAll(".rel-node");
        allNodes.forEach((node) => node.classList.remove("selected"));

        // 添加新的选中状态
        if (newSelectedNodeId) {
          const selectedNode = graphInstance.$el.querySelector(
            `[data-node-id="${newSelectedNodeId}"]`,
          );
          if (selectedNode) {
            selectedNode.classList.add("selected");
          }
        }
      });
    }
  },
);

// 组件挂载后初始化
onMounted(async () => {
  await nextTick();
  initializeGraph();
});

// 处理节点组件事件
const handleNodeSlotEvent = (eventData) => {
  // 向上传递执行节点事件
  emit("execute-node", eventData);
};

// 定义emits
const emit = defineEmits(["execute-node"]);

// 暴露方法给父组件
defineExpose({
  refreshGraph,
});
</script>
<style>
.relation-graph .rel-nodediv-for-webkit {
  z-index: auto !important;
}

.relation-graph .rel-linediv-el-lines {
  z-index: 50 !important;
  pointer-events: none;
}

.relation-graph .rel-node-peel-checked {
  z-index: 10001 !important;
}

.relation-graph .rel-node-peel-checked .c-model-io {
  z-index: 10001 !important;
}
</style>
<style lang="scss" scoped>
.flow-canvas-relation {
  width: 100%;
  height: 100%;
  background: #1a1a1a;
  position: relative;
  overflow: hidden;
  /* 禁用文本选择 - 解决拖拽时文本被选中的问题 */
  -webkit-user-select: none;
  -moz-user-select: none;
  -ms-user-select: none;
  user-select: none;
  /* 禁用拖拽选择 */
  -webkit-user-drag: none;
  -khtml-user-drag: none;
  -moz-user-drag: none;
  -o-user-drag: none;
  user-drag: none;
}

/* Modify the style when a line is selected: */
::v-deep(.relation-graph) {
  .c-rg-line-checked {
    stroke: rgb(255 24 24) !important;
  }

  /* 禁用整个图形区域的文本选择 */
  -webkit-user-select: none;
  -moz-user-select: none;
  -ms-user-select: none;
  user-select: none;

  /* 禁用所有子元素的文本选择 */
  * {
    -webkit-user-select: none;
    -moz-user-select: none;
    -ms-user-select: none;
    user-select: none;
    -webkit-user-drag: none;
    -khtml-user-drag: none;
    -moz-user-drag: none;
    -o-user-drag: none;
    user-drag: none;
  }

  /* 允许输入框和可编辑元素的文本选择 */
  input,
  textarea,
  [contenteditable="true"] {
    -webkit-user-select: text !important;
    -moz-user-select: text !important;
    -ms-user-select: text !important;
    user-select: text !important;
  }
}

::v-deep(.relation-graph .rel-node-checked) {
  transition: background-color .2s ease, outline .2s ease, color .2s ease, -webkit-box-shadow .2s ease;
  box-shadow: 0 0 0 3px #8547bf;
}
</style>