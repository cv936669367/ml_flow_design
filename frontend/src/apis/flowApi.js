import request, { upload } from "@/utils/request";

// 流程相关API
export const flowApi = {
  // ========== 流程实例管理 ==========
  // 创建流程实例
  createFlowInstance(name, description = "", flowData = null) {
    return request({
      method: "POST",
      url: "/api/flow-instances",
      data: {
        name,
        description,
        flow_data: flowData,
      },
    });
  },

  // 获取流程实例列表
  getFlowInstances(page = 1, pageSize = 10) {
    return request({
      method: "GET",
      url: "/api/flow-instances",
      params: { page, page_size: pageSize },
    });
  },

  // 获取流程实例详情
  getFlowInstance(instanceId) {
    return request({
      method: "GET",
      url: `/api/flow-instances/${instanceId}`,
    });
  },

  // 更新流程实例
  updateFlowInstance(instanceId, data) {
    return request({
      method: "PUT",
      url: `/api/flow-instances/${instanceId}`,
      data,
    });
  },

  // 删除流程实例
  deleteFlowInstance(instanceId) {
    return request({
      method: "DELETE",
      url: `/api/flow-instances/${instanceId}`,
    });
  },

  // 复制流程实例
  duplicateFlowInstance(instanceId, newName) {
    return request({
      method: "POST",
      url: `/api/flow-instances/${instanceId}/duplicate`,
      data: { name: newName },
    });
  },

  // ========== 流程执行 ==========
  // 执行流程实例
  executeFlowInstance(instanceId, executionMode = "sequential") {
    return request({
      method: "POST",
      url: `/api/flow-instances/${instanceId}/execute`,
      data: { execution_mode: executionMode },
    });
  },

  // 执行单个节点
  executeNode(instanceId, nodeId, inputData = {}) {
    return request({
      method: "POST",
      url: `/api/flow-executions/start`,
      data: {
        instanceId,
        variables: {},
        execution_mode: 'single_node',
        node_id: nodeId,
      },
    });
  },

  // 获取执行状态
  getExecutionStatus(executionId) {
    return request({
      method: "GET",
      url: `/api/flow-executions/${executionId}/status`,
    });
  },

  // 停止执行
  stopExecution(executionId) {
    return request({
      method: "POST",
      url: `/api/flow-executions/${executionId}/stop`,
    });
  },

  // 获取执行历史
  getExecutionHistory(instanceId, limit = 10) {
    return request({
      method: "GET",
      url: `/api/flow-instances/${instanceId}/executions`,
      params: { limit },
    });
  },

  // ========== 兼容旧API（逐步废弃） ==========
  // 保存流程（废弃，使用createFlowInstance或updateFlowInstance）
  saveFlow(flowName, flowData, description = "") {
    console.warn(
      "saveFlow is deprecated, use createFlowInstance or updateFlowInstance instead",
    );
    return this.createFlowInstance(flowName, description, flowData);
  },

  // 加载流程（废弃，使用getFlowInstance）
  loadFlow(flowId) {
    console.warn("loadFlow is deprecated, use getFlowInstance instead");
    return this.getFlowInstance(flowId);
  },

  // 执行完整流程（废弃，使用executeFlowInstance）
  executeFlow(flowData, executionMode = "sequential") {
    console.warn("executeFlow is deprecated, use executeFlowInstance instead");
    // 临时兼容，需要先创建实例再执行
    return request({
      method: "POST",
      url: "/api/flows/execute",
      data: {
        flow_data: flowData,
        execution_mode: executionMode,
      },
    });
  },

  // 验证流程实例
  validateFlowInstance(instanceId) {
    return request({
      method: "POST",
      url: `/api/flow-instances/${instanceId}/validate`,
    });
  },

  // 验证流程数据（临时兼容）
  validateFlow(flowData) {
    return request({
      method: "POST",
      url: "/api/flows/validate",
      data: {
        flow_data: flowData,
      },
    });
  },

  // 获取执行状态
  getExecutionStatus(executionId) {
    return request({
      method: "GET",
      url: `/api/flows/execution/status/${executionId}`,
    });
  },

  // 停止执行
  stopExecution(executionId) {
    return request({
      method: "POST",
      url: `/api/flows/execution/stop/${executionId}`,
    });
  },

  // 获取执行历史
  getExecutionHistory(flowId, limit = 10) {
    return request({
      method: "GET",
      url: `/api/flows/execution/history/${flowId}`,
      params: { limit },
    });
  },

  // 列出所有流程（废弃，使用getFlowInstances）
  listFlows() {
    console.warn("listFlows is deprecated, use getFlowInstances instead");
    return this.getFlowInstances();
  },

  // 删除流程（废弃，使用deleteFlowInstance）
  deleteFlow(flowId) {
    console.warn("deleteFlow is deprecated, use deleteFlowInstance instead");
    return this.deleteFlowInstance(flowId);
  },

  // 复制流程（废弃，使用duplicateFlowInstance）
  duplicateFlow(flowId, newName) {
    console.warn(
      "duplicateFlow is deprecated, use duplicateFlowInstance instead",
    );
    return this.duplicateFlowInstance(flowId, newName);
  },

  // ========== 导入导出 ==========
  // 导出流程实例
  exportFlowInstance(instanceId, format = "json") {
    return request({
      method: "GET",
      url: `/api/flow-instances/${instanceId}/export`,
      params: { format },
      responseType: "blob",
    });
  },

  // 导入流程实例
  importFlowInstance(file) {
    const formData = new FormData();
    formData.append("file", file);
    return upload("/api/flow-instances/import", formData);
  },

  // 导出流程（废弃）
  exportFlow(flowId, format = "json") {
    console.warn("exportFlow is deprecated, use exportFlowInstance instead");
    return this.exportFlowInstance(flowId, format);
  },

  // 导入流程（废弃）
  importFlow(file) {
    console.warn("importFlow is deprecated, use importFlowInstance instead");
    return this.importFlowInstance(file);
  },

  // ========== 统计和元数据 ==========
  // 获取流程实例统计信息
  getFlowInstanceStats(instanceId) {
    return request({
      method: "GET",
      url: `/api/flow-instances/${instanceId}/stats`,
    });
  },

  // 获取流程统计信息（废弃）
  getFlowStats(flowId) {
    console.warn(
      "getFlowStats is deprecated, use getFlowInstanceStats instead",
    );
    return this.getFlowInstanceStats(flowId);
  },

  // 更新流程元数据（废弃）
  updateFlowMetadata(flowId, metadata) {
    console.warn(
      "updateFlowMetadata is deprecated, use updateFlowInstance instead",
    );
    return this.updateFlowInstance(flowId, metadata);
  },
};

export default flowApi;
