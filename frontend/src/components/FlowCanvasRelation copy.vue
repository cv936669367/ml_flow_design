<template>
  <div class="flow-canvas-relation" ref="canvasContainer">
    <RelationGraph
      ref="relationGraphRef"
      :options="graphOptions"
      :on-node-click="handleNodeClick"
      :on-line-click="handleLineClick"
      :on-canvas-click="handleCanvasClick"
      :on-line-edit-finish="handleLineEditFinish"
      @drop="handleDrop"
      @dragover="handleDragOver"
    >
      <template #node="{ node }">
        <VipDemo4AIModel
          :node="node"
          :dataTypeColorMap="dataTypeColorMap"
          @port-mousedown="handlePortMouseDown"
        />
      </template>
      <template #graph-plug>
        <RGMiniView width="300px" height="150px" position="tr" />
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
import { RelationGraph, RGMiniView } from "relation-graph-vue3";

import { useFlowStore } from "@/stores/flowStore";
import { getNodeDefinition } from "@/utils/nodeTypes";
import VipDemo4AIModel from "./VipDemo4AIModel.vue";

const emit = defineEmits(["node-click", "edge-click", "canvas-click"]);

// 组件引用
const relationGraphRef = ref(null);
const canvasContainer = ref(null);

// 状态管理
const flowStore = useFlowStore();

// 数据类型颜色映射（与demo保持一致，使用数字索引）
const dataTypeColorMap = {
  0: "#4CAF50", // MODEL/string/object/any
  1: "#9C27B0", // LATENT/array
  2: "#2196F3", // INT/number/boolean
  3: "#FF9800", // CLIP
  4: "#F44336", // CONTROL_NET
  5: "#8BC34A", // CONDITIONING/text
  6: "#795548", // VAE
  7: "#00BCD4", // IMAGE/image/file
  8: "#607D8B", // CONTEXT_OPTIONS
  9: "#E91E63", // MOTION_LORA
  default: "#9E9E9E",
};

// relation-graph配置
const graphOptions = computed(() => ({
  debug: true,
  defaultJunctionPoint: "border",
  backgroundColor: "transparent",
  defaultNodeColor: "#404040",
  defaultNodeBorderColor: "#666666",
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
  },
  allowSwitchLineShape: false,
  allowSwitchJunctionPoint: false,
  isMoveByParentNode: false,
  defaultExpandHolderPosition: "right",
  moveToCenterWhenRefresh: false,
  zoomToFitWhenRefresh: false,
  useAnimationWhenRefresh: false,
}));

// 连线拖拽状态
const connectionState = reactive({
  isDragging: false,
  startNode: null,
  startPort: null,
  startPortType: null,
  currentX: 0,
  currentY: 0,
});

// 数据类型到数字的映射（与demo保持一致）
const dataTypeToNumber = {
  MODEL: 0,
  LATENT: 1,
  INT: 2,
  CLIP: 3,
  CONTROL_NET: 4,
  CONDITIONING: 5,
  VAE: 6,
  IMAGE: 7,
  CONTEXT_OPTIONS: 8,
  MOTION_LORA: 9,
  string: 0,
  number: 2,
  boolean: 2,
  array: 1,
  object: 0,
  image: 7,
  text: 5,
  file: 7,
  any: 0,
  default: 0,
};

