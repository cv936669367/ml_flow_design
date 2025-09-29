<template>
  <div class="heatmap-container">
    <div class="heatmap-header">
      <div class="header-top">
        <h3>{{ heatmapTitle }}</h3>
        <div class="header-actions">
          <el-button type="primary" size="small" :icon="RefreshIcon" @click="refreshChart" :loading="isRefreshing"
            circle title="刷新图表" />
          <el-button type="primary" size="small" :icon="isFullscreen ? ExitFullscreenIcon : FullscreenIcon"
            @click="toggleFullscreen" circle :title="isFullscreen ? '退出全屏' : '全屏显示'" />
        </div>
      </div>
      <div class="heatmap-info">
        <span>相关性方法: {{ config.method || 'pearson' }}</span>
        <span>颜色方案: {{ config.color_scheme || 'RdBu_r' }}</span>
        <span v-if="config.show_values">显示数值: 是</span>
      </div>
    </div>

    <div class="heatmap-wrapper">
      <div ref="chartRef" class="echarts-container"></div>
    </div>

    <div v-if="statistics" class="statistics">
      <h4>统计信息</h4>
      <div class="stats-grid">
        <div v-for="(stat, key) in statistics" :key="key" class="stat-item">
          <span class="stat-label">{{ key }}:</span>
          <el-tooltip :content="truncateText(`${formatStatValue(stat)}\n`, 100)"
            :disabled="!shouldShowTooltip(formatStatValue(stat))" placement="top" effect="dark">
            <span class="stat-value">{{ truncateText(formatStatValue(stat)) }}</span>
          </el-tooltip>
        </div>
      </div>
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

// 热力图数据
const heatmapData = computed(() => {
  return props.executionData?.chart_data?.data || []
})

// X轴数据
const xAxisData = computed(() => {
  return props.executionData?.chart_data?.x_axis || []
})

// Y轴数据
const yAxisData = computed(() => {
  return props.executionData?.chart_data?.y_axis || []
})

// 配置信息
const config = computed(() => {
  return props.executionData?.chart_config || {}
})

// 统计信息
const statistics = computed(() => {
  return props.executionData?.statistics || null
})

// 颜色配置
const colorConfig = computed(() => {
  return props.executionData?.chart_data?.colors || []
})

// 数值范围
const valueRange = computed(() => {
  const chartData = props.executionData?.chart_data || {}
  return {
    min: chartData.min_value || -1,
    max: chartData.max_value || 1
  }
})

// 热力图标题
const heatmapTitle = computed(() => {
  return `关系热力图 (${xAxisData.value.length}x${yAxisData.value.length})`
})

// 初始化图表
const initChart = () => {
  if (!chartRef.value || !heatmapData.value.length) return

  chartInstance = echarts.init(chartRef.value)

  const option = {
    tooltip: {
      position: 'top',
      formatter: function (params) {
        const xLabel = xAxisData.value[params.data[0]] || params.data[0]
        const yLabel = yAxisData.value[params.data[1]] || params.data[1]
        const value = params.data[2]
        return `${xLabel} - ${yLabel}<br/>相关性: ${value.toFixed(3)}`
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
      height: '100%',
      top: '10%',
      right: '80px'
    },
    xAxis: {
      type: 'category',
      data: xAxisData.value,
      splitArea: {
        show: true
      },
      axisLabel: {
        rotate: 45,
        color: '#e0e0e0'
      }
    },
    yAxis: {
      type: 'category',
      data: yAxisData.value,
      splitArea: {
        show: true
      },
      axisLabel: {
        color: '#e0e0e0'
      }
    },
    visualMap: {
      min: valueRange.value.min,
      max: valueRange.value.max,
      calculable: true,
      orient: 'vertical',
      right: '10px',
      top: 'center',
      inRange: {
        color: getColorScheme()
      },
      textStyle: {
        color: '#e0e0e0'
      }
    },
    series: [{
      name: '相关性',
      type: 'heatmap',
      data: heatmapData.value,
      label: {
        show: config.value.show_values || false,
        color: '#000'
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

// 获取颜色方案
const getColorScheme = () => {
  // 优先使用后端返回的颜色配置
  if (colorConfig.value && colorConfig.value.length > 0) {
    return colorConfig.value
  }

  const scheme = config.value.color_scheme || 'RdBu_r'

  // 预定义的颜色方案
  const colorSchemes = {
    'RdBu_r': ['#d73027', '#f46d43', '#fdae61', '#fee08b', '#e6f598', '#abdda4', '#66c2a5', '#3288bd'],
    'viridis': ['#440154', '#482777', '#3f4a8a', '#31678e', '#26838f', '#1f9d8a', '#6cce5a', '#b6de2b', '#fee825'],
    'plasma': ['#0d0887', '#5302a3', '#8b0aa5', '#b83289', '#db5c68', '#f48849', '#febd2a', '#f0f921'],
    'coolwarm': ['#3b4cc0', '#6788ee', '#9bb8ff', '#c9d7f0', '#ddd9d9', '#f0c7c7', '#ff9999', '#ee6677', '#cc3311']
  }

  return colorSchemes[scheme] || colorSchemes['RdBu_r']
}

// 调整图表大小
const resizeChart = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

// 刷新图表
const refreshChart = async () => {
  if (isRefreshing.value) return

  isRefreshing.value = true
  try {
    // 销毁现有图表
    if (chartInstance) {
      chartInstance.dispose()
      chartInstance = null
    }

    // 等待一小段时间确保DOM更新
    await nextTick()

    // 重新初始化图表
    initChart()
  } catch (error) {
    console.error('刷新图表失败:', error)
  } finally {
    // 延迟一点时间显示刷新效果
    setTimeout(() => {
      isRefreshing.value = false
    }, 500)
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
  })

  // 监听窗口大小变化
  window.addEventListener('resize', resizeChart)

  // 监听全屏状态变化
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
    const container = chartRef.value.closest('.heatmap-container')
    if (container) {
      resizeObserver.observe(container)
    }
  }
})

// 组件卸载
onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }

  // 清理ResizeObserver
  if (resizeObserver) {
    clearTimeout(resizeObserver.timer)
    resizeObserver.disconnect()
    resizeObserver = null
  }

  window.removeEventListener('resize', resizeChart)
  document.removeEventListener('fullscreenchange', handleFullscreenChange)
})
</script>

<style scoped>
.heatmap-container {
  background: #1a1a1a;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  margin: 16px 0;
  width: 100%;
  min-width: 300px;
  resize: horizontal;
}

.heatmap-header {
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

.heatmap-header h3 {
  margin: 0;
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
}

.heatmap-info {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #cccccc;
}

.heatmap-wrapper {
  background: #1a1a1a;
  padding: 16px;
  width: 100%;
  overflow: hidden;
}

.echarts-container {
  width: 100%;
  height: 400px;
  min-height: 300px;
  min-width: 250px;
  transition: all 0.3s ease;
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
.heatmap-container:fullscreen {
  background: #1a1a1a;
  padding: 20px;
  overflow: auto !important;
  height: 100vh !important;
  width: 100vw !important;
}

.heatmap-container:fullscreen .echarts-container {
  height: calc(100vh - 300px);
  min-height: 400px;
  padding: 10px;
  overflow: visible !important;
}

.heatmap-container:fullscreen .header-actions {
  gap: 12px;
}
</style>