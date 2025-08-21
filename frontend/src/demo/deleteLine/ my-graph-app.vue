<template>
    <div>
        <div v-loading="loading" style="height: calc(100vh)" element-loading-text="Checking your login status...">
            <RelationGraph ref="graphRef" :options="graphOptions" :on-contextmenu="onContextmenu">
                <template #tool-bar>
                    <VipMyGraphToolBar :on-save="saveGraph" />
                </template>
                <template #graph-plug>
                    <div v-if="isShowNodeTipsPanel"
                        :style="{ left: nodeMenuPanelPosition.x + 'px', top: nodeMenuPanelPosition.y + 'px' }"
                        class="c-right-menu-panel">
                        <div class="c-object-info">
                            <div>Current right-click event information:</div>
                            <div>Type: {{ currentObjectType }}</div>
                            <div v-if="currentObjectType === 'link'">{{ currentObject.fromNode.text }} -> {{
                                currentObject.toNode.text }}</div>
                            <div v-if="currentObjectType === 'node'">ID: {{ currentObject.id }}</div>
                            <div v-if="currentObjectType === 'node'">Text: {{ currentObject.text }}</div>
                            <div>You can perform the following operations on this object:</div>
                        </div>
                        <div v-if="currentObjectType === 'canvas'" class="c-node-menu-item" @click="addNode">Add Node
                        </div>
                        <div v-if="currentObjectType === 'node'" class="c-node-menu-item" @click="deleteNode">Delete Node
                        </div>
                        <div v-if="currentObjectType === 'node'" class="c-node-menu-item" @click="createLineFromNode">Add
                            Link</div>
                        <div v-if="currentObjectType === 'link'" class="c-node-menu-item" @click="deleteLink">Delete Link
                        </div>
                    </div>
                </template>
            </RelationGraph>
        </div>
    </div>
</template>

<script lang="ts" setup>
import { ref, onMounted, computed } from 'vue';
import RelationGraph from 'relation-graph-vue3';
import VipMyGraphToolBar from './VipMyGraphToolBar.vue';
import type { RGOptions, RGNode, RGLine, RGLink, RGUserEvent, RGJsonData, RelationGraphComponent } from 'relation-graph-vue3';
import { ElMessage, ElNotification } from 'element-plus';

const staticJsonData: RGJsonData = {
    rootId: '2',
    nodes: [
        { id: '1', text: 'Node-1' },
        { id: '2', text: 'Node-2' },
        { id: '3', text: 'Node-3' },
        { id: '4', text: 'Node-4' },
        { id: '6', text: 'Node-6' },
        { id: '7', text: 'Node-7' },
        { id: '8', text: 'Node-8' },
        { id: '9', text: 'Node-9' },
        { id: '71', text: 'Node-71' },
        { id: '72', text: 'Node-72' },
        { id: '73', text: 'Node-73' },
        { id: '81', text: 'Node-81' },
        { id: '82', text: 'Node-82' },
        { id: '83', text: 'Node-83' },
        { id: '84', text: 'Node-84' },
        { id: '85', text: 'Node-85' },
        { id: '91', text: 'Node-91' },
        { id: '92', text: 'Node-82' },
        { id: '5', text: 'Node-5' }
    ],
    lines: [
        { from: '7', to: '71', text: 'Investment' },
        { from: '7', to: '72', text: 'Investment' },
        { from: '7', to: '73', text: 'Investment' },
        { from: '8', to: '81', text: 'Investment' },
        { from: '8', to: '82', text: 'Investment' },
        { from: '8', to: '83', text: 'Investment' },
        { from: '8', to: '84', text: 'Investment' },
        { from: '8', to: '85', text: 'Investment' },
        { from: '9', to: '91', text: 'Investment' },
        { from: '9', to: '92', text: 'Investment' },
        { from: '1', to: '2', text: 'Investment' },
        { from: '3', to: '1', text: 'Executive' },
        { from: '4', to: '2', text: 'Executive' },
        { from: '6', to: '2', text: 'Executive' },
        { from: '7', to: '2', text: 'Executive' },
        { from: '8', to: '2', text: 'Executive' },
        { from: '9', to: '2', text: 'Executive' },
        { from: '1', to: '5', text: 'Investment' }
    ]
};

