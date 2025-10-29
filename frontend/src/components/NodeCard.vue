<template>
    <div class="node-container">
        <!-- Exec Num显示块 - 左上角 -->
        <!-- <div v-if="node.executionData?.exec_num" class="exec-num-badge">
            exec_index: {{ node.executionData.exec_num }}
        </div> -->
        <!-- Duration显示块 - 左上角 -->
        <div v-if="node.executionData?.exec_num && node.executionData?.duration" class="duration-badge">
            <span style="font-weight: 500;font-size: 15px;color:aquamarine">{{ node.executionData.exec_num }}</span> {{
                node.executionData.duration }}
        </div>


        <div class="c-model" :style="{ backgroundColor: node.color || '#1f2937', width: '350px', height: 'auto' }">
            <div class="c-model-title">
                {{ node.text }}
                <!-- 表格图标 - 当有表格数据时显示 -->
                <div v-if="shouldShowTable" class="table-icon" @click="toggleTableCard"
                    :class="{ active: showTableCard }">
                    <el-icon :size="16">
                        <Grid />
                    </el-icon>
                </div>
            </div>
            <div class="c-model-io">
                <div class="c-col-left">
                    <template v-for="input of node.data.input" :key="input.name">
                        <div :id="`I_${node.id}-${input.name}`" class="node-port input-port" :data-node="node.id"
                            :data-port="input.name" :data-port-type="input.type">
                            <i class="el-icon-info" :class="getPortDotClass(input.name, 'input')"
                                :style="{ color: dataTypeColorMap[input.type] || dataTypeColorMap.default }" />
                            {{ input.name }}:{{ input.typeName }}
                            <el-tooltip v-if="input.tip" :content="input.tip" placement="top">
                                <el-icon size="18" color="#edff03">
                                    <Warning />
                                </el-icon>
                            </el-tooltip>
                        </div>
                    </template>
                </div>
                <div class="c-col-right">
                    <template v-for="output of node.data.output" :key="output.name">
                        <div :id="`O_${node.id}-${output.name}`" class="node-port output-port" :data-node="node.id"
                            :data-port="output.name" :data-port-type="output.type">
                            {{ output.name }}:{{ output.typeName }}
                            <i class="el-icon-info" :class="getPortDotClass(output.name, 'output')"
                                @mousedown="handlePortMouseDown($event, node, output, 'output')"
                                :style="{ color: dataTypeColorMap[output.type] || dataTypeColorMap.default }" />
                        </div>
                    </template>
                </div>
            </div>
            <div class="c-model-options">
                <template v-for="opt of node.data.options" :key="opt.name">
                    <div>
                        <div v-if="opt.name === '_textarea'" class="c-model-opt"
                            style="padding: 0px;overflow: hidden;width:400px;">
                            <textarea
                                style="height:100px;width:100%;background-color: transparent;border-radius: 10px;color: #ffffff;">{{ opt.value }}</textarea>
                        </div>
                        <div v-else-if="opt.name === '_image'" class="c-model-opt"
                            style="padding: 0px;overflow: hidden;">
                            <img :src="opt.value" style="width:100%;user-select: none;-webkit-user-drag: none;">
                        </div>
                        <div v-else class="c-model-opt">
                            <div class="c-col-left">
                                <div> {{ opt.name }}</div>
                            </div>
                            <div class="c-col-right">
                                <el-tooltip :content="truncateText(`${optValueHandler(opt)}\n`, 100)"
                                    :disabled="!shouldShowTooltip(optValueHandler(opt))" placement="top" effect="dark">
                                    <div class="truncated-text">{{ truncateText(optValueHandler(opt))
                                        }}</div>
                                </el-tooltip>
                            </div>
                        </div>
                    </div>
                </template>

            </div>


        </div>

        <!-- 节点状态块 - 移到节点外部下方 -->
        <div class="status-panel-container">
            <NodeStatusPanel v-if="shouldShowStatusPanel" :node="node" @execute-node="handleExecuteNode" />
        </div>

        <!-- 表格卡片 - 显示在节点右侧 -->
        <div v-if="shouldShowTable && showTableCard" class="table-card"
            :style="{ width: tableCardWidth + 'px', height: tableCardHeight + 'px' }" @wheel.stop @scroll.stop>
            <div class="table-card-header">
                <span>数据表格</span>
                <button class="close-btn" @click="toggleTableCard">×</button>
            </div>
            <div class="table-card-content" @wheel.stop @scroll.stop>
                <ChartsIndex :execution-data="node.executionData?.output" />
            </div>
            <!-- 拖拽调整大小手柄 -->
            <div class="resize-handles">
                <div class="resize-handle resize-right" @mousedown="startResize($event, 'right')"></div>
                <div class="resize-handle resize-bottom" @mousedown="startResize($event, 'bottom')"></div>
                <div class="resize-handle resize-corner" @mousedown="startResize($event, 'right-bottom')"></div>
            </div>
        </div>
    </div>
