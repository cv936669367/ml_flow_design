<template>
    <div class="my-toolbar">
        <div class="my-dragable-items">
            <div class="my-title">Nodes:</div>
            <template v-for="template in nodeTemplates" :key="template.text">
                <div class="my-mode-item my-mode-item-node" :class="[
                    (options.creatingNodePlot ? 'my-mode-item-on' : ''),
                    'my-node-shape-' + template.nodeShape
                ]" :style="{
            color: template.fontColor,
            backgroundColor: template.color,
            borderWidth: template.borderWidth + 'px',
            borderColor: template.borderColor,
            borderStyle: 'solid'
        }" @mousedown="startAddNode(template, $event)">
                    <div>
                        <div><i class="el-icon-files" /></div>
                        <div class="c-mb-text" :style="{ color: template.fontColor }">
                            {{ template.text }}
                        </div>
                    </div>
                </div>
            </template>
            <div class="my-title">Lines:<br>(Click to create)</div>
            <template v-for="lineTemplate in lineTemplates" :key="lineTemplate.text">
                <div class="my-mode-item my-line" :class="{ 'my-mode-item-on': options.creatingLinePlot }"
                    @click="startAddLine(lineTemplate, $event)">
                    <div :style="{ color: lineTemplate.color }">
                        <div :style="{
                            backgroundColor: lineTemplate.color,
                            height: lineTemplate.lineWidth + 'px'
                        }" />
                        <div class="c-mb-text" :style="{ marginTop: '10px', color: lineTemplate.color }">
                            {{ lineTemplate.text }}
                        </div>
                    </div>
                </div>
            </template>
        </div>
    </div>
</template>

<script setup lang="ts">
import { ref, reactive, inject, onMounted, computed } from 'vue';
import { graphKey } from 'relation-graph-vue3';
import { ElNotification } from 'element-plus'; // Assume types are defined in './types'

const graph = inject(graphKey);
const options = computed(() => {
    return graph && graph.options;
});
const graphInstance = computed(() => {
    return graph && graph.instance;
});

const nodeTemplates = ref([
    {
        text: 'Node 1',
        color: '#5b05f19c',
        borderWidth: 1,
        borderColor: 'rgba(91,5,241,.3)',
        fontColor: '#ffffff',
        nodeShape: 1,
        width: 120,
        height: 80
    },
    {
        text: 'Node 2',
        color: '#5fa903c9',
        borderWidth: 1,
        borderColor: 'rgba(95,169,3,.3)',
        fontColor: '#ffffff',
        nodeShape: 1,
        width: 90,
        height: 30
    },
    {
        text: 'Node 3',
        color: '#5da0f8',
        borderWidth: 1,
        borderColor: '#000000',
        fontColor: '#ffffff',
        nodeShape: 1,
        width: 80,
        height: 80
    },
    {
        text: 'Node 4',
        color: 'rgba(214,103,239,0.59)',
        borderWidth: 1,
        borderColor: 'rgba(214,103,239,1)',
        fontColor: 'rgb(105,20,124)',
        nodeShape: 0,
        width: 80,
        height: 80
    },
    {
        text: 'Node 5',
        color: '#af7802cc',
        borderWidth: 1,
        borderColor: 'rgba(175,120,2,.3)',
        fontColor: '#ffffff',
        nodeShape: 0,
        width: 50,
        height: 50
    },
    {
        text: 'Node 6',
        color: '#4f1e1ecc',
        borderWidth: 1,
        borderColor: 'rgba(79,30,30,.3)',
        fontColor: '#ffffff',
        nodeShape: 0,
        width: 180,
        height: 180
    }
]);

const lineTemplates = ref([
    {
        lineWidth: 3,
        color: '#8080ff',
        text: 'Line 1'
    },
    {
        lineWidth: 3,
        color: '#5fa903c9',
        text: 'Line 2'
    },
    {
        lineWidth: 3,
        color: '#af7802cc',
        text: 'Line 3'
    },
    {
        lineWidth: 3,
        color: '#5da0f8',
        text: 'Line 4'
    }
]);