const graphOptions: RGOptions = {
    disableDragLine: false,
    allowSwitchLineShape: true,
    allowSwitchJunctionPoint: true,
    allowShowDownloadButton: true,
    defaultJunctionPoint: 'border',
    layout: {
        layoutName: 'center'
    }
};
const graphOptionsForUserGraph: RGOptions = {
    debug: false,
    disableDragLine: false,
    allowSwitchLineShape: true,
    allowSwitchJunctionPoint: true,
    allowShowDownloadButton: true,
    defaultJunctionPoint: 'border',
    defaultExpandHolderPosition: 'right',
    layout: {
        layoutName: 'fixed'
    }
};
const graphRef = ref<RelationGraphComponent | null>(null);
const isShowNodeTipsPanel = ref(false);
const nodeMenuPanelPosition = ref({ x: 0, y: 0 });
const currentObjectType = ref(null);
const currentObject = ref('');
const newNodeIdIndex = ref(1);
const newLineIdIndex = ref(1);
const loading = ref(true);
const savingToServer = ref(false);
const docId = ref('');

const userInfo = ref();
const userNickName = computed(() => {
    if (!userInfo.value) return '';
    const name = userInfo.value.account || '';
    return name;
});

const showGraph = async () => {
    await ElNotification({
        title: 'Tip:',
        message: 'This is an example that allows you to modify and save the graph, and restore the saved state when opened again.',
        type: 'success',
        duration: 20000

    });
    if (!userInfo.value) {
        await ElNotification({
            title: 'This example requires you to log in',
            message: 'This example requires you to log in to demonstrate saving and restore the state when opened again.',
            type: 'success',
            duration: 20000

        });
        await showDataOnGraph(staticJsonData);
    } else {
        docId.value = userInfo.value.userId + '-my-demo';
        await loadUserGraphData(docId.value);
    }
};

const loadUserGraphData = async (docId) => {
    const userGraphJsonDataFromCloud = await loadGraphDataFromCloudByDocId(docId);
    if (!userGraphJsonDataFromCloud) {
        await ElNotification({
            title: 'You are opening the graph for the first time',
            message: 'You have not saved this graph before, so the default data is displayed and the data will be assigned positions by the layouter.',
            type: 'success',
            duration: 20000

        });
        await showDataOnGraph(staticJsonData);
    } else {
        await ElNotification({
            title: 'Display the saved graph state',
            message: 'You have saved this graph before, and now restore the data state you saved before.',
            type: 'success',
            duration: 20000

        });
        const graphInstance = graphRef.value.getInstance();
        await graphInstance.setOptions(graphOptionsForUserGraph);
        await showDataOnGraph(userGraphJsonDataFromCloud);
        await graphInstance.moveToCenter();
        await graphInstance.zoomToFit();
    }
};

const loadGraphDataFromCloudByDocId = async (docId) => {
    const response = await postJson('/my-graph/get-graph', { docId, ignoreErrors: true });
    if (response.data) {
        const graphInfo = response.data;
        const { docContent } = graphInfo;
        console.log('graphInfo:', graphInfo);
        const graphJsonData = JSON.parse(docContent);
        console.log('graphJsonData.jsonData:', graphJsonData.jsonData);
        console.log('graphJsonData.options:', graphJsonData.options);
        return graphJsonData.jsonData;
    } else {
        return null;
    }
};

const showDataOnGraph = async (jsonData) => {
    const graphInstance = graphRef.value.getInstance();
    await graphInstance.setJsonData(jsonData, async (graphInstance) => {
        // Code to be executed after the graph is initialized.
    });
};

const saveGraph = async () => {
    if (!userNickName.value) {
        await ElNotification({
            title: 'Please log in first',
            message: 'This example requires you to log in to demonstrate saving and restore the state when opened again.',
            type: 'success',
            duration: 20000

        });
        return;
    }
    if (savingToServer.value) {
        return;
    }
    savingToServer.value = true;
    setTimeout(() => {
        savingToServer.value = false;
    }, 15000);
    const graphInstance = graphRef.value.getInstance();
    const jsonData = graphInstance.getGraphJsonData();
    const saveResult = await postJson('/my-graph/save-graph', {
        docId: docId.value,
        name: 'My demo graph',
        docContent: JSON.stringify({
            options: undefined,
            jsonData: jsonData

        })
    });
    savingToServer.value = false;
    const data = saveResult.data;
    console.log('saveResult:', data);
    if (!data.updated) {
        ElMessage({ type: 'info', message: data.message });
        return;
    }
    await ElNotification({
        title: 'Document saved successfully!',
        message: 'You can try refreshing the page to access this graph again, and it will restore the data state you saved.',
        type: 'success',
        duration: 20000

    });
};

