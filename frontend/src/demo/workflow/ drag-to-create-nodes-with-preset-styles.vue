<template>
    <div>
        <div style="height: calc(100vh)">
            <RelationGraph ref="$graphRef" :options="graphOptions">
                <template #graph-plug>
                    <MyDemoPanel width="300px" left="150px">
                        <div class="c-content">
                            Please drag nodes from the left to the canvas area
                        </div>
                    </MyDemoPanel>
                    <DragToCreateToolbar />
                </template>
            </RelationGraph>
        </div>
    </div>
</template>

<script lang="ts" setup>
import { computed, defineComponent, onMounted, ref } from 'vue';
import RelationGraph, { RGJsonData, RGOptions, RGUserEvent, RelationGraphComponent } from 'relation-graph-vue3';
import DragToCreateToolbar from './drag-to-create-toolbar.vue';
import MyDemoPanel from './RGDemoComponents/MyDemoPanel.vue';
import { RelationGraphInstance } from "relation-graph-vue3";

const graphOptions: RGOptions = {
    debug: false,
    allowSwitchLineShape: true,
    allowSwitchJunctionPoint: true,
    allowShowDownloadButton: true,
    defaultJunctionPoint: 'border'
};

const $graphRef = ref<RelationGraphComponent>(null);
const graphInstance = computed<RelationGraphInstance>(() => $graphRef.value?.getInstance());

onMounted(() => {
    showGraph();
});

const showGraph = () => {
    const __graph_json_data: RGJsonData = {
        nodes: [
            { id: 'fake-root', text: '', opacity: 0 }
        ],
        lines: []
    };

    $graphRef.value.setJsonData(__graph_json_data, (graphInstance) => {
        // Code to be executed after the graph is initialized

    });
};
</script>

<style></style>

<style lang="scss" scoped>
::v-deep(.relation-graph) {
    .my-node-template {
        //transform: translateX(-60px) translateY(-60px) !important;
        cursor: default;
    }
}
</style>
