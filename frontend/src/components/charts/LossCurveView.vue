<template>
  <div class="loss-curve-container">
    <div class="loss-curve-header">
      <div class="header-top">
        <h3>{{ chartTitle }}</h3>
        <div class="header-actions">
          <el-button type="primary" size="small" :icon="RefreshIcon" @click="refreshChart" :loading="isRefreshing"
            circle title="刷新图表" />
          <el-button type="primary" size="small" :icon="isFullscreen ? ExitFullscreenIcon : FullscreenIcon"
            @click="toggleFullscreen" circle :title="isFullscreen ? '退出全屏' : '全屏显示'" />
        </div>
      </div>
      <div class="loss-curve-info" v-if="trainingInfo">
        <span>训练轮数: {{ trainingInfo.epochs }}</span>
        <span>最小损失: {{ trainingInfo.minLoss }}</span>
        <span>最终损失: {{ trainingInfo.finalLoss }}</span>
      </div>
    </div>

    <div class="loss-curve-wrapper">
      <div ref="chartRef" class="echarts-container"></div>
    </div>

    <div v-if="statistics" class="statistics">
      <h4>统计信息</h4>
      <div class="stats-grid">
        <div v-for="(stat, key) in formattedStatistics" :key="key" class="stat-item">
          <span class="stat-label">{{ stat.label }}:</span>
          <span class="stat-value">{{ stat.value }}</span>
        </div>
      </div>
    </div>

    <!-- 损失数据详细表格 -->
    <div v-if="lossData && lossData.length > 0" class="loss-details">
      <h4>损失详情</h4>
      <el-table :data="lossData" size="small" stripe style="width: 100%" max-height="400">
        <el-table-column prop="epoch" label="轮次" width="100" />
        <el-table-column prop="loss" label="损失值" width="150">
          <template #default="scope">
            {{ scope.row.loss.toFixed(6) }}
          </template>
        </el-table-column>
        <el-table-column label="相对最小值">
          <template #default="scope">
            <div class="loss-comparison">
              <span :class="{ 'min-loss': scope.row.loss === minLoss }">
                {{ ((scope.row.loss / minLoss - 1) * 100).toFixed(2) }}%
              </span>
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

// 损失曲线数据
const chartData = computed(() => {
  return props.executionData?.chart_data || {}
})

// 轮次数据
const epochs = computed(() => {
  return chartData.value?.epochs || []
})

// 损失数据
const losses = computed(() => {
  return chartData.value?.losses || []
})

// 配置信息
const config = computed(() => {
  return props.executionData?.chart_config || {}
})

// 图表标题
const chartTitle = computed(() => {
  return props.executionData?.chart_data?.title || '损失曲线图'
})

// 最小损失
const minLoss = computed(() => {
  return chartData.value?.min_loss || Math.min(...losses.value)
})

// 最大损失
const maxLoss = computed(() => {
  return chartData.value?.max_loss || Math.max(...losses.value)
})

// 最终损失
const finalLoss = computed(() => {
  return chartData.value?.final_loss || losses.value[losses.value.length - 1] || 0
})

// 训练信息
const trainingInfo = computed(() => {
  if (!epochs.value.length || !losses.value.length) return null

  return {
    epochs: epochs.value.length,
    minLoss: minLoss.value.toFixed(4),
    finalLoss: finalLoss.value.toFixed(4)
  }
})

// 统计信息
const statistics = computed(() => {
  return props.executionData?.statistics || null
})

// 格式化统计信息
const formattedStatistics = computed(() => {
  if (!statistics.value) return {}

  return {
    total_epochs: {
      label: '总轮数',
      value: epochs.value.length
    },
    min_loss: {
      label: '最小损失',
      value: minLoss.value.toFixed(6)
    },
    max_loss: {
      label: '最大损失',
      value: maxLoss.value.toFixed(6)
    },
    final_loss: {
      label: '最终损失',
      value: finalLoss.value.toFixed(6)
    },
    improvement: {
      label: '改善程度',
      value: `${((1 - finalLoss.value / maxLoss.value) * 100).toFixed(2)}%`
    }
  }
})

// 表格数据
const lossData = computed(() => {
  if (!epochs.value.length || !losses.value.length) return []

  return epochs.value.map((epoch, index) => ({
    epoch: epoch,
    loss: losses.value[index]
  }))
})

// 初始化图表
const initChart = () => {
  if (!chartRef.value || !epochs.value.length || !losses.value.length) return

  chartInstance = echarts.init(chartRef.value)

  const option = {
    title: {
      text: chartTitle.value,
      left: 'center',
      textStyle: {
        color: '#ffffff',
        fontSize: 16
      }
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      borderColor: '#777',
      textStyle: {
        color: '#fff'
      },
      formatter: function (params) {
        const point = params[0]
        return `轮次: ${point.name}<br/>损失: ${point.value.toFixed(6)}`
      }
    },
    grid: {
      left: '10%',
      right: '10%',
      bottom: '15%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: epochs.value,
      name: 'Epoch',
      nameLocation: 'middle',
      nameGap: 30,
      axisLabel: {
        color: '#ffffff'
      },
      nameTextStyle: {
        color: '#ffffff'
      },
      axisLine: {
        lineStyle: {
          color: '#ffffff'
        }
      }
    },
    yAxis: {
      type: 'value',
      name: 'Loss',
      nameLocation: 'middle',
      nameGap: 50,
      axisLabel: {
        color: '#ffffff',
        formatter: function (value) {
          return value.toFixed(4)
        }
      },
      nameTextStyle: {
        color: '#ffffff'
      },
      axisLine: {
        lineStyle: {
          color: '#ffffff'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#444'
        }
      }
    },
    series: [{
      name: '损失',
      type: 'line',
      data: losses.value,
      smooth: true,
      lineStyle: {
        color: '#409EFF',
        width: 2
      },
      itemStyle: {
        color: '#409EFF'
      },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [{
            offset: 0,
            color: 'rgba(64, 158, 255, 0.3)'
          }, {
            offset: 1,
            color: 'rgba(64, 158, 255, 0.1)'
          }]
        }
      },
      markPoint: {
        data: [
          {
            type: 'min',
            name: '最小值',
            itemStyle: {
              color: '#67C23A'
            }
          }
        ]
      }
    }]
  }

  chartInstance.setOption(option)
}

