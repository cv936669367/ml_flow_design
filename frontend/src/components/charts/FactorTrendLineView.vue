<template>
  <div class="factor-trend-line-view">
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
        <span>因子数量: {{ factorColumns.length }}</span>
        <span>数据点数: {{ chartData.time_axis?.length || 0 }}</span>
        <span v-if="viewInfo.start_row && viewInfo.end_row">数据范围: 第{{ viewInfo.start_row }}-{{ viewInfo.end_row
          }}行</span>
      </div>
    </div>

    <!-- 矩阵式图表容器 -->
    <div class="matrix-chart-container">
      <div ref="chartRef" class="chart-container"></div>
    </div>

    <!-- 统计信息面板 -->
    <div class="statistics-panel" v-if="statistics && Object.keys(statistics).length > 0">
      <h4>统计信息</h4>
      <div class="stats-grid">
        <div v-for="(stat, factor) in statistics" :key="factor" class="stat-item">
          <div class="stat-header">{{ factor }}</div>
          <div class="stat-content">
            <div class="stat-row">
              <span class="stat-label">数据点数:</span>
              <span class="stat-value">{{ stat.count }}</span>
            </div>
            <div class="stat-row" v-if="stat.mean !== null">
              <span class="stat-label">均值:</span>
              <span class="stat-value">{{ formatNumber(stat.mean) }}</span>
            </div>
            <div class="stat-row" v-if="stat.std !== null">
              <span class="stat-label">标准差:</span>
              <span class="stat-value">{{ formatNumber(stat.std) }}</span>
            </div>
            <div class="stat-row" v-if="stat.min !== null && stat.max !== null">
              <span class="stat-label">范围:</span>
              <span class="stat-value">{{ formatNumber(stat.min) }} ~ {{ formatNumber(stat.max) }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 配置信息 -->
    <div class="config-info" v-if="chartConfig">
      <h4>图表配置</h4>
      <div class="config-grid">
        <div class="config-item">
          <span class="config-label">时间轴:</span>
          <span class="config-value">数据索引</span>
        </div>
        <div class="config-item">
          <span class="config-label">因子列:</span>
          <span class="config-value">{{ chartConfig.factor_columns?.join(', ') }}</span>
        </div>
        <div class="config-item">
          <span class="config-label">图表类型:</span>
          <span class="config-value">{{ chartConfig.chart_type }}</span>
        </div>
        <div class="config-item">
          <span class="config-label">显示数据点:</span>
          <span class="config-value">{{ chartConfig.show_points ? '是' : '否' }}</span>
        </div>
        <div class="config-item">
          <span class="config-label">平滑曲线:</span>
          <span class="config-value">{{ chartConfig.smooth_curve ? '是' : '否' }}</span>
        </div>
        <div class="config-item">
          <span class="config-label">颜色方案:</span>
          <span class="config-value">{{ chartConfig.color_scheme }}</span>
        </div>
      </div>
    </div>

    <!-- 详细数据表格 -->
    <div class="data-table" v-if="tableData && tableData.length > 0">
      <h4>详细数据 (共 {{ tableData.length }} 行数据)</h4>
      <el-table :data="tableData" stripe border size="small" max-height="400" style="width: 100%" :header-cell-style="{
        backgroundColor: '#444',
        color: '#ffffff',
        textAlign: 'center',
        fontWeight: 'bold'
      }" :cell-style="{
        backgroundColor: '#333',
        color: '#ffffff',
        textAlign: 'center'
      }">
        <el-table-column prop="time" label="数据点" width="100" fixed="left" align="center" :header-align="'center'">
          <template #default="{ $index }">
            <span class="time-index">{{ $index + 1 }}</span>
          </template>
        </el-table-column>
        <el-table-column v-for="(factor, index) in factorColumns" :key="`factor-${index}-${factor}`" :prop="factor"
          :label="factor" width="120" align="right" :header-align="'center'" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row[factor] !== null && row[factor] !== undefined" class="factor-value">
              {{ formatNumber(row[factor]) }}
            </span>
            <span v-else class="null-value">-</span>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import * as echarts from 'echarts'
