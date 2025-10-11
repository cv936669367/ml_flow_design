<template>
  <div class="roc-curve-container">
    <div class="roc-curve-header">
      <div class="header-top">
        <h3>{{ chartTitle }}</h3>
        <div class="header-actions">
          <el-button type="primary" size="small" :icon="RefreshIcon" @click="refreshChart" :loading="isRefreshing"
            circle title="刷新图表" />
          <el-button type="primary" size="small" :icon="isFullscreen ? ExitFullscreenIcon : FullscreenIcon"
            @click="toggleFullscreen" circle :title="isFullscreen ? '退出全屏' : '全屏显示'" />
        </div>
      </div>
      <div class="roc-curve-info" v-if="rocInfo">
        <span>分类类型: {{ rocInfo.classType }}</span>
        <span v-if="rocInfo.auc">AUC: {{ rocInfo.auc }}</span>
        <span v-if="rocInfo.classes">类别数: {{ rocInfo.classes }}</span>
      </div>
    </div>

    <div class="roc-curve-wrapper">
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

    <!-- AUC详细表格 -->
    <div v-if="aucData && aucData.length > 0" class="auc-details">
      <h4>AUC详情</h4>
      <el-table :data="aucData" size="small" stripe style="width: 100%" max-height="400">
        <el-table-column prop="class" label="类别" width="150" />
        <el-table-column prop="auc" label="AUC值" width="150">
          <template #default="scope">
            {{ scope.row.auc.toFixed(4) }}
          </template>
        </el-table-column>
        <el-table-column label="性能评级">
          <template #default="scope">
            <div class="auc-rating">
              <span :class="getAucRatingClass(scope.row.auc)">
                {{ getAucRating(scope.row.auc) }}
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

// ROC曲线数据
const chartData = computed(() => {
  return props.executionData?.chart_data || {}
})

// 配置信息
const config = computed(() => {
  return props.executionData?.chart_config || {}
})

// 图表标题
const chartTitle = computed(() => {
  return chartData.value?.title || 'ROC曲线'
})

// ROC信息
const rocInfo = computed(() => {
  if (!chartData.value) return null

  const info = {
    classType: chartData.value.is_multiclass ? '多分类' : '二分类'
  }

  if (chartData.value.auc !== undefined) {
    info.auc = chartData.value.auc.toFixed(4)
  }

  if (chartData.value.class_names) {
    info.classes = chartData.value.class_names.length
  }

  return info
})

// 统计信息
const statistics = computed(() => {
  return props.executionData?.statistics || null
})

// 格式化统计信息
const formattedStatistics = computed(() => {
  if (!statistics.value) return {}

  const stats = {}
  
  if (chartData.value.auc !== undefined) {
    stats.auc = {
      label: 'AUC',
      value: chartData.value.auc.toFixed(4)
    }
  }

  if (chartData.value.is_multiclass && chartData.value.class_aucs) {
    stats.avg_auc = {
      label: '平均AUC',
      value: (Object.values(chartData.value.class_aucs).reduce((a, b) => a + b, 0) / Object.keys(chartData.value.class_aucs).length).toFixed(4)
    }
  }

  if (chartData.value.class_names) {
    stats.num_classes = {
      label: '类别数量',
      value: chartData.value.class_names.length
    }
  }

  return stats
})

// AUC表格数据
const aucData = computed(() => {
  if (!chartData.value.class_aucs) return []

  return Object.entries(chartData.value.class_aucs).map(([className, auc]) => ({
    class: className,
    auc: auc
  }))
})

// AUC评级
const getAucRating = (auc) => {
  if (auc >= 0.9) return '优秀'
  if (auc >= 0.8) return '良好'
  if (auc >= 0.7) return '一般'
  if (auc >= 0.6) return '较差'
  return '很差'
}

const getAucRatingClass = (auc) => {
  if (auc >= 0.9) return 'excellent'
  if (auc >= 0.8) return 'good'
  if (auc >= 0.7) return 'fair'
  if (auc >= 0.6) return 'poor'
  return 'very-poor'
}

