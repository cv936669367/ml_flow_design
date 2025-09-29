<template>
  <div class="feature-importance-container">
    <div class="feature-importance-header">
      <div class="header-top">
        <h3>{{ chartTitle }}</h3>
        <div class="header-actions">
          <el-button type="primary" size="small" :icon="RefreshIcon" @click="refreshChart" :loading="isRefreshing"
            circle title="刷新图表" />
          <el-button type="primary" size="small" :icon="isFullscreen ? ExitFullscreenIcon : FullscreenIcon"
            @click="toggleFullscreen" circle :title="isFullscreen ? '退出全屏' : '全屏显示'" />
        </div>
      </div>
      <div class="feature-importance-info">
        <span>计算方法: {{ config.method || 'builtin' }}</span>
        <span>显示特征数: {{ displayedFeatures }}</span>
        <span v-if="config.normalize">标准化: 是</span>
      </div>
    </div>

    <div class="feature-importance-wrapper">
      <div ref="chartRef" class="echarts-container"></div>
    </div>

    <div v-if="statistics" class="statistics">
      <h4>统计信息</h4>
      <div class="stats-grid">
        <div v-for="(stat, key) in formattedStatistics" :key="key" class="stat-item">
          <span class="stat-label">{{ stat.label }}:</span>
          <el-tooltip :content="truncateText(`${stat.value}\n`, 100)" :disabled="!shouldShowTooltip(stat.value)"
            placement="top" effect="dark">
            <span class="stat-value">{{ truncateText(stat.value) }}</span>
          </el-tooltip>
        </div>
      </div>
    </div>

    <!-- 特征重要性详细数据表格 -->
    <div v-if="featureImportanceData && featureImportanceData.length > 0" class="feature-details">
      <h4>特征重要性详情</h4>
      <el-table :data="featureImportanceData" size="small" stripe style="width: 100%">
        <el-table-column prop="feature" label="特征名称" width="200" />
        <el-table-column prop="importance" label="重要性分数" width="150">
          <template #default="scope">
            {{ scope.row.importance.toFixed(4) }}
          </template>
        </el-table-column>
        <el-table-column label="重要性条形图">
          <template #default="scope">
            <div class="importance-bar">
              <div class="importance-bar-fill" :style="{ width: (scope.row.importance / maxImportance * 100) + '%' }">
              </div>
              <span class="importance-percentage">{{ (scope.row.importance / maxImportance * 100).toFixed(1) }}%</span>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import { Refresh as RefreshIcon, FullScreen as FullscreenIcon, Aim as ExitFullscreenIcon } from '@element-plus/icons-vue'

const props = defineProps({
  executionData: {
    type: Object,
    default: () => ({})
  }
})

const chartRef = ref(null)
let chartInstance = null
let resizeObserver = null

// 刷新状态
const isRefreshing = ref(false)
const isFullscreen = ref(false)

// 特征重要性数据
const chartData = computed(() => {
  return props.executionData?.chart_data || {}
})

// 特征名称
const features = computed(() => {
  return chartData.value?.features || []
})

// 重要性分数
const importance = computed(() => {
  return chartData.value?.importance || []
})

// 配置信息
const config = computed(() => {
  return props.executionData?.chart_config || {}
})

// 统计信息
const statistics = computed(() => {
  return props.executionData?.statistics || null
})

// 特征重要性详细数据
const featureImportanceData = computed(() => {
  return props.executionData?.feature_importance || []
})

// 显示的特征数量
const displayedFeatures = computed(() => {
  return features.value.length
})

// 最大重要性分数（用于表格中的条形图）
const maxImportance = computed(() => {
  return Math.max(...importance.value, 1)
})

// 图表标题
const chartTitle = computed(() => {
  return config.value.title || '特征重要性分析'
})

// 格式化统计信息
const formattedStatistics = computed(() => {
  if (!statistics.value) return {}

  const statLabels = {
    total_features: '总特征数',
    displayed_features: '显示特征数',
    max_importance: '最大重要性',
    min_importance: '最小重要性',
    mean_importance: '平均重要性',
    method: '计算方法',
    normalized: '是否标准化'
  }

  const formatted = {}
  Object.keys(statistics.value).forEach(key => {
    const label = statLabels[key] || key
    let value = statistics.value[key]

    // 格式化数值
    if (typeof value === 'number') {
      value = value.toFixed(4)
    } else if (typeof value === 'boolean') {
      value = value ? '是' : '否'
    }

    formatted[key] = { label, value: String(value) }
  })

  return formatted
})