// 将flowStore节点数据转换为relation-graph格式
const convertNodesToRGFormat = () => {
  return flowStore.nodes.map((node) => {
    const nodeDefinition = getNodeDefinition(node.data.type);

    // 转换输入输出格式以匹配VipDemo4AIModel，使用数字类型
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

    // 转换配置选项格式
    const options = [];
    if (node.data.config) {
      Object.entries(node.data.config).forEach(([key, value]) => {
        options.push({
          name: key,
          type: typeof value === "number" ? "number" : "string",
          value: String(value),
        });
      });
    }

    return {
      id: node.id,
      text: node.text || node.data.type,
      x: node.x,
      y: node.y,
      width: 350,
      height: "auto",
      color: node.color || "rgba(64,64,64,0.8)",
      fontColor: "#ffffff",
      borderColor:
        flowStore.selectedNode?.id === node.id ? "#00d4ff" : "#666666",
      borderWidth: flowStore.selectedNode?.id === node.id ? 2 : 1,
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

// 计算图数据
const graphData = computed(() => ({
  rootId: flowStore.nodes.length > 0 ? flowStore.nodes[0].id : "",
  nodes: convertNodesToRGFormat(),
  lines: [], // 使用elementLines而不是lines
  elementLines: convertEdgesToRGFormat(),
}));

// 更新图数据（仅在初始化或完全重建时使用）
const updateGraph = async () => {
  if (!relationGraphRef.value) return;

  try {
    const graphInstance = relationGraphRef.value.getInstance();
    await graphInstance.setJsonData(graphData.value);
  } catch (error) {
    console.error("更新图数据失败:", error);
  }
};

// 轻量级刷新（仅在必要时使用，如删除操作）
const refreshGraph = async () => {
  await nextTick();
  updateGraph();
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
        console.log("new node：", x, y, nodeSize.width, nodeSize.height);

        // 计算节点位置（考虑节点宽高的一半偏移）
        const position = {
          x: x - nodeSize.width / 2,
          y: y - nodeSize.height / 2,
        };

        console.log("Drop position (transformed):", position);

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
          width: 350,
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

        graphInstance.addNodes([rgNode]);
      },
    });
  } catch (error) {
    console.error("Drop error:", error);
  }
};

const handleDragOver = (event) => {
  event.preventDefault();
  event.dataTransfer.dropEffect = "copy";
};

// 处理节点点击
const handleNodeClick = (node, event) => {
  const graphInstance = relationGraphRef.value.getInstance();
  const elLines = graphInstance.getElementLines();
  elLines.forEach((line) => {
    const keywords = `_${node.id}-`;
    const refed = line.from.includes(keywords) || line.to.includes(keywords);
    line.animation = refed ? 2 : undefined;
  });
  flowStore.selectNode(node);
  emit("node-click", node);
};

// 处理连线点击
const handleLineClick = (line, link, event) => {
  console.log(line, link, "line, link");
  const edge = flowStore.edges.find((e) => e.id === line.id);
  if (edge) {
    flowStore.selectEdge(edge);
    emit("edge-click", edge);
  }
};

// 处理连线编辑完成
const handleLineEditFinish = (line, link, event) => {
  console.log("连线编辑完成:", line, link);
  console.log("line.from:", line.from, "line.to:", line.to);

  // 查找对应的edge
  const edge = flowStore.edges.find((e) => e.id === line.id);
  if (!edge) {
    console.log("未找到对应的edge");
    return;
  }

  // 解析新的from和to端口信息
  const fromMatch = line.from.match(/^([OI])_(.+)-(.+)$/);
  const toMatch = line.to.match(/^([OI])_(.+)-(.+)$/);

  // 处理格式异常情况
  if (!fromMatch || !toMatch) {
    console.log("连线格式不正确:", line.from, line.to);

    // 检查是否只是节点ID格式（没有端口信息）
    if (!line.from.includes("-") || !line.to.includes("-")) {
      console.log("连线端点格式异常，可能拖拽到了节点而不是端口");
      ElMessage.error("请将连线拖拽到具体的端口上，而不是节点");

      // 恢复原始连线
      const graphInstance = relationGraphRef.value.getInstance();
      const elementLines = graphInstance.getElementLines();
      const originalLine = elementLines.find((l) => l.id === line.id);
      if (originalLine) {
        originalLine.from = `O_${edge.from}-${edge.fromPort}`;
        originalLine.to = `I_${edge.to}-${edge.toPort}`;
        graphInstance.refresh();
      }
      return;
    }

    ElMessage.error("无法解析连线端口信息");
    return;
  }

  const newFromNode = fromMatch[2];
  const newFromPort = fromMatch[3];
  const newToNode = toMatch[2];
  const newToPort = toMatch[3];

  console.log("解析结果:", {
    newFromNode,
    newFromPort,
    newToNode,
    newToPort,
  });

  // 检查连接是否有效
  const fromNode = flowStore.nodes.find((n) => n.id === newFromNode);
  const toNode = flowStore.nodes.find((n) => n.id === newToNode);

  if (!fromNode || !toNode) {
    console.log("找不到对应的节点");
    ElMessage.error("连接的节点不存在");
    return;
  }

  // 验证端口类型匹配
  const fromNodeDef = getNodeDefinition(fromNode.data.type);
  const toNodeDef = getNodeDefinition(toNode.data.type);

  const fromPortDef = fromNodeDef?.outputs?.find((p) => p.name === newFromPort);
  const toPortDef = toNodeDef?.inputs?.find((p) => p.name === newToPort);

  if (!fromPortDef || !toPortDef) {
    console.log("端口定义不存在");
    ElMessage.error("连接的端口不存在");
    return;
  }

  // 验证端口类型匹配
  if (fromPortDef.type !== toPortDef.type) {
    console.log("端口类型不匹配:", fromPortDef.type, "vs", toPortDef.type);
    ElMessage.warning("端口类型不匹配，但仍允许连接");
  }

  // 更新flowStore中的边数据
  const updatedEdge = {
    ...edge,
    from: newFromNode,
    to: newToNode,
    fromPort: newFromPort,
    toPort: newToPort,
  };

  // 更新边数据
  flowStore.updateEdge(edge.id, updatedEdge);

  console.log("连线更新成功:", updatedEdge);
  ElMessage.success("连线修改成功");
};

