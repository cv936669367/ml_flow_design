<template>
  <div class="prediction-scatter-cross-view">
    <!-- 图表头部 -->
    <div class="chart-header">
      <div class="header-top">
        <h3>{{ chartTitle }}</h3>
        <div class="header-actions">
          <el-button type="primary" size="small" :icon="RefreshIcon" @click="refreshChart" :loading="isRefreshing"
            circle title="刷新图表" />
          <el-button type="primary" size="small" :icon="isFullscreen ? ExitFullscreenIcon : FullscreenIcon"
            @click="toggleFullscreen" circle :title="isFullscreen ? '退出全屏' : '全屏显示'" />
        </div>
      </div>
      <div class="chart-info" v-if="chartConfig">
        <span>真实值列: {{ trueColumns.length }}</span>
        <span>预测值列: {{ predColumns.length }}</span>
        <span>散点系列: {{ totalSeries }}</span>
        <span v-if="showDiagonal">显示理想线</span>
      </div>
    </div>

    <!-- 图表容器 -->
    <div class="chart-container">
      <div ref="chartRef" class="echarts-container"></div>
    </div>

    <!-- 评估指标面板 -->
    <div class="metrics-panel" v-if="metrics && Object.keys(metrics).length > 0">
      <h4>评估指标</h4>
      <div class="metrics-grid">
        <div v-for="(metric, key) in metrics" :key="key" class="metric-item">
          <div class="metric-header">{{ formatMetricKey(key) }}</div>
          <div class="metric-content">
            <div class="metric-row">
              <span class="metric-label">数据点数:</span>
              <span class="metric-value">{{ metric.data_points }}</span>
            </div>
            <div class="metric-row">
              <span class="metric-label">MAE:</span>
              <span class="metric-value">{{ formatNumber(metric.mae) }}</span>
            </div>
            <div class="metric-row">
              <span class="metric-label">MSE:</span>
              <span class="metric-value">{{ formatNumber(metric.mse) }}</span>
            </div>
            <div class="metric-row">
              <span class="metric-label">RMSE:</span>
              <span class="metric-value">{{ formatNumber(metric.rmse) }}</span>
            </div>
            <div class="metric-row">
              <span class="metric-label">R²:</span>
              <span class="metric-value">{{ formatNumber(metric.r2) }}</span>
            </div>
            <div class="metric-row">
              <span class="metric-label">相关系数:</span>
              <span class="metric-value">{{ formatNumber(metric.correlation) }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import { Refresh as RefreshIcon, FullScreen as FullscreenIcon, ScaleToOriginal as ExitFullscreenIcon } from '@element-plus/icons-vue'

const props = defineProps({
  executionData: {
    type: Object,
    default: () => ({})
  }
})

// 响应式数据
const chartRef = ref(null)
let chartInstance = null
const isRefreshing = ref(false)
const isFullscreen = ref(false)

// 计算属性
const chartData = computed(() => {
  return props.executionData?.chart_data || {}
})

const metrics = computed(() => {
  return props.executionData?.metrics || {}
})

const chartInfo = computed(() => {
  return props.executionData?.chart_info || {}
})

const viewInfo = computed(() => {
  return props.executionData?.view_info || {}
})

const chartTitle = computed(() => {
  return chartData.value.title || chartInfo.value.title || '预测散点交叉图'
})

const trueColumns = computed(() => {
  return chartInfo.value.y_true_columns || []
})

const predColumns = computed(() => {
  return chartInfo.value.y_pred_columns || []
})

const totalSeries = computed(() => {
  return viewInfo.value.total_series || 0
})

const showDiagonal = computed(() => {
  return chartInfo.value.show_diagonal !== false
})

const chartConfig = computed(() => {
  if (!chartData.value || !chartData.value.series) {
    return null
  }

  return {
    title: {
      text: chartTitle.value,
      left: 'center',
      textStyle: {
        color: '#ffffff',
        fontSize: 16,
        fontWeight: 'bold'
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
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      borderColor: '#333',
      textStyle: {
        color: '#fff'
      },
      formatter: function (params) {
        if (params.seriesName === '理想预测线') {
          return `<div style="margin-bottom: 5px;">${params.seriesName}</div>`
        }
        const [x, y] = params.value
        return `<div style="margin-bottom: 5px;">${params.seriesName}</div>
                <div>真实值: ${formatNumber(x)}</div>
                <div>预测值: ${formatNumber(y)}</div>`
      }
    },
    legend: {
      data: chartData.value.legend || [],
      top: 30,
      textStyle: {
        color: '#ffffff'
      },
      type: 'scroll'
    },
    dataZoom: [
      {
        type: 'slider',
        xAxisIndex: 'all',
        left: '10%',
        right: '10%',
        bottom: 30,
        height: 30,
        throttle: 120
      },
      {
        type: 'inside',
        xAxisIndex: 'all',
        throttle: 120
      },
      {
        type: 'slider',
        yAxisIndex: 'all',
        left: 30,
        top: '15%',
        bottom: '15%',
        width: 30,
        throttle: 120
      },
      {
        type: 'inside',
        yAxisIndex: 'all',
        throttle: 120
      }
    ],
    grid: {
      left: '8%',
      right: '4%',
      bottom: '15%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: chartData.value.xAxis?.name || '真实值',
      nameLocation: 'middle',
      nameGap: 30,
      nameTextStyle: {
        color: '#ffffff',
        fontSize: 14
      },
      axisLabel: {
        color: '#cccccc',
        formatter: function (value) {
          return formatNumber(value)
        }
      },
      axisLine: {
        lineStyle: {
          color: '#666666'
        }
      },
      splitLine: {
        show: true,
        lineStyle: {
          color: '#333333'
        }
      }
    },
    yAxis: {
      type: 'value',
      name: chartData.value.yAxis?.name || '预测值',
      nameLocation: 'middle',
      nameGap: 50,
      nameTextStyle: {
        color: '#ffffff',
        fontSize: 14
      },
      axisLabel: {
        color: '#cccccc',
        formatter: function (value) {
          return formatNumber(value)
        }
      },
      axisLine: {
        lineStyle: {
          color: '#666666'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#333333'
        }
      }
    },
    series: chartData.value.series || []
  }
})

// 方法
const formatNumber = (num) => {
  if (num === null || num === undefined) return 'N/A'
  if (typeof num !== 'number') return num
  if (Math.abs(num) >= 1000000) {
    return (num / 1000000).toFixed(2) + 'M'
  } else if (Math.abs(num) >= 1000) {
    return (num / 1000).toFixed(2) + 'K'
  } else if (Math.abs(num) < 0.01 && num !== 0) {
    return num.toExponential(2)
  } else {
    return num.toFixed(4)
  }
}

const formatMetricKey = (key) => {
  // 将 "col1_vs_col2" 格式转换为更友好的显示
  return key.replace(/_vs_/g, ' vs ')
}

const initChart = () => {
  if (!chartRef.value || !chartConfig.value) return

  // 销毁现有图表实例
  if (chartInstance) {
    chartInstance.dispose()
  }

  // 创建新的图表实例
  chartInstance = echarts.init(chartRef.value, 'dark')
  chartInstance.setOption(chartConfig.value)
}

const refreshChart = async () => {
  isRefreshing.value = true
  try {
    await nextTick()
    initChart()
  } finally {
    setTimeout(() => {
      isRefreshing.value = false
    }, 500)
  }
}

const toggleFullscreen = async () => {
  const container = chartRef.value?.closest('.prediction-scatter-cross-view')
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

// 调整图表大小
const resizeChart = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

// 监听全屏状态变化
const handleFullscreenChange = () => {
  isFullscreen.value = !!document.fullscreenElement
  if (chartInstance) {
    setTimeout(() => chartInstance.resize(), 100)
  }
}

// ResizeObserver 实例
let resizeObserver = null

// 生命周期
onMounted(() => {
  nextTick(() => {
    initChart()
  })

  // 监听窗口大小变化
  window.addEventListener('resize', resizeChart)

  // 添加全屏状态监听
  document.addEventListener('fullscreenchange', handleFullscreenChange)

  // 使用ResizeObserver监听容器尺寸变化
  if (chartRef.value && window.ResizeObserver) {
    resizeObserver = new ResizeObserver((entries) => {
      // 防抖处理，避免频繁调用
      clearTimeout(resizeObserver.timer)
      resizeObserver.timer = setTimeout(() => {
        resizeChart()
      }, 100)
    })

    // 监听图表容器的父容器
    const container = chartRef.value.closest('.prediction-scatter-cross-view')
    if (container) {
      resizeObserver.observe(container)
    }
  }
})

onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
  }

  // 清理ResizeObserver
  if (resizeObserver) {
    clearTimeout(resizeObserver.timer)
    resizeObserver.disconnect()
    resizeObserver = null
  }

  window.removeEventListener('resize', resizeChart)
  // 移除全屏状态监听
  document.removeEventListener('fullscreenchange', handleFullscreenChange)
})