// 初始化图表
const initChart = () => {
  if (!chartRef.value || !features.value.length || !importance.value.length) return

  chartInstance = echarts.init(chartRef.value)

  const option = {
    title: {
      text: chartTitle.value,
      left: 'center',
      textStyle: {
        color: '#e0e0e0',
        fontSize: 16
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: function (params) {
        const data = params[0]
        return `${data.name}<br/>重要性分数: ${data.value.toFixed(4)}`
      }
    },
    toolbox: {
      show: true,
      feature: {
        dataZoom: {
          yAxisIndex: 'none'
        },
        dataView: { readOnly: false },
        restore: {},
        saveAsImage: {}
      }
    },
    grid: {
      left: '15%',
      right: '10%',
      top: '15%',
      bottom: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: '重要性分数',
      nameTextStyle: {
        color: '#e0e0e0'
      },
      axisLabel: {
        color: '#e0e0e0'
      },
      axisLine: {
        lineStyle: {
          color: '#444'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#333'
        }
      }
    },
    yAxis: {
      type: 'category',
      data: features.value,
      name: '特征名称',
      nameTextStyle: {
        color: '#e0e0e0'
      },
      axisLabel: {
        color: '#e0e0e0',
        fontSize: 12
      },
      axisLine: {
        lineStyle: {
          color: '#444'
        }
      },
      inverse: true // 最重要的特征显示在顶部
    },
    series: [{
      name: '特征重要性',
      type: 'bar',
      data: importance.value,
      itemStyle: {
        color: function (params) {
          // 根据重要性分数设置颜色渐变
          const ratio = params.value / Math.max(...importance.value)
          if (ratio > 0.8) return '#ff6b6b'      // 红色 - 非常重要
          if (ratio > 0.6) return '#ffa726'      // 橙色 - 重要
          if (ratio > 0.4) return '#ffeb3b'      // 黄色 - 中等重要
          if (ratio > 0.2) return '#66bb6a'      // 绿色 - 较重要
          return '#42a5f5'                       // 蓝色 - 一般重要
        },
        borderRadius: [0, 4, 4, 0]
      },
      label: {
        show: true,
        position: 'right',
        formatter: '{c}',
        color: '#e0e0e0',
        fontSize: 10
      },
      emphasis: {
        itemStyle: {
          shadowBlur: 10,
          shadowColor: 'rgba(0, 0, 0, 0.5)'
        }
      }
    }]
  }

  chartInstance.setOption(option)
}

// 调整图表大小
const resizeChart = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

// 刷新图表
const refreshChart = async () => {
  isRefreshing.value = true
  try {
    await nextTick()
    if (chartInstance) {
      chartInstance.dispose()
      chartInstance = null
    }
    await nextTick()
    initChart()
  } finally {
    isRefreshing.value = false
  }
}

// 全屏功能
const toggleFullscreen = async () => {
  const container = chartRef.value?.parentElement?.parentElement // 获取整个组件容器
  if (!container) return

  try {
    if (!document.fullscreenElement) {
      await container.requestFullscreen()
      isFullscreen.value = true
    } else {
      await document.exitFullscreen()
      isFullscreen.value = false
    }

    // 延迟调整图表大小，确保全屏切换完成
    setTimeout(() => {
      if (chartInstance) {
        chartInstance.resize()
      }
    }, 100)
  } catch (error) {
    console.error('全屏切换失败:', error)
  }
}

// 监听全屏状态变化
const handleFullscreenChange = () => {
  isFullscreen.value = !!document.fullscreenElement
  if (chartInstance) {
    setTimeout(() => chartInstance.resize(), 100)
  }
}

// 文本截断
const truncateText = (text, maxLength = 50) => {
  if (!text) return ''
  const str = String(text)
  return str.length > maxLength ? str.substring(0, maxLength) + '...' : str
}

// 判断是否需要显示tooltip
const shouldShowTooltip = (text) => {
  return String(text).length > 50
}

// 监听数据变化
watch(() => props.executionData, () => {
  nextTick(() => {
    initChart()
  })
}, { deep: true })

// 组件挂载
onMounted(() => {
  nextTick(() => {
    initChart()

    // 监听窗口大小变化
    if (window.ResizeObserver) {
      resizeObserver = new ResizeObserver(() => {
        resizeChart()
      })
      if (chartRef.value) {
        resizeObserver.observe(chartRef.value)
      }
    } else {
      window.addEventListener('resize', resizeChart)
    }

    // 监听全屏状态变化
    document.addEventListener('fullscreenchange', handleFullscreenChange)
  })
})

// 组件卸载
onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
  }
  if (resizeObserver) {
    resizeObserver.disconnect()
  } else {
    window.removeEventListener('resize', resizeChart)
  }

  document.removeEventListener('fullscreenchange', handleFullscreenChange)
})
</script>