</template>

<script lang="ts" setup>
// 如果您没有在main.js文件中使用Vue.use(RelationGraph); 就需要使用下面这一行代码来引入relation-graph
// import RelationGraph from 'relation-graph';
import { RGNode } from "relation-graph-vue3";
import { ref, computed, onMounted, onUnmounted, watch } from 'vue';
import { useFlowStore } from '@/stores/flowStore';
import websocket from '@/utils/websocket';
import NodeStatusPanel from './NodeStatusPanel.vue';
import ChartsIndex from './charts/index.vue';
import { Grid } from '@element-plus/icons-vue';

// 扩展 RGNode，添加新属性
interface ExtendedRGNode extends RGNode {
    data?: any;
    executionData?: any;
}
const { node, dataTypeColorMap } = defineProps<{
    node: ExtendedRGNode,
    dataTypeColorMap: any
}>();
const emit = defineEmits(['port-mousedown', 'execute-node']);

const flowStore = useFlowStore();

// 表格卡片相关状态
const showTableCard = ref(false);
const tableCardWidth = ref(600);
const tableCardHeight = ref(600);

// 节点状态相关
const nodeStatus = computed(() => {
    return flowStore.getNodeStatus(node.id);
});

// 判断是否显示状态面板
const shouldShowStatusPanel = computed(() => {
    // 检查是否有executionData
    return (node as any).executionData ||
        (nodeStatus.value);
});

const optValueHandler = (opt: any) => {
    if (['password', 'pwd'].includes(opt.name)) {
        return '******';
    }
    console.log('optValueHandler:', opt);
    if (typeof opt.value === 'object') {
        return JSON.stringify(opt.value);
    }
    return opt.value;
}
// 判断是否显示表格组件
const shouldShowTable = computed(() => {
    const executionData = (node as any).executionData;
    if (!executionData || !executionData.output) {
        return false;
    }

    const output = executionData.output;
    const result = output.view_info &&
        ['table_view', 'relationship_heatmap', 'feature_importance', 'factor_trend_line', 'factor_distribution', 'prediction_line_comparison', 'prediction_scatter_cross', 'loss_curve', 'roc_curve', 'explained_variance_ratio'].includes(output.view_info.type);

    console.log('shouldShowTable check:', {
        nodeId: node.id,
        hasViewInfo: !!output.view_info,
        viewType: output.view_info?.type,
        chartType: output.chart_type,
        result: result
    });

    return result;
});

// 检查端口是否有连线
const isPortConnected = (portName: string, portType: 'input' | 'output') => {
    return flowStore.edges.some(edge => {
        if (portType === 'input') {
            return edge.to === node.id && edge.toPort === portName;
        } else {
            return edge.from === node.id && edge.fromPort === portName;
        }
    });
};