// 刷新图表
const refreshChart = async () => {
  isRefreshing.value = true
  try {
    await nextTick()
    if (chartInstance) {
      chartInstance.dispose()
    }
    initChart()
  } finally {
    isRefreshing.value = false
  }
}

// 全屏功能
const toggleFullscreen = async () => {
  const container = chartRef.value?.closest('.loss-curve-container')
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

// 监听数据变化
watch([epochs, losses], () => {
  nextTick(() => {
    initChart()
  })
}, { deep: true })

// 组件挂载
onMounted(() => {
  nextTick(() => {
    initChart()

    // 监听窗口大小变化
    resizeObserver = new ResizeObserver(() => {
      if (chartInstance) {
        chartInstance.resize()
      }
    })

    if (chartRef.value) {
      resizeObserver.observe(chartRef.value)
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
  }
  document.removeEventListener('fullscreenchange', handleFullscreenChange)
})
</script>

<style scoped>
.loss-curve-container {
  background: #1a1a1a;
  border-radius: 8px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.loss-curve-header {
  padding: 16px;
  background: #2a2a2a;
  border-bottom: 1px solid #333;
}

.header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.header-top h3 {
  margin: 0;
  color: #ffffff;
  font-size: 18px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.loss-curve-info {
  display: flex;
  gap: 20px;
  font-size: 12px;
  color: #cccccc;
}

.loss-curve-wrapper {
  flex: 1;
  padding: 16px;
  background: #1a1a1a;
  min-height: 400px;
}

.echarts-container {
  width: 100%;
  height: 100%;
  min-height: 400px;
}

.statistics {
  padding: 16px;
  background: #2a2a2a;
  border-top: 1px solid #333;
}

.statistics h4 {
  margin: 0 0 12px 0;
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  padding: 12px;
  background: #333;
  border-radius: 6px;
}

.stat-label {
  color: #cccccc;
  font-size: 14px;
}

.stat-value {
  color: #ffffff;
  font-size: 14px;
  font-weight: 600;
}

.loss-details {
  padding: 16px;
  background: #2a2a2a;
  border-top: 1px solid #333;
}

.loss-details h4 {
  margin: 0 0 12px 0;
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
}

.loss-comparison {
  display: flex;
  align-items: center;
}

.min-loss {
  color: #67C23A;
  font-weight: bold;
}

/* Element Plus 表格样式覆盖 */
:deep(.el-table) {
  background-color: #333 !important;
  color: #ffffff !important;
}

:deep(.el-table__header) {
  background-color: #444 !important;
}

:deep(.el-table th) {
  background-color: #444 !important;
  color: #ffffff !important;
  border-color: #555 !important;
}

:deep(.el-table td) {
  background-color: #333 !important;
  color: #ffffff !important;
  border-color: #555 !important;
}

:deep(.el-table--striped .el-table__body tr.el-table__row--striped td) {
  background-color: #3a3a3a !important;
}

:deep(.el-table__body tr:hover > td) {
  background-color: #404040 !important;
}

/* 全屏模式样式 */
.loss-curve-container:fullscreen {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 9999;
  background: #1a1a1a !important;
  padding: 20px;
  overflow: auto !important;
  height: 100vh !important;
  width: 100vw !important;
  margin: 0;
  border-radius: 0;
}

.loss-curve-container:fullscreen .loss-curve-wrapper {
  height: calc(100vh - 300px) !important;
  min-height: 400px !important;
  padding: 10px;
  overflow: visible !important;
}

.loss-curve-container:fullscreen .echarts-container {
  height: 100% !important;
  min-height: 400px !important;
  overflow: visible !important;
}

.loss-curve-container:fullscreen .header-actions {
  gap: 12px;
}

/* 通用全屏样式 */
:fullscreen {
  background: #1a1a1a !important;
  padding: 20px;
  overflow: auto !important;
  height: 100vh !important;
  width: 100vw !important;
}

:fullscreen .loss-curve-container {
  height: 100% !important;
  overflow-y: auto !important;
  max-height: none !important;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-top {
    flex-direction: column;
    align-items: flex-start;
    gap: 8px;
  }

  .loss-curve-info {
    flex-wrap: wrap;
    gap: 8px;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .loss-curve-wrapper {
    min-height: 300px;
  }

  .echarts-container {
    min-height: 300px;
  }
}
</style>