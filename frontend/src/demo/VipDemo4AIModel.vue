<template>
    <div class="c-model-container">
        <div class="c-model">
            <div class="c-model-title">{{ node.text }}</div>
            <div class="c-model-io">
                <div class="c-col-left">
                    <template v-for="input of node.data.input" :key="input.name">
                        <div :id="`I_${node.id}-${input.name}`">
                            <i class="el-icon-info c-dot" :style="{ color: dataTypeColorMap[input.type] }" />
                            {{ input.name }}
                        </div>
                    </template>
                </div>
                <div class="c-col-right">
                    <template v-for="output of node.data.output" :key="output.name">
                        <div :id="`O_${node.id}-${output.name}`">
                            {{ output.name }}
                            <i class="el-icon-info c-dot" :style="{ color: dataTypeColorMap[output.type] }" />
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
                        <div v-else-if="opt.name === '_image'" class="c-model-opt" style="padding: 0px;overflow: hidden;">
                            <img :src="opt.value" style="width:100%;user-select: none;-webkit-user-drag: none;">
                        </div>
                        <div v-else class="c-model-opt">
                            <div class="c-col-left">
                                <div> {{ opt.name }}</div>
                            </div>
                            <div class="c-col-right">
                                <div>{{ opt.value }}</div>
                            </div>
                        </div>
                    </div>
                </template>
            </div>
        </div>
        
        <!-- 节点状态面板 -->
        <div class="c-status-panel">
            <NodeStatusPanel 
                :node="flowStoreNode" 
                :disabled="disabled"
                @execute-node="handleExecuteNode"
            />
        </div>
    </div>
</template>

<script lang="ts" setup>
// 如果您没有在main.js文件中使用Vue.use(RelationGraph); 就需要使用下面这一行代码来引入relation-graph
// import RelationGraph from 'relation-graph';
import { computed } from 'vue';
import { RGNode } from "relation-graph-vue3";
import { useFlowStore } from '@/stores/flowStore';
import NodeStatusPanel from '@/components/NodeStatusPanel.vue';

const { node, dataTypeColorMap, disabled } = defineProps<{
    node: RGNode,
    dataTypeColorMap: any,
    disabled?: boolean
}>();

const emit = defineEmits(['execute-node']);

// Store
const flowStore = useFlowStore();

// 获取对应的flowStore节点数据
const flowStoreNode = computed(() => {
    return flowStore.nodes.find(n => n.id === node.id);
});

// 处理执行节点事件
const handleExecuteNode = (nodeData) => {
    emit('execute-node', nodeData);
};
</script>
<style lang="scss" scoped>
.c-model-container {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.c-model {
    min-width: 350px;
    border-radius: 10px;
    overflow: hidden;

    .c-dot {
        color: #2cbb03;
        font-size: 10px;
    }

    .c-model-title {
        background-color: rgba(0, 0, 0, 0.2);
        color: #cccccc;
        line-height: 28px;
    }

    .c-col-left {
        width: 50%;
        text-align: left;
    }

    .c-col-right {
        width: 50%;
        text-align: right;
    }

    .c-model-io {
        display: flex;
        padding-left: 10px;
        padding-right: 10px;
        line-height: 20px;

        .c-col-left {}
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

.c-status-panel {
    min-width: 350px;
}
</style>