import { ref, computed, onMounted, onBeforeUnmount, watch, nextTick, defineEmits } from 'vue'
import { Refresh as RefreshIcon, FullScreen as FullscreenIcon, Aim as ExitFullscreenIcon } from '@element-plus/icons-vue'
// Props
const props = defineProps({
  executionData: {
    type: Object,
    required: true
  }
})
const chartData = computed(() => {
  return props.executionData?.chart_data || {}
})

const chartConfig = computed(() => {
  return props.executionData?.chart_config || {}
})

const factorColumns = computed(() => {
  return chartConfig.value?.factor_columns || []
})

// 动态计算图表高度
const matrixChartHeight = computed(() => {
  const factorCount = factorColumns.value.length
  if (factorCount === 0) return '300px'

  const cols = 3
  const rows = Math.ceil(factorCount / cols)
  // 每个图表高度150px，加上标题和间距
  const baseHeight = 80 // 标题和间距
  const chartHeight = rows * 60
  return `${baseHeight + chartHeight}px`
})
const chartTitle = computed(() => {
  const factorCount = factorColumns.value.length
  const dataPoints = chartData.value.time_axis?.length || 0
  return `因子趋势矩阵图 (${factorCount}个因子, ${dataPoints}个数据点)`
})
const statistics = computed(() => {
  return props.executionData?.statistics || {}
})

const viewInfo = computed(() => {
  return props.executionData?.view_info || {}
})

const colorPalette = computed(() => {
  const scheme = chartConfig.value?.color_scheme || 'default'
  const palettes = {
    default: ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de', '#3ba272', '#fc8452', '#9a60b4', '#ea7ccc'],
    blue: ['#1f77b4', '#aec7e8', '#ff7f0e', '#ffbb78', '#2ca02c', '#98df8a', '#d62728', '#ff9896', '#9467bd'],
    green: ['#2ca02c', '#98df8a', '#1f77b4', '#aec7e8', '#ff7f0e', '#ffbb78', '#d62728', '#ff9896', '#9467bd'],
    warm: ['#ff7f0e', '#ffbb78', '#d62728', '#ff9896', '#2ca02c', '#98df8a', '#1f77b4', '#aec7e8', '#9467bd']
  }
  return palettes[scheme] || palettes.default
})

// Emits
const emit = defineEmits(['chart-refreshed'])

// Reactive data
const chartRef = ref(null)
const isRefreshing = ref(false)
const isFullscreen = ref(false)
let chartInstance = null
let resizeObserver = null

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

// 添加表格数据计算属性
const tableData = computed(() => {
  if (!chartData.value.time_axis || !chartData.value.series) {
    return []
  }

  const timeAxis = chartData.value.time_axis
  const series = chartData.value.series

  return timeAxis.map((time, index) => {
    const row = { time }
    series.forEach(s => {
      row[s.name] = s.data[index]
    })
    return row
  })
})

// 格式化数字的方法
const formatNumber = (value) => {
  if (value === null || value === undefined) {
    return '-'
  }
  if (typeof value === 'number') {
    if (Math.abs(value) >= 1000000) {
      return (value / 1000000).toFixed(2) + 'M'
    } else if (Math.abs(value) >= 1000) {
      return (value / 1000).toFixed(2) + 'K'
    } else if (Math.abs(value) < 0.01 && value !== 0) {
      return value.toExponential(2)
    } else {
      return value.toFixed(4)
    }
  }
  return String(value)
}
// 刷新图表方法
const refreshChart = async () => {
  isRefreshing.value = true
  try {
    // 模拟刷新延迟
    await new Promise(resolve => setTimeout(resolve, 500))

    // 安全地重新初始化图表
    try {
      if (chartInstance) {
        chartInstance.dispose()
        chartInstance = null
      }
    } catch (disposeError) {
      console.warn('图表dispose失败:', disposeError)
      chartInstance = null
    }

    await nextTick()
    initChart()

    // 触发自定义事件，通知父组件刷新完成
    emit('chart-refreshed')
  } catch (error) {
    console.error('刷新图表失败:', error)
  } finally {
    isRefreshing.value = false
  }
}