// 处理连线删除
const handleDeleteSelectedLine = () => {
  if (flowStore.selectedEdge) {
    const edge = flowStore.selectedEdge;
    const graphInstance = relationGraphRef.value.getInstance();

    console.log("准备删除连线:", edge);
    console.log("edge对象的所有属性:", Object.keys(edge));
    console.log("edge.seeks_id:", edge.seeks_id);

    // 获取删除前的连线数量
    const beforeCount = graphInstance.getElementLines().length;
    console.log("删除前连线数量:", beforeCount);

    try {
      // 参考demo的实现，从relation-graph中获取正确的连线对象
      const elementLines = graphInstance.getElementLines();
      console.log("所有连线对象:", elementLines);

      // 找到匹配的连线对象
      const lineToRemove = elementLines.find((line) => line.id === edge.id);
      console.log("找到的连线对象:", lineToRemove);

      if (lineToRemove) {
        console.log("lineToRemove的所有属性:", Object.keys(lineToRemove));
        console.log("lineToRemove.seeks_id:", lineToRemove.seeks_id);

        // 使用seeks_id删除连线（参考demo的实现）
        const deleteId = lineToRemove.seeks_id || lineToRemove.id;
        console.log("使用ID删除连线:", deleteId);

        graphInstance.removeLinkById(deleteId);

        // 检查删除后的连线数量
        const afterCount = graphInstance.getElementLines().length;
        console.log("删除后连线数量:", afterCount);

        if (afterCount < beforeCount) {
          console.log("连线删除成功");

          // 从flowStore中删除连线数据
          flowStore.removeEdge(edge.id);
          // 清除选中状态
          flowStore.clearSelection();

          ElMessage.success("连线已删除");
        } else {
          console.log("连线删除失败，数量没有变化");
          ElMessage.error("连线删除失败");
        }
      } else {
        console.log("未找到要删除的连线对象");
        ElMessage.error("未找到要删除的连线");
      }
    } catch (error) {
      console.error("删除连线时出错:", error);
      ElMessage.error("删除连线失败: " + error.message);
    }
  }
};

// 处理画布点击
const handleCanvasClick = (event) => {
  // 清除所有选中状态
  flowStore.clearSelection();
  emit("canvas-click");
};

// 处理端口鼠标按下事件
const handlePortMouseDown = ({ event, node, port, portType }) => {
  console.log("🔵 端口鼠标按下事件:", {
    nodeId: node.id,
    portName: port.name,
    portType: portType,
    eventType: event.type,
  });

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

  console.log("🔵 连线状态已设置:", connectionState);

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
};

