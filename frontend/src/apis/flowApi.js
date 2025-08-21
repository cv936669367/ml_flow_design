import request, { upload } from '@/utils/request';

// 流程相关API
export const flowApi = {
  // 保存流程
  saveFlow(flowName, flowData, description = '') {
    return request({
      method: 'POST',
      url: '/api/flows/save',
      data: {
        flow_name: flowName,
        flow_data: flowData,
        description
      }
    });
  },

  // 加载流程
  loadFlow(flowId) {
    return request({
      method: 'GET',
      url: `/api/flows/load/${flowId}`
    });
  },

  // 执行完整流程
  executeFlow(flowData, executionMode = 'sequential') {
    return request({
      method: 'POST',
      url: '/api/flows/execute',
      data: {
        flow_data: flowData,
        execution_mode: executionMode
      }
    });
  },

  // 验证流程
  validateFlow(flowData) {
    return request({
      method: 'POST',
      url: '/api/flows/validate',
      data: {
        flow_data: flowData
      }
    });
  },

  // 执行单个节点
  executeNode(nodeData, inputData = {}) {
    return request({
      method: 'POST',
      url: '/api/flows/execute/node',
      data: {
        node_data: nodeData,
        input_data: inputData
      }
    });
  },

  // 获取执行状态
  getExecutionStatus(executionId) {
    return request({
      method: 'GET',
      url: `/api/flows/execution/status/${executionId}`
    });
  },

  // 停止执行
  stopExecution(executionId) {
    return request({
      method: 'POST',
      url: `/api/flows/execution/stop/${executionId}`
    });
  },

  // 获取执行历史
  getExecutionHistory(flowId, limit = 10) {
    return request({
      method: 'GET',
      url: `/api/flows/execution/history/${flowId}`,
      params: { limit }
    });
  },

  // 列出所有流程
  listFlows() {
    return request({
      method: 'GET',
      url: '/api/flows/list'
    });
  },

  // 删除流程
  deleteFlow(flowId) {
    return request({
      method: 'DELETE',
      url: `/api/flows/delete/${flowId}`
    });
  },

  // 复制流程
  duplicateFlow(flowId, newName) {
    return request({
      method: 'POST',
      url: `/api/flows/duplicate/${flowId}`,
      data: {
        new_name: newName
      }
    });
  },

  // 导出流程
  exportFlow(flowId, format = 'json') {
    return request({
      method: 'GET',
      url: `/api/flows/export/${flowId}`,
      params: { format },
      responseType: 'blob' // 用于文件下载
    });
  },

  // 导入流程
  importFlow(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    return upload('/flows/import', formData);
  },

  // 获取流程统计信息
  getFlowStats(flowId) {
    return request({
      method: 'GET',
      url: `/api/flows/stats/${flowId}`
    });
  },

  // 更新流程元数据
  updateFlowMetadata(flowId, metadata) {
    return request({
      method: 'PUT',
      url: `/api/flows/metadata/${flowId}`,
      data: metadata
    });
  }
};

export default flowApi;