const startAddNode = (tempNode: NodeTemplate, e: MouseEvent) => {
    graphInstance.value.startCreatingNodePlot(e, {
        templateText: tempNode.text,
        templateNode: JSON.parse(JSON.stringify(tempNode)),
        onCreateNode: (x, y) => {
            const nodeSize = { width: (tempNode.width || 96), height: (tempNode.height || 96) };
            console.log('new node：', x, y, nodeSize.width, nodeSize.height);
            const newId = graphInstance.value.generateNewUUID();
            graphInstance.value.addNodes([Object.assign({}, tempNode, {
                id: 'newNode-' + newId,
                text: 'New node' + newId,
                x: x - (nodeSize.width / 2),
                y: y - (nodeSize.height / 2)
            })]);
        }
    });
};

const startAddLine = (template: LineTemplate, e: MouseEvent) => {
    if (!graphInstance.value.getNodes().some(node => node.opacity > 0)) {
        return ElNotification({ type: 'error', message: '请先创建节点！' });
    }
    ElNotification({ type: 'success', message: '点击节点开始创建线条！' });
    graphInstance.value.startCreatingLinePlot(e, {
        template: JSON.parse(JSON.stringify(template)),
        onCreateLine: (from, to, finalTemplate) => {
            console.log('new line：', from, to);
            if (to.id) { // 创建的连线的起点一定是节点，但终点可以是空白处，终点没有选择成节点时to不是一个节点，to.id不会有值，这里做了判断，只处理to为节点的情况
                const newLineId = graphInstance.value.generateNewUUID();
                graphInstance.value.addLines([Object.assign({}, finalTemplate, {
                    from: from.id,
                    to: to.id,
                    text: 'New line' + newLineId
                })]);
            }
        }
    });
};
</script>

<style lang="scss" scoped>
.my-toolbar {
    position: absolute;
    z-index: 900;
    top: 10px;
    left: 10px;
    padding: 10px;
    width: 80px;
    height: calc(100% - 40px);
    background-color: rgba(248, 166, 8, 0.5);
    border: #b67903 solid 1px;
    box-shadow: 0 3px 9px rgba(0, 21, 41, .08);
    border-radius: 5px;
    user-select: none;

    .my-title {
        text-align: center;
        font-size: 12px;
        color: #835703;
    }

    .my-dragable-items {
        display: flex;
        justify-content: center;
        place-items: center;
        gap: 10px;
        flex-wrap: wrap;
    }

    .rg-icon {
        width: 16px;
        height: 16px;
        vertical-align: -3px;
        fill: currentColor;
        overflow: hidden;
    }

    .my-mode-item {
        height: 70px;
        width: 70px;
        padding-top: 5px;
        background-color: #ffffff;
        opacity: 1;
        text-align: center;
        cursor: pointer;
        color: #2E74B5;
        font-size: 18px;
        box-sizing: border-box;
        position: relative;
        border-radius: 5px;
        display: flex;
        justify-content: center;
        place-items: center;

        .c-mb-text {
            font-size: 12px;
            line-height: 12px;
            color: #2E74B5;
        }
    }

    .my-line {
        height: 40px;
    }

    .my-mode-item-node {
        cursor: move;
    }

    .my-node-shape-0 {
        border-radius: 50%;
    }

    .my-mode-item-on {
        background-color: #2E74B5;
        border-top: #2E4E8F solid 1px;
        color: #ffffff;
        box-shadow: 0 0 0 8px rgba(255, 255, 255, 0.5);

        .c-mb-text {
            font-size: 12px;
            line-height: 12px;
            color: #ffffff;
        }
    }

    .my-mode-item:hover .c-mb-text,
    .c-mb-button-on .c-mb-text {
        color: #ffffff;
    }
}
</style>
<style scoped></style>