// 处理连线拖拽结束
const handleConnectionMouseUp = (event) => {
  console.log("🟢 连线拖拽结束事件:", {
    isDragging: connectionState.isDragging,
    clientX: event.clientX,
    clientY: event.clientY,
  });

  if (!connectionState.isDragging) return;

  // 查找目标端口
  const targetElement = document.elementFromPoint(event.clientX, event.clientY);
  console.log("🟢 目标元素:", targetElement);

  const targetPortElement = findTargetPortElement(targetElement);
  console.log("🟢 目标端口元素:", targetPortElement);

  if (targetPortElement) {
    const targetNodeId = targetPortElement.dataset.node;
    const targetPortName = targetPortElement.dataset.port;
    const targetNode = flowStore.nodes.find((n) => n.id === targetNodeId);

    console.log("🟢 目标连接信息:", {
      targetNodeId,
      targetPortName,
      targetNode: targetNode?.id,
    });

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

      console.log("🟢 创建新边:", newEdge);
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

      console.log("🟢 创建rgLine对象:", rgLine);
      console.log("🟢 rgLine.from格式:", rgLine.from);
      console.log("🟢 rgLine.to格式:", rgLine.to);

      const graphInstance = relationGraphRef.value.getInstance();

      try {
        graphInstance.addElementLines([rgLine]);
        console.log("🟢 成功添加连线到relation-graph");
        // 显示成功消息
        ElMessage.success("连线创建成功");
      } catch (error) {
        console.error("🔴 添加连线到relation-graph失败:", error);
        ElMessage.error("连线创建失败: " + error.message);
      }
    } else {
      // 显示错误消息
      ElMessage.warning("无效的连接");
    }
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
  console.log("验证连接:", {
    startNode: connectionState.startNode.id,
    startPort: connectionState.startPort.name,
    startPortType: connectionState.startPortType,
    targetNode: targetNode.id,
    targetPort: targetPortName,
  });

  // 不能连接到自己
  if (connectionState.startNode.id === targetNode.id) {
    console.log("连接失败: 不能连接到同一个节点");
    return false;
  }

  // 输出端口只能连接到输入端口
  if (connectionState.startPortType === "output") {
    const targetNodeDef = getNodeDefinition(targetNode.data.type);
    console.log("目标节点定义:", targetNodeDef);
    const targetPort = targetNodeDef?.inputs?.find(
      (p) => p.name === targetPortName,
    );
    console.log("找到的目标端口:", targetPort);
    if (!targetPort) {
      console.log("连接失败: 目标端口不是输入端口或不存在");
      return false;
    }
    return true;
  }

  // 输入端口只能连接到输出端口
  if (connectionState.startPortType === "input") {
    const targetNodeDef = getNodeDefinition(targetNode.data.type);
    console.log("目标节点定义:", targetNodeDef);
    const targetPort = targetNodeDef?.outputs?.find(
      (p) => p.name === targetPortName,
    );
    console.log("找到的目标端口:", targetPort);
    if (!targetPort) {
      console.log("连接失败: 目标端口不是输出端口或不存在");
      return false;
    }
    return true;
  }

  console.log("连接失败: 未知的端口类型");
  return false;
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
  updateGraph();

  // 添加键盘事件监听
  const handleKeyDown = (event) => {
    if (event.key === "Delete" || event.key === "Backspace") {
      // 使用flowStore.selectedEdge而不是getEditingLine
      if (flowStore.selectedEdge) {
        event.preventDefault();
        handleDeleteSelectedLine();
      }
    }
  };

  document.addEventListener("keydown", handleKeyDown);

  // 组件卸载时清理事件监听器
  onUnmounted(() => {
    document.removeEventListener("keydown", handleKeyDown);
  });
});

// 暴露方法给父组件
defineExpose({
  refreshGraph,
  handleDeleteSelectedLine,
});
</script>

<style scoped>
.flow-canvas-relation {
  width: 100%;
  height: 100%;
  background: #1a1a1a;
  position: relative;
  overflow: hidden;
}
</style>