// 监听数据变化
watch(() => props.executionData, () => {
  nextTick(() => {
    initChart()
  })
}, { deep: true })
</script>

<style scoped>
.prediction-scatter-cross-view {
  width: 100%;
  background: #1a1a1a;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  border-radius: 8px;
  margin: 16px 0;
  transition: all 0.3s ease;
  overflow: hidden;
}

.prediction-scatter-cross-view:fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 9999;
  margin: 0;
  border-radius: 0;
  padding: 20px;
}

.chart-header {
  background: #2d2d2d;
  padding: 16px;
  border-bottom: 1px solid #333;
}

.header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.header-top h3 {
  color: #ffffff;
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.chart-info {
  display: flex;
  gap: 16px;
  color: #cccccc;
  font-size: 12px;
}

.chart-info span {
  padding: 4px 8px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 4px;
}

.chart-container {
  width: 100%;
  height: 500px;
  background: #1a1a1a;
  padding: 16px;
}

.echarts-container {
  width: 100%;
  height: 100%;
}

.metrics-panel {
  background: #2a2a2a;
  border-top: 1px solid #333;
  padding: 20px;
}

.metrics-panel h4 {
  color: #ffffff;
  margin: 0 0 12px 0;
  font-size: 16px;
  font-weight: 600;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 16px;
}

.metric-item {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 6px;
  padding: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.metric-header {
  color: #ffffff;
  font-weight: 600;
  margin-bottom: 8px;
  font-size: 14px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
  padding-bottom: 4px;
}

.metric-content {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.metric-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
}

.metric-label {
  color: #cccccc;
  font-weight: 500;
}

.metric-value {
  color: #ffffff;
  font-weight: 600;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
}

/* 全屏模式样式 */
:fullscreen {
  background: #1a1a1a !important;
  padding: 20px;
  overflow: auto !important;
  height: 100vh !important;
  width: 100vw !important;
}

:fullscreen .chart-container {
  height: calc(100vh - 300px) !important;
  min-height: 400px !important;
  overflow: visible !important;
}

:fullscreen .prediction-scatter-cross-view {
  height: 100% !important;
  overflow-y: auto !important;
  max-height: none !important;
}

:fullscreen .matrix-chart-container {
  padding: 10px;
}

:fullscreen .header-actions {
  gap: 12px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-top {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .chart-info {
    flex-wrap: wrap;
    gap: 8px;
  }

  .metrics-grid {
    grid-template-columns: 1fr;
  }

  .chart-container {
    height: 400px;
  }
}
</style>