const onContextmenu = ($event, objectType, object) => {
    const graphInstance = graphRef.value.getInstance();
    currentObjectType.value = objectType;
    currentObject.value = object;
    const _base_position = graphInstance.getBoundingClientRect();
    console.log('showNodeMenus:', $event, _base_position);
    isShowNodeTipsPanel.value = true;
    nodeMenuPanelPosition.value.x = $event.clientX - _base_position.x + 10;
    nodeMenuPanelPosition.value.y = $event.clientY - _base_position.y + 10;
    const hideContentMenu = () => {
        isShowNodeTipsPanel.value = false;
        document.body.removeEventListener('click', hideContentMenu);
    };
    document.body.addEventListener('click', hideContentMenu);
};

const addNode = ($event) => {
    const graphInstance = graphRef.value.getInstance();
    const _base_position = graphInstance.getBoundingClientRect();
    const canvasCoordinate = graphInstance.getCanvasCoordinateByClientCoordinate({
        x: nodeMenuPanelPosition.value.x - 10 + _base_position.x,
        y: nodeMenuPanelPosition.value.y - 10 + _base_position.y

    });
    const newId = newNodeIdIndex.value++;
    graphInstance.addNodes([{
        id: 'addFromCanvas-' + newId,
        text: 'New-' + newId,
        color: '#5da0f8',
        x: canvasCoordinate.x,
        y: canvasCoordinate.y

    }]);
};

const deleteNode = ($event) => {
    const graphInstance = graphRef.value.getInstance();
    graphInstance.removeNodeById(currentObject.value.id);
};

const deleteLink = ($event) => {
    const graphInstance = graphRef.value.getInstance();
    graphInstance.removeLinkById(currentObject.value.seeks_id);
};

const createLineFromNode = (e) => {
    const graphInstance = graphRef.value.getInstance();
    graphInstance.startCreatingLinePlot(e, {
        template: {
            lineWidth: 3,
            color: '#e85f84',
            text: 'New Link'
        },
        fromNode: currentObject.value,
        onCreateLine: (from, to) => {
            console.log('New Link:', from, to);
            if (to.id) {
                const newLineId = newLineIdIndex.value++;
                graphInstance.addLines([{
                    from: from.id,
                    to: to.id,
                    lineWidth: 3,
                    color: '#e85f84',
                    text: 'New Link' + newLineId

                }]);
            }
        }
    });
};
const postJson = async (url: string, data: any) => {
    return new Promise((resolve, reject) => {
        window.top!.postMessage({
            action: 'postJson',
            url,
            data
        }, targetOrigin);
        returnPostJsonCallback = (data: any) => {
            resolve(data);
        };
    });
    // return await window.top.SeeksHttp.postJson(url, data);
};
let returnPostJsonCallback: (data: any) => void;
const messageReceiver = async (event) => {
    console.log('Vue3:event.data:', event.origin, event.data);
    // 检查消息来源是否是期望的 origin
    const { action, data } = event.data;
    if (action === 'returnPostJson') {
        returnPostJsonCallback(data);
    } else if (action === 'setUserInfo') {
        userInfo.value = data;
        loading.value = false;
        showGraph();
    }
};
onMounted(() => {
    window.addEventListener('message', messageReceiver);
    // 获取当前用户信息
    setTimeout(() => {
        window.top!.postMessage({
            action: 'getUserInfo'
        }, targetOrigin);
    }, 2000);
});
const targetOrigin = process.env.NODE_ENV === 'production' ? window.origin : 'http://localhost:8001';
</script>

<style></style>

<style scoped>
.c-node-menu-item {
    line-height: 30px;
    padding-left: 10px;
    cursor: pointer;
    color: #444444;
    font-size: 14px;
    border-top: #efefef solid 1px;
}

.c-node-menu-item:hover {
    background-color: rgba(66, 187, 66, 0.2);
}

.c-object-info {
    line-height: 18px;
    padding-left: 10px;
    color: #888888;
    font-size: 12px;
}

.c-right-menu-panel {
    z-index: 999;
    padding: 10px;
    background-color: #ffffff;
    border: #eeeeee solid 1px;
    box-shadow: 0px 0px 8px #cccccc;
    position: absolute;
    border-radius: 10px;
    width: 200px;
}
</style>