let x = ['1', '2']
// 矩阵维度数据
const _matrixDimensionData = {
  x: x,
  y: Array.from({ length: props.executionData.chart_data.series.length / x.length }, (_, i) => ({ value: `${i}` }))
}


// 辅助函数
function makeId(xidx, yidx) {
  return `${xidx}|${yidx}`
}

function eachMatrixCell(cb) {
  _matrixDimensionData.y.forEach((yvalItem, yidx) => {
    const yval = yvalItem.value
    _matrixDimensionData.x.forEach((xval, xidx) => {
      cb(xval, yval, xidx, yidx)
    })
  })
}

function generateFakeSeriesData(xval, yval, xidx, yidx) {
  const seriesIdx = yval * x.length + Number(xval)
  return props?.executionData?.chart_data?.series?.[seriesIdx - 1]?.data?.map((item, index) => ([index, item])) || []
}

// 获取series名称
function getSeriesName(xval, yval, xidx, yidx) {
  const seriesIdx = yval * x.length + Number(xval)
  const series = props?.executionData?.chart_data?.series?.[seriesIdx - 1]
  return series?.name || `因子${seriesIdx}`
}

// 初始化图表
const initChart = () => {
  if (chartRef.value) {
    chartInstance = echarts.init(chartRef.value, 'dark')

    const option = {
      matrix: {
        x: {
          data: _matrixDimensionData.x,
          levelSize: 40,
          label: {
            fontSize: 16,
            color: '#555'
          }
        },
        y: {
          data: _matrixDimensionData.y,
          levelSize: 70,
          label: {
            fontSize: 14,
            color: '#777'
          }
        },
        corner: {
          data: [
            {
              coord: [-1, -1],
              value: '-'
            }
          ],
          label: {
            fontSize: 16,
            color: '#777'
          }
        },
        top: 30,
        bottom: 80,
        width: '90%',
        left: 'center'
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
        trigger: 'axis',
        // axisPointer: {
        //   type: 'line',
        //   link: { xAxisIndex: 'all' },
        //   label: {
        //     backgroundColor: '#6a7985'
        //   }
        // },
        backgroundColor: 'rgba(50, 50, 50, 0.9)',
        borderColor: '#777',
        borderWidth: 1,
        textStyle: {
          color: '#fff',
          fontSize: 12
        },
        formatter: function (params) {
          if (!params || params.length === 0) return ''

          const dataIndex = params[0].dataIndex
          let result = `<div style="margin-bottom: 8px; padding-bottom: 5px; border-bottom: 1px solid #666; font-weight: bold; color: #fff;">
            <span style="font-size: 14px;">数据点: ${dataIndex + 1}</span>
          </div>`

          // 按照图表位置分组显示
          const groupedParams = {}
          params.forEach((param) => {
            const seriesName = param.seriesName || `序列${param.seriesIndex + 1}`
            if (!groupedParams[seriesName]) {
              groupedParams[seriesName] = []
            }
            groupedParams[seriesName].push(param)
          })

          Object.keys(groupedParams).forEach((seriesName) => {
            const paramGroup = groupedParams[seriesName]
            const param = paramGroup[0] // 每个series只有一个数据点
            const value = param.value[1]
            const color = param.color

            result += `<div style="margin: 4px 0; padding: 3px 0; display: flex; align-items: center; justify-content: space-between;">
              <div style="display: flex; align-items: center;">
                <span style="display: inline-block; width: 12px; height: 12px; background-color: ${color}; border-radius: 50%; margin-right: 8px; border: 1px solid #fff;"></span>
                <span style="font-weight: 500; color: #fff; font-size: 13px;">${seriesName}</span>
              </div>
              <span style="font-family: 'Monaco', 'Menlo', monospace; font-size: 12px; color: #fff; font-weight: bold;">
                ${typeof value === 'number' ? value.toFixed(4) : (value || '-')}
              </span>
            </div>`
          })

          return `<div style="min-width: 200px; max-width: 300px;">${result}</div>`
        }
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
        }
      ],
      grid: [],
      xAxis: [],
      yAxis: [],
      series: []
    }

    eachMatrixCell((xval, yval, xidx, yidx) => {
      const id = makeId(xidx, yidx)
      const seriesIndex = yidx * _matrixDimensionData.x.length + xidx
      const color = colorPalette.value[seriesIndex % colorPalette.value.length]

      option.grid.push({
        id: id,
        coordinateSystem: 'matrix',
        coord: [xval, yval],
        top: 10,
        bottom: 10,
        left: 'center',
        width: '90%',
        containLabel: true
      })
      option.xAxis.push({
        type: 'category',
        id: id,
        gridId: id,
        scale: true,
        axisTick: { show: false },
        axisLabel: { show: false },
        axisLine: { show: false },
        splitLine: { show: false }
      })
      option.yAxis.push({
        id: id,
        gridId: id,
        interval: Number.MAX_SAFE_INTEGER,
        scale: true,
        axisLabel: {
          showMaxLabel: true,
          fontSize: 9
        },
        axisLine: { show: false },
        axisTick: { show: false }
      })
      option.series.push({
        name: getSeriesName(xval, yval, xidx, yidx),
        xAxisId: id,
        yAxisId: id,
        type: 'line',
        symbol: 'none',
        lineStyle: {
          lineWidth: 1,
          color: color
        },
        itemStyle: {
          color: color
        },
        data: generateFakeSeriesData(xval, yval, xidx, yidx)
      })
    })

    option && chartInstance.setOption(option)
  }
}