<style scoped>
.feature-importance-container {
  width: 100%;
  background: #1a1a1a;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  margin: 16px 0;
  color: #e0e0e0;
}

.feature-importance-header {
  background: #2d2d2d;
  padding: 16px;
  border-bottom: 1px solid #333;
  margin-bottom: 16px;
}

.header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.header-top h3 {
  margin: 0;
  color: #e0e0e0;
  font-size: 18px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.feature-importance-info {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #b0b0b0;
}

.feature-importance-wrapper {
  width: 100%;
  height: 400px;
  margin-bottom: 16px;
  padding: 16px;
}

.echarts-container {
  width: 100%;
  height: 100%;
}

.statistics {
  margin-bottom: 16px;
  padding: 0 16px;
}

.statistics h4 {
  margin: 0 0 12px 0;
  color: #e0e0e0;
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
  padding: 8px 12px;
  background: #2a2a2a;
  border-radius: 4px;
  font-size: 12px;
}

.stat-label {
  color: #b0b0b0;
  font-weight: 500;
}

.stat-value {
  color: #e0e0e0;
  font-weight: 600;
}

.feature-details {
  margin-top: 16px;
  padding: 0 16px 16px 16px;
}

.feature-details h4 {
  margin: 0 0 12px 0;
  color: #e0e0e0;
  font-size: 14px;
  font-weight: 600;
}

.importance-bar {
  position: relative;
  width: 100%;
  height: 20px;
  background: #333;
  border-radius: 10px;
  overflow: hidden;
}

.importance-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, #42a5f5, #66bb6a, #ffeb3b, #ffa726, #ff6b6b);
  border-radius: 10px;
  transition: width 0.3s ease;
}

.importance-percentage {
  position: absolute;
  top: 50%;
  right: 8px;
  transform: translateY(-50%);
  font-size: 10px;
  color: #fff;
  font-weight: 600;
  text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.7);
}

/* Element Plus 表格样式覆盖 */
:deep(.el-table) {
  background-color: #1a1a1a !important;
}

:deep(.el-table__header) {
  background-color: #2a2a2a !important;
}

:deep(.el-table th) {
  background-color: #2a2a2a !important;
  color: #e0e0e0 !important;
  border-bottom: 1px solid #444 !important;
}

:deep(.el-table td) {
  background-color: #1a1a1a !important;
  color: #e0e0e0 !important;
  border-bottom: 1px solid #333 !important;
}

:deep(.el-table--striped .el-table__body tr.el-table__row--striped td) {
  background-color: #222 !important;
}

:deep(.el-table__body tr:hover > td) {
  background-color: #2a2a2a !important;
}

/* 全屏模式样式优化 */
.feature-importance-container:fullscreen {
  background: #1a1a1a;
  padding: 20px;
  overflow: auto !important;
  height: 100vh !important;
  width: 100vw !important;
}

.feature-importance-container:fullscreen .echarts-container {
  height: calc(100vh - 400px);
  min-height: 400px;
  padding: 10px;
  overflow: visible !important;
}

.feature-importance-container:fullscreen .header-actions {
  gap: 12px;
}

.feature-importance-container:fullscreen .feature-table {
  max-height: calc(100vh - 500px);
  overflow-y: auto !important;
}
</style>