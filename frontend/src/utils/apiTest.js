// API测试工具
import { api } from '@/apis';

// 测试数据API
export const testDataApi = async () => {
  try {
    console.log('测试数据API...');
    
    // 测试获取数据集列表
    const datasets = await api.data.listDatasets();
    console.log('数据集列表:', datasets);
    
    return true;
  } catch (error) {
    console.error('数据API测试失败:', error);
    return false;
  }
};

// 测试流程API
export const testFlowApi = async () => {
  try {
    console.log('测试流程API...');
    
    // 测试获取流程列表
    const flows = await api.flow.listFlows();
    console.log('流程列表:', flows);
    
    return true;
  } catch (error) {
    console.error('流程API测试失败:', error);
    return false;
  }
};

// 测试模型API
export const testModelApi = async () => {
  try {
    console.log('测试模型API...');
    
    // 测试获取模型列表
    const models = await api.model.listModels();
    console.log('模型列表:', models);
    
    return true;
  } catch (error) {
    console.error('模型API测试失败:', error);
    return false;
  }
};

// 测试节点执行
export const testNodeExecution = async () => {
  try {
    console.log('测试节点执行...');
    
    // 模拟一个简单的节点数据
    const nodeData = {
      id: 'test-node-1',
      type: 'csv_import',
      config: {
        file_path: 'test.csv'
      }
    };
    
    const inputData = {};
    
    // 测试执行节点
    const result = await api.flow.executeNode(nodeData, inputData);
    console.log('节点执行结果:', result);
    
    return true;
  } catch (error) {
    console.error('节点执行测试失败:', error);
    return false;
  }
};

// 运行所有测试
export const runAllTests = async () => {
  console.log('开始API测试...');
  
  const results = {
    data: await testDataApi(),
    flow: await testFlowApi(),
    model: await testModelApi(),
    nodeExecution: await testNodeExecution()
  };
  
  console.log('测试结果:', results);
  
  const allPassed = Object.values(results).every(result => result === true);
  console.log(allPassed ? '所有测试通过!' : '部分测试失败');
  
  return results;
};

// 在开发环境下自动运行测试
if (import.meta.env.DEV) {
  // 延迟执行，确保应用已初始化
  setTimeout(() => {
    console.log('开发环境检测到，运行API测试...');
    // runAllTests(); // 取消注释以启用自动测试
  }, 2000);
}