// 初始化图表
const initChart = () => {
  if (!chartRef.value || !chartData.value) return
  
  // 检查是否有有效的ROC数据
  const hasValidData = chartData.value.is_multiclass 
    ? (chartData.value.class_fprs && chartData.value.class_tprs && Object.keys(chartData.value.class_fprs).length > 0)
    : (chartData.value.fpr && chartData.value.tpr)
  
  if (!hasValidData) return

  chartInstance = echarts.init(chartRef.value)

  const series = []

  if (chartData.value.is_multiclass) {
    // 多分类ROC曲线
    if (chartData.value.class_names && chartData.value.class_fprs && chartData.value.class_tprs) {
      chartData.value.class_names.forEach((className, index) => {
        const fpr = chartData.value.class_fprs[className] || []
        const tpr = chartData.value.class_tprs[className] || []
        const auc = chartData.value.class_aucs ? chartData.value.class_aucs[className] : null
        
        const data = fpr.map((f, i) => [f, tpr[i]])
        
        series.push({
          name: `${className} (AUC=${auc ? auc.toFixed(3) : 'N/A'})`,
          type: 'line',
          data: data,
          smooth: false,
          lineStyle: {
            width: 2
          },
          symbol: 'none'
        })
      })
    }
  } else {
    // 二分类ROC曲线
    const fpr = chartData.value.fpr || []
    const tpr = chartData.value.tpr || []
    const auc = chartData.value.auc
    
    const data = fpr.map((f, i) => [f, tpr[i]])
    
    series.push({
      name: `ROC曲线 (AUC=${auc ? auc.toFixed(3) : 'N/A'})`,
      type: 'line',
      data: data,
      smooth: false,
      lineStyle: {
        color: '#409EFF',
        width: 2
      },
      symbol: 'none'
    })
  }

  // 添加对角线（随机分类器）
  if (chartData.value.show_diagonal !== false) {
    series.push({
      name: '随机分类器',
      type: 'line',
      data: [[0, 0], [1, 1]],
      lineStyle: {
        color: '#909399',
        width: 1,
        type: 'dashed'
      },
      symbol: 'none'
    })
  }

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
        let result = ''
        params.forEach(param => {
          if (param.seriesName !== '随机分类器') {
            result += `${param.seriesName}<br/>FPR: ${param.value[0].toFixed(3)}<br/>TPR: ${param.value[1].toFixed(3)}<br/>`
          }
        })
        return result
      }
    },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 20,
      textStyle: {
        color: '#ffffff'
      }
    },
    grid: {
      left: '10%',
      right: '25%',
      bottom: '15%',
      top: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: 'False Positive Rate',
      nameLocation: 'middle',
      nameGap: 30,
      min: 0,
      max: 1,
      axisLabel: {
        color: '#ffffff',
        formatter: function (value) {
          return value.toFixed(1)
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
    yAxis: {
      type: 'value',
      name: 'True Positive Rate',
      nameLocation: 'middle',
      nameGap: 50,
      min: 0,
      max: 1,
      axisLabel: {
        color: '#ffffff',
        formatter: function (value) {
          return value.toFixed(1)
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
    series: series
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
      chartInstance = null
    }
    initChart()
  } finally {
    isRefreshing.value = false
  }
}

// 全屏功能
const toggleFullscreen = async () => {
  const container = chartRef.value?.closest('.roc-curve-container')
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
watch(() => props.executionData, () => {
  nextTick(() => {
    if (chartInstance) {
      chartInstance.dispose()
      chartInstance = null
    }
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
.roc-curve-container {
  background: #1a1a1a;
  border-radius: 8px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.roc-curve-header {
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

.roc-curve-info {
  display: flex;
  gap: 20px;
  font-size: 12px;
  color: #cccccc;
}

.roc-curve-wrapper {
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

.auc-details {
  padding: 16px;
  background: #2a2a2a;
  border-top: 1px solid #333;
}

.auc-details h4 {
  margin: 0 0 12px 0;
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
}

.auc-rating .excellent {
  color: #67C23A;
  font-weight: bold;
}

.auc-rating .good {
  color: #409EFF;
  font-weight: bold;
}

.auc-rating .fair {
  color: #E6A23C;
  font-weight: bold;
}

.auc-rating .poor {
  color: #F56C6C;
  font-weight: bold;
}

.auc-rating .very-poor {
  color: #F56C6C;
  font-weight: bold;
}

/* 全屏模式样式 */
.roc-curve-container:fullscreen {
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

.roc-curve-container:fullscreen .roc-curve-wrapper {
  height: calc(100vh - 300px) !important;
  min-height: 400px !important;
  padding: 10px;
  overflow: visible !important;
}

.roc-curve-container:fullscreen .echarts-container {
  height: 100% !important;
  min-height: 400px !important;
  overflow: visible !important;
}

.roc-curve-container:fullscreen .header-actions {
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

:fullscreen .roc-curve-container {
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

  .roc-curve-info {
    flex-wrap: wrap;
    gap: 8px;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .roc-curve-wrapper {
    min-height: 300px;
  }

  .echarts-container {
    min-height: 300px;
  }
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
</style>