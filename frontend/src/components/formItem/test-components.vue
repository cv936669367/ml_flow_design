<template>
  <div class="test-container">
    <h2>优化配置组件测试</h2>
    
    <div class="test-section">
      <h3>目标函数输入测试</h3>
      <ObjectiveFunctionInput v-model="testObjective" />
      <div class="result">目标函数: {{ testObjective }}</div>
    </div>

    <div class="test-section">
      <h3>边界输入测试</h3>
      <BoundsInput v-model="testBounds" :excel-config="mockExcelConfig" />
      <div class="result">边界: {{ JSON.stringify(testBounds) }}</div>
    </div>

    <div class="test-section">
      <h3>约束输入测试</h3>
      <ConstraintsInput v-model="testConstraints" />
      <div class="result">约束: {{ JSON.stringify(testConstraints) }}</div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import ObjectiveFunctionInput from './ObjectiveFunctionInput.vue'
import BoundsInput from './BoundsInput.vue'
import ConstraintsInput from './ConstraintsInput.vue'

const testObjective = ref('x0**2 + x1**2 + x2**2')
const testBounds = ref([
  { column: 'x0', lower: 0, upper: 5 },
  { column: 'x1', lower: -2, upper: null },
  { column: 'x2', lower: null, upper: 10 }
])
const testConstraints = ref([
  { func: 'x[0] + x[1] - 5', lb: 0, ub: null },
  { func: 'x[1] - x[0]', lb: null, ub: 3 }
])

const mockExcelConfig = ref({
  bucket: "test-bucket",
  column_name_row: 2,
  column_row: 1,
  data_start_col: 2,
  data_start_row: 3,
  file_name: "test.xlsx",
  object_name: "test-object",
  sheet_name: "Sheet1"
})
</script>

<style scoped>
.test-container {
  padding: 20px;
  background: #f5f5f5;
  min-height: 100vh;
}

.test-section {
  margin-bottom: 30px;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.test-section h3 {
  margin-top: 0;
  color: #333;
}

.result {
  margin-top: 10px;
  padding: 10px;
  background: #f0f0f0;
  border-radius: 4px;
  font-family: monospace;
  font-size: 12px;
}
</style>