// 获取端口圆点的样式类
const getPortDotClass = (portName: string, portType: 'input' | 'output') => {
    const isConnected = isPortConnected(portName, portType);
    return isConnected ? 'c-dot connected' : 'c-dot disconnected';
};

// 保留nodeStatus用于NodeStatusPanel组件

// WebSocket事件处理
const handleNodeStatusUpdate = (data: any) => {
    if (data.node_id === node.id) {
        flowStore.updateNodeStatus(node.id, data.status, data.result);
    }
};

const handlePortMouseDown = (event: MouseEvent, node: RGNode, port: any, portType: string) => {
    emit('port-mousedown', { event, node, port, portType });
};

const handleExecuteNode = (nodeData: any) => {
    emit('execute-node', nodeData);
};

// 切换表格卡片显示
const toggleTableCard = (event: Event) => {
    event.preventDefault();
    event.stopPropagation();
    showTableCard.value = !showTableCard.value;
};

// 表格卡片拖拽调整大小
const startResize = (event: MouseEvent, direction: string) => {
    event.preventDefault();
    event.stopPropagation();

    const startX = event.clientX;
    const startY = event.clientY;
    const startWidth = tableCardWidth.value;
    const startHeight = tableCardHeight.value;

    const onMouseMove = (e: MouseEvent) => {
        const deltaX = e.clientX - startX;
        const deltaY = e.clientY - startY;

        if (direction === 'right' || direction === 'right-bottom') {
            tableCardWidth.value = Math.max(300, startWidth + deltaX);
        }

        if (direction === 'bottom' || direction === 'right-bottom') {
            tableCardHeight.value = Math.max(200, startHeight + deltaY);
        }
    };

    const onMouseUp = () => {
        document.removeEventListener('mousemove', onMouseMove);
        document.removeEventListener('mouseup', onMouseUp);
    };

    document.addEventListener('mousemove', onMouseMove);
    document.addEventListener('mouseup', onMouseUp);
};

// 组件挂载时订阅WebSocket事件
onMounted(() => {
    websocket.on('node_status_update', handleNodeStatusUpdate);
    websocket.on('node_execution_update', handleNodeStatusUpdate);
});

// 组件卸载时取消订阅
onUnmounted(() => {
    websocket.off('node_status_update', handleNodeStatusUpdate);
    websocket.off('node_execution_update', handleNodeStatusUpdate);
});

// 监听节点状态变化，自动展开错误状态
watch(() => nodeStatus.value?.status, (newStatus) => {
    // 可以在这里添加状态变化的处理逻辑
});

// 文本截断功能
const truncateText = (text: string, maxLength: number = 15) => {
    if (!text || typeof text !== 'string') return text;
    return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
};

// 判断是否需要显示Tooltip
const shouldShowTooltip = (text: string, maxLength: number = 15) => {
    if (!text || typeof text !== 'string') return false;
    return text.length > maxLength;
};


</script>
<style lang="scss" scoped>
.node-container {
    position: relative;
    display: inline-block;
    user-select: none;
    -webkit-user-select: none;
    -moz-user-select: none;
    -ms-user-select: none;
}