// 调整图表大小
const resizeChart = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

// 处理窗口大小变化（保持向后兼容）
const handleResize = () => {
  resizeChart()
}

// 生命周期钩子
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
    const container = chartRef.value.closest('.factor-trend-line-view')
    if (container) {
      resizeObserver.observe(container)
    }
  }
})

onBeforeUnmount(() => {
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
// Watchers
watch(
  () => props.executionData,
  (newData) => {
    initChart()
  },
  { deep: true }
)
</script>

<style scoped>
.factor-trend-line-view {
  width: 100%;
  background: #1a1a1a;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  margin: 16px 0;
  min-width: 300px;
  resize: horizontal;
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
  margin: 0;
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.chart-info {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #cccccc;
}

.matrix-chart-container {
  padding: 20px;
  background: #1a1a1a;
  width: 100%;
  overflow: hidden;
}

.chart-container {
  width: 100%;
  height: 600px;
  min-height: 400px;
  min-width: 250px;
  transition: all 0.3s ease;
}


.statistics-panel {
  padding: 20px;
  background: #2a2a2a;
  border-top: 1px solid #333;
}

.statistics-panel h4 {
  margin: 0 0 15px 0;
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 15px;
}

.stat-item {
  background: #333;
  border-radius: 6px;
  padding: 12px;
}

.stat-header {
  font-weight: 600;
  color: #5470c6;
  margin-bottom: 8px;
  font-size: 14px;
}

.stat-row {
  display: flex;
  justify-content: space-between;
  margin-bottom: 4px;
}

.stat-label {
  color: #cccccc;
  font-size: 12px;
}

.stat-value {
  color: #ffffff;
  font-size: 12px;
  font-weight: 500;
}

.config-info {
  padding: 20px;
  background: #2a2a2a;
  border-top: 1px solid #333;
}

.config-info h4 {
  margin: 0 0 15px 0;
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
}

.config-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 10px;
}

.config-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 12px;
  background: #333;
  border-radius: 4px;
}

.config-label {
  color: #cccccc;
  font-size: 12px;
}

.config-value {
  color: #ffffff;
  font-size: 12px;
  font-weight: 500;
  text-align: right;
  max-width: 60%;
  word-break: break-all;
}

.data-table {
  padding: 20px;
  background: #2a2a2a;
  border-top: 1px solid #333;
}

.data-table h4 {
  margin: 0 0 15px 0;
  color: #ffffff;
  font-size: 16px;
  font-weight: 600;
}

.null-value {
  color: #666;
  font-style: italic;
}

.time-index {
  font-weight: bold;
  color: #5470c6;
}

.factor-value {
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 11px;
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

:fullscreen .factor-trend-line-view {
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

:deep(.el-table__fixed) {
  background-color: #333 !important;
}

:deep(.el-table__fixed-header-wrapper) {
  background-color: #444 !important;
}
</style>