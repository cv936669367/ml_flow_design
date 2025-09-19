<template>
  <div v-if="shouldShowTable" class="table-container">
    <div class="table-header">
      <h3>{{ tableTitle }}</h3>
      <div class="table-info">
        <span>总行数: {{ viewInfo.total_rows }}</span>
        <span>总列数: {{ viewInfo.total_columns }}</span>
        <span>显示行数: {{ viewInfo.displayed_rows }}</span>
      </div>
    </div>

    <div class="table-wrapper">
      <table class="data-table">
        <thead>
          <tr>
            <!-- <th v-if="viewInfo.show_index" class="index-column">#</th> -->
            <th v-for="column in tableData.columns" :key="column" class="data-column">
              {{ column.key }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, rowIndex) in tableData.rows" :key="rowIndex">
            <!-- <td v-if="viewInfo.show_index" class="index-cell">{{ rowIndex + 1 }}</td> -->
            <td v-for="(value, colIndex) in row" :key="colIndex" class="data-cell">
              {{ formatCellValue(value) }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="statistics" class="statistics">
      <h4>统计信息</h4>
      <div class="stats-grid">
        <div v-for="(stat, key) in statistics" :key="key" class="stat-item">
          <span class="stat-label">{{ key }}:</span>
          <span class="stat-value">{{ formatStatValue(stat) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  executionData: {
    type: Object,
    default: () => ({})
  }
})

// 判断是否显示表格
const shouldShowTable = computed(() => {
  return props.executionData &&
    props.executionData.table_data &&
    props.executionData.view_info &&
    props.executionData.view_info.type === 'table_view'
})

// 表格数据
const tableData = computed(() => {
  return props.executionData?.table_data || { columns: [], data: [] }
})

// 视图信息
const viewInfo = computed(() => {
  return props.executionData?.view_info || {}
})

// 统计信息
const statistics = computed(() => {
  return props.executionData?.statistics || null
})

// 表格标题
const tableTitle = computed(() => {
  return `数据表格 (${viewInfo.value.displayed_rows}/${viewInfo.value.total_rows} 行)`
})

// 格式化单元格值
const formatCellValue = (value) => {
  if (value === null || value === undefined) {
    return '-'
  }
  if (typeof value === 'number') {
    return Number.isInteger(value) ? value.toString() : value.toFixed(3)
  }
  return String(value)
}

// 格式化统计值
const formatStatValue = (stat) => {
  if (typeof stat === 'object' && stat !== null) {
    return JSON.stringify(stat)
  }
  if (typeof stat === 'number') {
    return Number.isInteger(stat) ? stat.toString() : stat.toFixed(3)
  }
  return String(stat)
}
</script>

<style scoped>
.table-container {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  overflow: hidden;
  margin: 16px 0;
  max-width: 100%;
}

.table-header {
  background: #f5f5f5;
  padding: 16px;
  border-bottom: 1px solid #e0e0e0;
}

.table-header h3 {
  margin: 0 0 8px 0;
  color: #333;
  font-size: 16px;
  font-weight: 600;
}

.table-info {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #666;
}

.table-wrapper {
  overflow-x: auto;
  max-height: 400px;
  overflow-y: auto;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}

.data-table th {
  background: #fafafa;
  border: 1px solid #e0e0e0;
  padding: 8px 12px;
  text-align: left;
  font-weight: 600;
  color: #333;
  position: sticky;
  top: 0;
  z-index: 1;
}

.data-table td {
  border: 1px solid #e0e0e0;
  padding: 6px 12px;
  color: #555;
}

.index-column {
  width: 60px;
  background: #f0f0f0 !important;
}

.index-cell {
  background: #f9f9f9;
  font-weight: 500;
  text-align: center;
}

.data-column {
  min-width: 100px;
}

.data-cell {
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.data-table tbody tr:nth-child(even) {
  background: #fafafa;
}

.data-table tbody tr:hover {
  background: #f0f8ff;
}

.statistics {
  padding: 16px;
  border-top: 1px solid #e0e0e0;
  background: #f9f9f9;
}

.statistics h4 {
  margin: 0 0 12px 0;
  color: #333;
  font-size: 14px;
  font-weight: 600;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 8px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  padding: 4px 0;
  font-size: 12px;
}

.stat-label {
  color: #666;
  font-weight: 500;
}

.stat-value {
  color: #333;
  font-family: monospace;
}
</style>