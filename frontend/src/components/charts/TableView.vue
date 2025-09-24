<template>
  <div ref="tableRef" class="table-container">
    <div class="table-header">
      <div class="header-top">
        <h3>{{ tableTitle }}</h3>
        <div class="header-actions">
          <el-button type="primary" size="small" :icon="RefreshIcon" @click="refreshTable" :loading="isRefreshing"
            circle title="刷新表格" />
          <el-button type="primary" size="small" :icon="isFullscreen ? ExitFullscreenIcon : FullscreenIcon" 
            @click="toggleFullscreen" circle :title="isFullscreen ? '退出全屏' : '全屏显示'" />
        </div>
      </div>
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
          <el-tooltip :content="truncateText(`${formatStatValue(stat)}\n`, 100)" :disabled="!shouldShowTooltip(formatStatValue(stat))" placement="top" effect="dark">
            <span class="stat-value">{{ truncateText(formatStatValue(stat)) }}</span>
          </el-tooltip>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, onUnmounted, nextTick } from 'vue'
import { Refresh as RefreshIcon, FullScreen as FullscreenIcon, Aim as ExitFullscreenIcon } from '@element-plus/icons-vue'

const props = defineProps({
  executionData: {
    type: Object,
    default: () => ({})
  }
})

const tableRef = ref(null)
const isRefreshing = ref(false)
const isFullscreen = ref(false)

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
    return `${value}`
    // return Number.isInteger(value) ? value.toString() : value.toFixed(3)
  }
  return String(value)
}

// 文本截断功能
const truncateText = (text, maxLength = 15) => {
  if (!text || typeof text !== 'string') return text;
  return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
};

// 判断是否需要显示Tooltip
const shouldShowTooltip = (text, maxLength = 15) => {
  if (!text || typeof text !== 'string') return false;
  return text.length > maxLength;
};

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

// 刷新表格
const refreshTable = async () => {
  if (isRefreshing.value) return

  isRefreshing.value = true
  try {
    // 模拟刷新过程
    await nextTick()
    // 这里可以添加重新获取数据的逻辑
  } catch (error) {
    console.error('刷新表格失败:', error)
  } finally {
    // 延迟一点时间显示刷新效果
    setTimeout(() => {
      isRefreshing.value = false
    }, 500)
  }
}

// 全屏功能
const toggleFullscreen = async () => {
  try {
    if (!isFullscreen.value) {
      // 进入全屏
      const element = tableRef.value
      if (element.requestFullscreen) {
        await element.requestFullscreen()
      } else if (element.webkitRequestFullscreen) {
        await element.webkitRequestFullscreen()
      } else if (element.mozRequestFullScreen) {
        await element.mozRequestFullScreen()
      } else if (element.msRequestFullscreen) {
        await element.msRequestFullscreen()
      }
    } else {
      // 退出全屏
      if (document.exitFullscreen) {
        await document.exitFullscreen()
      } else if (document.webkitExitFullscreen) {
        await document.webkitExitFullscreen()
      } else if (document.mozCancelFullScreen) {
        await document.mozCancelFullScreen()
      } else if (document.msExitFullscreen) {
        await document.msExitFullscreen()
      }
    }
  } catch (error) {
    console.error('全屏切换失败:', error)
  }
}

// 监听全屏状态变化
const handleFullscreenChange = () => {
  isFullscreen.value = !!(
    document.fullscreenElement ||
    document.webkitFullscreenElement ||
    document.mozFullScreenElement ||
    document.msFullscreenElement
  )
}

// 组件挂载
onMounted(() => {
  // 监听全屏状态变化
  document.addEventListener('fullscreenchange', handleFullscreenChange)
  document.addEventListener('webkitfullscreenchange', handleFullscreenChange)
  document.addEventListener('mozfullscreenchange', handleFullscreenChange)
  document.addEventListener('MSFullscreenChange', handleFullscreenChange)
})

// 组件卸载
onUnmounted(() => {
  // 清理全屏事件监听
  document.removeEventListener('fullscreenchange', handleFullscreenChange)
  document.removeEventListener('webkitfullscreenchange', handleFullscreenChange)
  document.removeEventListener('mozfullscreenchange', handleFullscreenChange)
  document.removeEventListener('MSFullscreenChange', handleFullscreenChange)
})
</script>

<style scoped>
.table-container {
  background: #1a1a1a;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  margin: 16px 0;
  max-width: 100%;
  /* border: 1px solid #333; */
}

.table-header {
  background: #2d2d2d;
  padding: 16px;
}

.header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.header-actions {
  display: flex;
  gap: 8px;
  align-items: center;
}

.table-header h3 {
  margin: 0;
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
}

.table-info {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #cccccc;
}

.table-wrapper {
  overflow-x: auto;
  max-height: 400px;
  overflow-y: auto;
  background: #1a1a1a;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
  background: #1a1a1a;
}

.data-table th {
  background: #333333;
  padding: 8px 12px;
  text-align: left;
  font-weight: 600;
  color: #ffffff;
  position: sticky;
  top: 0;
  z-index: 1;
}

.data-table td {
  /* border: 1px solid #444; */
  padding: 6px 12px;
  color: #e0e0e0;
  background: #1a1a1a;
}

.index-column {
  width: 60px;
  background: #2a2a2a !important;
}

.index-cell {
  background: #222222;
  font-weight: 500;
  text-align: center;
  color: #cccccc;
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
  background: #242424;
}

.data-table tbody tr:nth-child(even) td {
  background: #242424;
}

.data-table tbody tr:hover {
  background: #2a2a2a;
}

.data-table tbody tr:hover td {
  background: #2a2a2a;
  color: #ffffff;
}

.statistics {
  padding: 16px;
  border-top: 1px solid #444;
  background: #2d2d2d;
}

.statistics h4 {
  margin: 0 0 12px 0;
  color: #ffffff;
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
  color: #cccccc;
  font-weight: 500;
}

.stat-value {
  color: #ffffff;
  font-family: monospace;
}

/* 全屏模式样式优化 */
.table-container:fullscreen {
  background: #1a1a1a;
  padding: 20px;
  overflow: auto !important;
  height: 100vh !important;
  width: 100vw !important;
}

.table-container:fullscreen .table-wrapper {
  max-height: calc(100vh - 300px);
  min-height: 400px;
  overflow-y: auto !important;
}

.table-container:fullscreen .header-actions {
  gap: 12px;
}

.table-container:fullscreen .data-table {
  font-size: 14px;
}

.table-container:fullscreen .statistics {
  max-height: 200px;
  overflow-y: auto;
}
</style>