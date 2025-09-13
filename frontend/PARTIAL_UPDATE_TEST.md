# 局部更新功能测试说明

## 功能概述

已成功修改 `FlowCanvasRelation.vue` 组件，使用 relation-graph 的原生 API 方法实现局部节点更新，避免 `setJsonData` 刷新整个画布的问题。

## 主要改进

### 1. 新增局部更新方法
- `updateNodesPartially()` - 局部更新节点，避免画布刷新
- `updateLinesPartially()` - 局部更新连线，避免画布刷新

### 2. 智能变化检测
- 精确比较节点配置变化（`data.options`）
- 检测边框颜色和宽度变化（选中状态）
- 区分新增、更新、删除操作

### 3. 优化的 watch 监听器
- 初始化时使用全量更新
- 后续变化使用局部更新
- 失败时自动回退到全量更新

## 测试步骤

### 测试配置参数修改
1. 在画布中添加一个节点
2. 选中节点，打开右侧配置面板
3. 修改节点的配置参数
4. 观察画布是否平滑更新（不应该有闪烁或重置）

### 测试节点选中状态
1. 点击不同的节点
2. 观察节点边框颜色变化
3. 确认画布不会刷新或重置位置

### 查看调试信息
打开浏览器开发者工具的 Console 面板，可以看到详细的更新日志：
- `🔄 updateNodesPartially called` - 局部更新开始
- `🔍 Node changed` - 检测到的具体变化
- `✅ Updated node properties` - 成功更新节点属性
- `✨ No node changes detected` - 没有变化时跳过更新

## 技术实现

### 关键 API 使用
- `graphInstance.getNodeById()` - 获取现有节点
- `graphInstance.addNodes()` - 添加新节点
- `graphInstance.removeNodeById()` - 删除节点
- `graphInstance.refreshNodesToUI()` - 刷新节点显示

### 回退机制
如果局部更新失败，系统会自动回退到 `setJsonData` 全量更新，确保功能的稳定性。

## 用户体验改进

✅ **解决问题**：ConfigPanel 修改参数后画布不再刷新  
✅ **保持状态**：画布位置和缩放级别保持不变  
✅ **平滑更新**：节点属性变化无闪烁  
✅ **性能优化**：只更新变化的节点，提升性能  

现在用户在修改节点配置时，画布会平滑地更新节点显示，不会出现整个画布刷新的情况，大大提升了用户体验。