.c-model {
    border-radius: 10px;
    overflow: hidden;
    position: relative;
    z-index: 1;
    cursor: move;
    user-select: none;
    -webkit-user-select: none;
    -moz-user-select: none;
    -ms-user-select: none;
    transition: width 0.3s ease;

    .c-dot {
        font-size: 10px;
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        position: relative;

        &.connected {
            // 有连线时显示外圈加内圈，类似radio按钮选中状态
            background-color: transparent;
            border: 2px solid currentColor;

            &::before {
                content: '';
                position: absolute;
                top: 50%;
                left: 50%;
                width: 4px;
                height: 4px;
                border-radius: 50%;
                background-color: currentColor;
                transform: translate(-50%, -50%);
            }
        }

        &.disconnected {
            // 无连线时显示空心圆
            background-color: transparent;
            border: 2px solid currentColor;

            &::before {
                content: '';
                position: absolute;
                top: 50%;
                left: 50%;
                width: 4px;
                height: 4px;
                border-radius: 50%;
                background-color: transparent;
                transform: translate(-50%, -50%);
            }
        }
    }

    .c-model-title {
        background-color: rgba(0, 0, 0, 0.2);
        color: #cccccc;
        line-height: 28px;
        padding: 0 10px;
        text-align: center;
        user-select: none;
        -webkit-user-select: none;
        -moz-user-select: none;
        -ms-user-select: none;
        position: relative;

        .table-icon {
            position: absolute;
            right: 8px;
            top: 50%;
            transform: translateY(-50%);
            cursor: pointer;
            padding: 8px;
            border-radius: 8px;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            color: #d1d5db;
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.08), rgba(255, 255, 255, 0.02));
            border: 1px solid rgba(255, 255, 255, 0.12);
            backdrop-filter: blur(10px);
            display: flex;
            align-items: center;
            justify-content: center;

            &:hover {
                background: linear-gradient(135deg, rgba(59, 130, 246, 0.15), rgba(59, 130, 246, 0.05));
                color: #93c5fd;
                border-color: rgba(59, 130, 246, 0.4);
                transform: translateY(-50%) scale(1.08);
                box-shadow:
                    0 4px 12px rgba(59, 130, 246, 0.25),
                    0 0 0 1px rgba(59, 130, 246, 0.1);
            }

            &.active {
                background: linear-gradient(135deg, rgba(34, 197, 94, 0.2), rgba(34, 197, 94, 0.1));
                color: #4ade80;
                border-color: rgba(34, 197, 94, 0.5);
                box-shadow:
                    0 0 0 2px rgba(34, 197, 94, 0.3),
                    0 4px 12px rgba(34, 197, 94, 0.2);
                transform: translateY(-50%) scale(1.05);
            }

            .el-icon {
                transition: transform 0.2s ease;
            }

            &:hover .el-icon {
                transform: rotate(5deg);
            }

            &.active .el-icon {
                transform: rotate(0deg) scale(1.1);
            }
        }
    }

    .c-col-left {
        width: 50%;
        text-align: left;
        display: flex;
        flex-direction: column;
        align-items: flex-start;
    }

    .c-col-right {
        width: 50%;
        text-align: right;
        display: flex;
        flex-direction: column;
        align-items: flex-end;

        .truncated-text {
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            max-width: 100%;
        }
    }

    .c-model-io {
        display: flex;
        padding-left: 10px;
        padding-right: 10px;
        line-height: 20px;
        position: relative;
        z-index: 9998;

        /* 端口容器额外保护 */
        .c-col-left,
        .c-col-right {
            position: relative !important;
            z-index: 9999 !important;
        }

        /* 输入输出端口区域 */
        .input-port,
        .output-port {
            position: relative !important;
            z-index: 10000 !important;
            display: flex !important;
            align-items: center !important;
            gap: 4px !important;
        }

        /* 输入端口左对齐 */
        .input-port {
            justify-content: flex-start !important;
        }

        /* 输出端口右对齐 */
        .output-port {
            justify-content: flex-end !important;
        }

        .node-port {
            cursor: pointer;
            padding: 2px;
            user-select: none;
            -webkit-user-select: none;
            -moz-user-select: none;
            -ms-user-select: none;
            position: relative;
            z-index: 9999 !important;
        }

        .node-port .c-dot {
            position: relative;
            z-index: 10000 !important;
            pointer-events: auto !important;
        }

        .node-port .c-dot::after {
            content: '';
            position: absolute;
            top: -12px;
            left: -12px;
            right: -12px;
            bottom: -12px;
            z-index: 10001 !important;
            pointer-events: auto !important;
            background: transparent;
        }

        /* 确保端口图标始终在连接线之上 */
        .node-port .el-icon-info {
            position: relative !important;
            z-index: 10002 !important;
            pointer-events: auto !important;
            display: inline-flex !important;
            align-items: center !important;
            justify-content: center !important;
            vertical-align: middle !important;
            padding: 6px;
            border-radius: 50%;
            transition: all 0.2s ease;
            background: rgba(0, 0, 0, 0.1);
        }

        .node-port .el-icon-info:hover {
            transform: scale(1.3) !important;
            box-shadow: 0 0 12px rgba(0, 0, 0, 0.5) !important;
            background-color: rgba(255, 255, 255, 0.95) !important;
            z-index: 10003 !important;
        }
    }

    .c-model-options {
        padding-left: 20px;
        padding-right: 20px;
        padding-bottom: 5px;

        .c-model-opt {
            display: flex;
            background-color: rgba(0, 0, 0, 0.4);
            border-radius: 10px;
            line-height: 20px;
            margin-top: 10px;
            color: #ffffff;
            padding-left: 20px;
            padding-right: 20px;
        }
    }
}

