<template>
    <div class="node-container">
        <!-- Duration显示块 - 左上角 -->
        <div v-if="node.executionData?.duration" class="duration-badge">
            {{ node.executionData.duration }}
        </div>

        <div class="c-model" :style="{ backgroundColor: node.color || '#1f2937' }">
            <div class="c-model-title">
                {{ node.text }}
            </div>
            <div class="c-model-io">
                <div class="c-col-left">
                    <template v-for="input of node.data.input" :key="input.name">
                        <div :id="`I_${node.id}-${input.name}`" class="node-port input-port" :data-node="node.id"
                            :data-port="input.name" :data-port-type="input.type">
                            <i class="el-icon-info" :class="getPortDotClass(input.name, 'input')"
                                @mousedown="handlePortMouseDown($event, node, input, 'input')"
                                :style="{ color: dataTypeColorMap[input.type] || dataTypeColorMap.default }" />
                            {{ input.name }}:{{ input.typeName }}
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
                                <el-tooltip :content="truncateText(`${opt.value}\n`, 100)"
                                    :disabled="!shouldShowTooltip(opt.value)" placement="top" effect="dark">
                                    <div class="truncated-text">{{ truncateText(opt.value) }}</div>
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

const { node, dataTypeColorMap } = defineProps<{
    node: RGNode,
    dataTypeColorMap: any
}>();
const emit = defineEmits(['port-mousedown', 'execute-node']);

const flowStore = useFlowStore();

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
    min-width: 350px;
    border-radius: 10px;
    overflow: hidden;
    position: relative;
    z-index: 1;
    cursor: move;
    user-select: none;
    -webkit-user-select: none;
    -moz-user-select: none;
    -ms-user-select: none;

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
    }

    .c-col-left {
        width: 50%;
        text-align: left;
    }

    .c-col-right {
        width: 50%;
        text-align: right;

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

        .node-port {
            cursor: pointer;
            padding: 2px;
            user-select: none;
            -webkit-user-select: none;
            -moz-user-select: none;
            -ms-user-select: none;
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

.status-panel-container {
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    margin-top: 12px;
    z-index: 1000;
    pointer-events: auto;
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
