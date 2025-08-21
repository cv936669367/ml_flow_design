<template>
    <div
        style="position: absolute;z-index: 30;top:10px;left: 40px; padding:10px;width:350px;height:50px;background-color: #ffffff;border:#efefef solid 1px;box-shadow: 0 3px 9px rgba(0,21,41,.08);border-radius: 10px;">
        <div>
            <div class="c-mb-button" @click="onSave">
                <CircumIcon size="20px" name="cloud_on" />
                <span class="c-mb-text">Save</span>
            </div>
            <div class="c-mb-button" style="line-height:40px;font-size: 12px;text-align: center;" @click="zoomToFit">
                {{ options.canvasZoom }}%
            </div>
            <div class="c-mb-button c-mb-button-c" :class="{ 'c-mb-button-on': options.creatingNodePlot }"
                style="width: 50px;" @click="startAddNode">
                <CircumIcon size="20px" name="circle_plus" />
                <span class="c-mb-text">Node</span>
            </div>
            <div class="c-mb-button c-mb-button-c" :class="{ 'c-mb-button-on': options.creatingLinePlot }"
                style="width: 50px;" @click="startAddLine">
                <CircumIcon size="20px" name="route" />
                <span class="c-mb-text">Line</span>
            </div>
            <div class="c-mb-button" @click="zoomToFit">
                <CircumIcon size="20px" name="maximize_2" />
                <span class="c-mb-text">Fit</span>
            </div>
            <div class="c-mb-button" @click="refresh">
                <CircumIcon size="20px" name="undo" />
                <span class="c-mb-text">Refresh</span>
            </div>
        </div>
    </div>
</template>

<script lang="ts" setup>
import { computed, inject, onMounted, ref } from 'vue';
import type { RGNode, RGLine, RGUserEvent, RGOptions, RGJsonData, RelationGraphComponent } from 'relation-graph-vue3';
import { graphKey } from "relation-graph-vue3";
import CircumIcon from "@klarr-agency/circum-icons-vue"; // Vue
import { ElMessage } from "element-plus";
const graph = inject(graphKey);
const options = computed(() => {
    return graph && graph.options;
});
const graphInstance = computed(() => {
    return graph && graph.instance;
});
const height = ref(275);
const newNodeIdIndex = ref(1);
const newLineIdIndex = ref(1);

onMounted(() => {
    if (options.value?.layouts.length > 1) {
        height.value -= 40;
    }
});

const about = () => {
    alert('Welcome to Apple Products !');
};

const refresh = () => {
    graphInstance.value?.refresh();
};

const switchLayout = (layoutConfig) => {
    graphInstance.value?.switchLayout(layoutConfig, options.value);
    refresh();
};

const toggleAutoLayout = () => {
    graphInstance.value?.toggleAutoLayout();
};

const downloadAsFile = (format) => {
    alert('download as :' + format);
};

const zoomToFit = async () => {
    await graphInstance.value?.setZoom(100);
    await graphInstance.value?.moveToCenter();
    await graphInstance.value?.zoomToFit();
};

const startAddNode = (e) => {
    graphInstance.value?.startCreatingNodePlot(e, {
        templateText: 'Node',
        templateStyleClass: 'my-node-template',
        onCreateNode: (x, y) => {
            console.log('New node:', x, y);
            const newId = newNodeIdIndex.value++;
            graphInstance.value?.addNodes([{
                id: 'newNode-' + newId,
                text: 'New Node ' + newId,
                color: '#5da0f8',
                x: x,
                y: y

            }]);
        }
    });
};

const startAddLine = (e) => {
    ElMessage({ type: 'success', message: 'Click any node to start creating a line!', duration: 8000 });
    graphInstance.value?.startCreatingLinePlot(e, {
        template: {
            lineWidth: 3,
            color: '#8080ff',
            text: 'New Line'
        },
        onCreateLine: (from, to) => {
            console.log('New line:', from, to);
            if (to.id) {
                const newLineId = newLineIdIndex.value++;
                graphInstance.value?.addLines([{
                    from: from.id,
                    to: to.id,
                    lineWidth: 3,
                    color: '#8080ff',
                    text: 'New Line ' + newLineId

                }]);
            }
        }
    });
};
</script>

<style scoped>
@keyframes rotate {
    0% {
        transform: rotate(0deg);
    }

    100% {
        transform: rotate(1440deg);
    }
}

.rg-icon {
    width: 16px;
    height: 16px;
    vertical-align: -3px;
    fill: currentColor;
    overflow: hidden;
}

.c-mb-button {
    height: 50px;
    width: 50px;
    padding-top: 5px;
    background-color: #ffffff;
    opacity: 1;
    text-align: center;
    cursor: pointer;
    color: #999999;
    font-size: 18px;
    float: left;
    box-sizing: border-box;
    position: relative;
    border-radius: 5px;
}

.c-mb-button .c-mb-text {
    display: inline-block;
    height: 14px;
    width: 42px;
    font-size: 12px;
    line-height: 12px;
    margin-top: 24px;
    margin-left: -28px;
    position: absolute;
    color: #262626;
}

@media screen and (min-width: 500px) and (min-height: 500px) {
    .c-mb-button:hover {
        background-color: #00bb00;
        border-top: #00bb00 solid 1px;
        color: #ffffff;
    }

    .c-mb-button:hover .c-mb-text,
    .c-mb-button-on .c-mb-text {
        color: #ffffff;
    }
}

.c-mb-button-on {
    background-color: #2E74B5;
    border-top: #2E4E8F solid 1px;
    color: #ffffff;
}

.c-loading-icon {
    animation: turn 1s linear infinite;
}

@keyframes turn {
    0% {
        -webkit-transform: rotate(0deg);
    }

    25% {
        -webkit-transform: rotate(90deg);
    }

    50% {
        -webkit-transform: rotate(180deg);
    }

    75% {
        -webkit-transform: rotate(270deg);
    }

    100% {
        -webkit-transform: rotate(360deg);
    }
}
</style>
<style>
.my-node-template {
    background-color: #8080ff !important;
    color: #ffffff !important;
}
</style>