.duration-badge {
    position: absolute;
    top: -8px;
    left: -8px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    font-size: 10px;
    font-weight: 600;
    padding: 2px 6px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
    z-index: 10;
    white-space: nowrap;
    border: 1px solid rgba(255, 255, 255, 0.2);
    backdrop-filter: blur(4px);
    min-width: 20px;
    text-align: center;
}

.exec-num-badge {
    position: absolute;
    top: -8px;
    left: -8px;
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    color: white;
    font-size: 10px;
    font-weight: 600;
    padding: 2px 6px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
    z-index: 10;
    white-space: nowrap;
    border: 1px solid rgba(255, 255, 255, 0.2);
    backdrop-filter: blur(4px);
    min-width: 20px;
    text-align: center;
}

.status-panel-container {
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    margin-top: 12px;
    z-index: 1000;
    pointer-events: auto;
}





// 表格卡片样式
.table-card {
    position: absolute;
    left: 100%;
    top: 0;
    margin-left: 10px;
    background: #1f2937;
    border: 1px solid #374151;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    z-index: 1000;
    min-width: 400px;
    max-width: 800px;
    max-height: 600px;
    overflow: hidden;

    .table-card-header {
        background: rgba(0, 0, 0, 0.2);
        padding: 8px 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        color: #cccccc;
        font-size: 14px;
        border-bottom: 1px solid #374151;

        .close-btn {
            background: none;
            border: none;
            color: #888;
            font-size: 18px;
            cursor: pointer;
            padding: 0;
            width: 20px;
            height: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
            border-radius: 3px;
            transition: all 0.2s ease;

            &:hover {
                background-color: rgba(255, 255, 255, 0.1);
                color: #fff;
            }
        }
    }

    .table-card-content {
        padding: 12px;
        overflow: auto;
        height: calc(100% - 40px); // 减去header高度
    }

    // 悬停时显示拖拽手柄
    &:hover .resize-handle {
        opacity: 1;
    }
}

// 拖拽手柄样式
.resize-handles {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    pointer-events: none;
}

.resize-handle {
    position: absolute;
    pointer-events: auto;
    background: rgba(59, 130, 246, 0.6);
    border: 1px solid #3b82f6;
    border-radius: 2px;
    opacity: 0;
    transition: opacity 0.2s ease;
}

// 拖拽手柄样式
.resize-right {
    top: 50%;
    right: -4px;
    width: 8px;
    height: 20px;
    transform: translateY(-50%);
    cursor: ew-resize;
}

.resize-bottom {
    bottom: -4px;
    left: 50%;
    width: 20px;
    height: 8px;
    transform: translateX(-50%);
    cursor: ns-resize;
}

.resize-corner {
    bottom: -4px;
    right: -4px;
    width: 12px;
    height: 12px;
    cursor: nw-resize;
    border-radius: 50%;
}

// 旋转动画
@keyframes rotate {
    from {
        transform: rotate(0deg);
    }

    to {
        transform: rotate(360deg);
    }
}
</style>
