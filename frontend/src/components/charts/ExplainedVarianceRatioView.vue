<template>
  <div class="evr-container">
    <div class="header">
      <div class="header-top">
        <h3>{{ chartTitle }}</h3>
        <div class="header-actions">
          <el-radio-group v-model="selectedTarget" size="small" class="target-toggle">
            <el-radio-button label="X">X解释率</el-radio-button>
            <el-radio-button label="Y" :disabled="!hasY">Y解释率</el-radio-button>
          </el-radio-group>
          <!-- 新增：显示模式与R²缩放开关 -->
          <el-radio-group v-model="displayMode" size="small" class="mode-toggle" style="margin-right: 8px;">
            <el-radio-button label="EVR">解释率</el-radio-button>
            <el-radio-button label="R2">R²贡献</el-radio-button>
          </el-radio-group>
          <el-switch v-model="r2Scaled" :disabled="displayMode !== 'R2' || r2Score === null" inline-prompt active-text="R²缩放" inactive-text="归一化" />
          
          <el-button type="primary" size="small" :icon="RefreshIcon" @click="refreshChart" :loading="isRefreshing"
            circle title="刷新图表" />
          <el-button type="primary" size="small" :icon="isFullscreen ? ExitFullscreenIcon : FullscreenIcon"
            @click="toggleFullscreen" circle :title="isFullscreen ? '退出全屏' : '全屏显示'" />
        </div>
      </div>
      <div class="chart-info" v-if="viewInfo">
        <div class="info-item">
          <span class="info-label">模型类型</span>
          <span class="info-value">{{ viewInfo.model_type }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">成分数</span>
          <span class="info-value">{{ nComponents }}</span>
        </div>
        <div class="info-item" v-if="totalExplainedDisplay !== null">
          <span class="info-label">总解释率</span>
          <span class="info-value">{{ formatPercent(totalExplainedDisplay) }}</span>
        </div>
        <div class="info-item" v-if="r2Score !== null">
          <span class="info-label">R²</span>
          <span class="info-value">{{ formatPercent(r2Score) }}</span>
        </div>
        <div class="info-item">
          <span class="info-label">显示模式</span>
          <span class="info-value">{{ displayModeLabel }}</span>
        </div>
      </div>
    </div>

    <div class="chart-wrapper">
      <div ref="chartRef" class="chart-box"></div>
    </div>

    <div class="details" v-if="showDetails">
      <h4>详细数据</h4>

      <!-- 统计信息 -->
      <div v-if="formattedStatistics && Object.keys(formattedStatistics).length" class="statistics">
        <div class="stats-grid">
          <div v-for="(stat, key) in formattedStatistics" :key="key" class="stat-item">
            <span class="stat-label">{{ stat.label }}:</span>
            <span class="stat-value">{{ stat.value }}</span>
          </div>
        </div>
      </div>


      <el-table :data="tableRows" size="small" stripe style="width: 100%" max-height="300" class="details-table">
        <el-table-column prop="component" label="成分" width="120" />
        <el-table-column prop="ratio" label="解释率" width="160">
          <template #default="scope">
            {{ formatPercent(scope.row.ratio) }}
          </template>
        </el-table-column>
        <el-table-column v-if="showCumulative" prop="cumulative" label="累计解释率" width="180">
          <template #default="scope">
            {{ formatPercent(scope.row.cumulative) }}
          </template>
        </el-table-column>
        <el-table-column label="贡献条形图">
          <template #default="scope">
            <div class="ratio-bar">
              <div class="ratio-bar-fill" :style="{ width: ((scope.row.ratio || 0) / maxRatio * 100) + '%' }"></div>
              <span class="ratio-percentage">{{ ((scope.row.ratio || 0) / maxRatio * 100).toFixed(1) }}%</span>
            </div>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import * as echarts from 'echarts'
import { ref, computed, onMounted, onBeforeUnmount, watch, nextTick } from 'vue'
import { Refresh as RefreshIcon, FullScreen as FullscreenIcon, Aim as ExitFullscreenIcon } from '@element-plus/icons-vue'

const props = defineProps({
  executionData: {
    type: Object,
    required: true
  }
})

const chartRef = ref(null)
let chartInstance = null
let resizeObserver = null
const isRefreshing = ref(false)
const isFullscreen = ref(false)

const chartData = computed(() => props.executionData?.chart_data || {})
const chartConfig = computed(() => props.executionData?.chart_config || {})
const viewInfo = computed(() => props.executionData?.view_info || {})

// 目标切换：X/Y（仅EVR模式有效）
const selectedTarget = ref('X')
const hasY = computed(() => Array.isArray(chartData.value?.explained_variance_ratio_y) && chartData.value.explained_variance_ratio_y.length > 0)

// 模式与R²缩放
const displayMode = ref('EVR') // 'EVR' or 'R2'
const r2Scaled = ref(false)

// 新增统计与推荐读取（根据目标切换）
const statsX = computed(() => chartData.value?.statistics || null)
const statsY = computed(() => chartData.value?.statistics_y || null)

// 新增：显示累积解释率的判定，优先使用 chart_config，其次使用 view_info，最后回退到数据是否存在（按目标或模式切换）
const showCumulative = computed(() => {
  const cfg = chartConfig.value?.show_cumulative
  const vi = viewInfo.value?.show_cumulative
  if (cfg !== undefined) return cfg
  if (vi !== undefined) return vi
  const crX = chartData.value?.cumulative_ratio
  const crY = chartData.value?.cumulative_ratio_y
  const crR2 = chartData.value?.cumulative_r2
  const current = displayMode.value === 'R2' ? crR2 : (selectedTarget.value === 'Y' ? crY : crX)
  return Array.isArray(current) && current.length > 0
})

const components = computed(() => chartData.value?.components || [])
const ratiosX = computed(() => chartData.value?.explained_variance_ratio || [])
const ratiosY = computed(() => chartData.value?.explained_variance_ratio_y || [])
const cumulativeX = computed(() => chartData.value?.cumulative_ratio || [])
const cumulativeY = computed(() => chartData.value?.cumulative_ratio_y || [])

// R²相关字段
const r2Contributions = computed(() => chartData.value?.r2_contributions || [])
const cumulativeR2 = computed(() => chartData.value?.cumulative_r2 || [])
const r2Score = computed(() => chartData.value?.r2_score ?? null)

// 当前显示数据（根据模式与目标）
const ratios = computed(() => selectedTarget.value === 'Y' && hasY.value ? ratiosY.value : ratiosX.value)
const cumulative = computed(() => selectedTarget.value === 'Y' && hasY.value ? cumulativeY.value : cumulativeX.value)

const displayRatios = computed(() => {
  if (displayMode.value === 'R2') {
    const base = r2Contributions.value || []
    if (r2Scaled.value && r2Score.value !== null) return base.map((v) => (v || 0) * r2Score.value)
    return base
  }
  return ratios.value
})

const displayCumulative = computed(() => {
  if (displayMode.value === 'R2') {
    const base = cumulativeR2.value || []
    if (r2Scaled.value && r2Score.value !== null) return base.map((v) => (v || 0) * r2Score.value)
    return base
  }
  return cumulative.value
})

const nComponents = computed(() => chartData.value?.n_components || components.value.length || 0)
const totalExplainedX = computed(() => chartData.value?.total_variance_explained ?? (cumulativeX.value?.length ? cumulativeX.value[cumulativeX.value.length - 1] : null))
const totalExplainedY = computed(() => chartData.value?.total_variance_explained_y ?? (cumulativeY.value?.length ? cumulativeY.value[cumulativeY.value.length - 1] : null))
const totalExplained = computed(() => selectedTarget.value === 'Y' && hasY.value ? totalExplainedY.value : totalExplainedX.value)
const totalExplainedDisplay = computed(() => displayCumulative.value?.length ? displayCumulative.value[displayCumulative.value.length - 1] : (displayMode.value === 'EVR' ? totalExplained.value : null))

// 最大解释率（用于条形图归一化）
const maxRatio = computed(() => Math.max(...(displayRatios.value || []), 1))

// 统计信息格式化（按目标或模式切换）
const formattedStatistics = computed(() => {
  if (displayMode.value === 'R2') {
    const total = totalExplainedDisplay.value ?? 0
    const avg = (displayRatios.value?.length ? (displayRatios.value.reduce((a, b) => a + (b || 0), 0) / displayRatios.value.length) : 0)
    const maxV = Math.max(...(displayRatios.value || [0]))
    const minV = Math.min(...(displayRatios.value || [0]))
    return {
      total_variance_explained: { label: '总解释率/贡献', value: formatPercent(total) },
      avg_ratio: { label: '平均贡献', value: formatPercent(avg) },
      max_ratio: { label: '最大贡献', value: formatPercent(maxV) },
      min_ratio: { label: '最小贡献', value: formatPercent(minV) },
      r2_score: { label: 'R²', value: r2Score.value !== null ? formatPercent(r2Score.value) : '-' },
      n_components: { label: '成分数', value: nComponents.value },
    }
  } else {
    const s = selectedTarget.value === 'Y' && hasY.value ? statsY.value : statsX.value
    if (!s) return {}
    return {
      total_variance_explained: { label: '总解释率', value: formatPercent(s.total_variance_explained ?? totalExplained.value ?? 0) },
      avg_ratio: { label: '平均解释率', value: formatPercent(s.avg_ratio ?? 0) },
      max_ratio: { label: '最大解释率', value: formatPercent(s.max_ratio ?? 0) },
      min_ratio: { label: '最小解释率', value: formatPercent(s.min_ratio ?? 0) },
      r2_score: { label: 'R²', value: r2Score.value !== null ? formatPercent(r2Score.value) : '-' },
      n_components: { label: '成分数', value: nComponents.value },
    }
  }
})

const chartTitle = computed(() => {
  const title = chartConfig.value?.title || '主成分方差解释率'
  const mt = viewInfo.value?.model_type ? `(${viewInfo.value.model_type})` : ''
  const modeText = displayMode.value === 'R2' ? (r2Scaled.value ? ' - R²缩放分布' : ' - 归一化贡献分布') : ''
  return `${title} ${mt}${modeText}`
})

const displayModeLabel = computed(() => displayMode.value === 'R2' ? (r2Scaled.value ? 'R²缩放分布' : '归一化贡献分布') : '解释率')

const colorPalette = computed(() => {
  const scheme = chartConfig.value?.color_scheme || 'default'
  const palettes = {
    default: ['#5470c6', '#91cc75', '#fac858', '#ee6666', '#73c0de'],
    blue: ['#1f77b4', '#87ceeb', '#4169e1', '#0000ff', '#6495ed'],
    green: ['#2ca02c', '#90ee90', '#32cd32', '#228b22', '#00ff00'],
    orange: ['#ff7f0e', '#ffa500', '#ff8c00', '#ff6347', '#ffd700'],
    purple: ['#9467bd', '#dda0dd', '#9370db', '#8a2be2', '#da70d6']
  }
  return palettes[scheme] || palettes.default
})

const showDetails = computed(() => components.value?.length > 0)
const tableRows = computed(() => {
  const rows = components.value.map((c, i) => ({
    component: c,
    ratio: displayRatios.value?.[i] ?? null,
    cumulative: showCumulative.value ? (displayCumulative.value?.[i] ?? null) : null
  }))
  return rows
})

watch(selectedTarget, async () => {
  await renderChart()
})
watch([displayMode, r2Scaled], async () => {
  await renderChart()
})

const formatPercent = (v) => {
  if (v === null || v === undefined) return '-'
  return `${(v * 100).toFixed(1)}%`
}

const getChartHeight = () => {
  // 动态高度：基础 360 + 每10个成分增加 120
  const base = 360
  const extra = Math.ceil(nComponents.value / 10) * 120
  return `${base + extra}px`
}

const buildOption = () => {
  const showValues = chartConfig.value?.show_values !== false
  const barColor = colorPalette.value?.[0] || '#5470c6'
  const lineColor = colorPalette.value?.[1] || '#ff7f0e'

  return {
    backgroundColor: '#1a1a1a',
    grid: { left: 40, right: showCumulative.value ? 50 : 20, top: 30, bottom: 40 },
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    xAxis: {
      type: 'category',
      data: components.value,
      axisLabel: { color: '#ccc', rotate: 45 },
      axisLine: { lineStyle: { color: '#666' } },
    },
    yAxis: [
      {
        type: 'value',
        min: 0,
        max: Math.min(1, Math.max(...displayRatios.value, 0.1) * 1.2),
        axisLabel: { color: '#ccc', formatter: (v) => `${(v * 100).toFixed(0)}%` },
        splitLine: { lineStyle: { color: '#333' } },
      },
      showCumulative.value ? {
        type: 'value',
        min: 0,
        max: 1,
        axisLabel: { color: '#ccc', formatter: (v) => `${(v * 100).toFixed(0)}%` },
        splitLine: { show: false },
      } : null
    ].filter(Boolean),
    series: [
      {
        name: displayMode.value === 'R2' ? (r2Scaled.value ? 'R²缩放贡献' : 'R²贡献') : '解释率',
        type: 'bar',
        data: displayRatios.value,
        itemStyle: { color: barColor },
        label: showValues ? { show: true, position: 'top', formatter: ({ value }) => `${(value * 100).toFixed(1)}%`, color: '#ddd' } : undefined,
      },
      showCumulative.value ? {
        name: displayMode.value === 'R2' ? (r2Scaled.value ? '累计R²缩放' : '累计贡献') : '累计解释率',
        type: 'line',
        yAxisIndex: 1,
        data: displayCumulative.value,
        smooth: false,
        lineStyle: { color: lineColor, width: 2 },
        symbolSize: 6,
        label: showValues ? { show: true, position: 'top', formatter: ({ value }) => `${(value * 100).toFixed(1)}%`, color: '#ddd' } : undefined,
      } : null
    ].filter(Boolean),
    legend: { textStyle: { color: '#ccc' } },
    title: { text: chartTitle.value, left: 'center', textStyle: { color: '#fff', fontSize: 16 } },
  }
}

const renderChart = async () => {
  if (!chartRef.value) return
  await nextTick()
  const height = getChartHeight()
  chartRef.value.style.height = height
  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value)
  }
  chartInstance.setOption(buildOption(), true)
}

const refreshChart = async () => {
  if (isRefreshing.value) return
  isRefreshing.value = true
  try {
    await renderChart()
  } finally {
    setTimeout(() => { isRefreshing.value = false }, 400)
  }
}

const toggleFullscreen = async () => {
  const container = chartRef.value?.closest('.evr-container')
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

onMounted(async () => {
  await renderChart()
  // 监听尺寸变化
  resizeObserver = new ResizeObserver(() => {
    chartInstance && chartInstance.resize()
  })
  resizeObserver.observe(chartRef.value)

  // 监听全屏状态变化
  document.addEventListener('fullscreenchange', handleFullscreenChange)
})

onBeforeUnmount(() => {
  if (resizeObserver && chartRef.value) {
    resizeObserver.unobserve(chartRef.value)
  }
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
  document.removeEventListener('fullscreenchange', handleFullscreenChange)
})

watch(() => props.executionData, async () => {
  await renderChart()
})
</script>

<style scoped>
.evr-container {
  width: 100%;
  background: #1a1a1a;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  margin: 16px 0;
  color: #e0e0e0;
}

.header {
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
  color: #e0e0e0;
  font-size: 18px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.target-toggle {
  margin-right: 8px;
}

.chart-info {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #b0b0b0;
}

.chart-wrapper {
  width: 100%;
  padding: 16px;
  background: #1a1a1a;
  border-radius: 8px;
  margin-bottom: 24px;
}

.chart-box {
  width: 100%;
  min-height: 360px;
  height: 100%;
}

.details {
  margin-top: 0;
  padding: 12px 16px;
  background: #1f1f1f;
  border-top: 1px solid #333;
  border-radius: 8px;
}

/* 统计信息布局优化 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 12px;
}

.details h4 {
  margin: 0 0 12px 0;
  color: #e0e0e0;
  font-size: 14px;
  font-weight: 600;
}

.chart-info {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  padding: 0 2px;
}

.chart-info .info-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  background: #232323;
  border: 1px solid #333;
  border-radius: 6px;
}

.chart-info .info-label {
  color: #9aa0a6;
  font-size: 12px;
}

.chart-info .info-value {
  color: #e6e6e6;
  font-size: 12px;
  font-weight: 500;
}

.details {
  padding: 12px 16px;
  background: #1f1f1f;
  border-top: 1px solid #333;
  border-radius: 0 0 8px 8px;
}

.details h4 {
  margin: 0 0 12px 0;
  color: #ffffff;
  font-size: 14px;
  font-weight: 600;
}

:deep(.details-table.el-table) {
  background: transparent;
  --el-table-header-bg-color: #202020;
  --el-table-header-text-color: #d0d0d0;
  --el-table-tr-bg-color: transparent;
  --el-table-border-color: #2b2b2b;
}

:deep(.details-table .el-table__header) {
  background: #202020;
}

:deep(.details-table .el-table__header .cell) {
  font-weight: 600;
}

:deep(.details-table .el-table__row) {
  background: transparent;
}

:deep(.details-table .el-table__row.hover-row) {
  background: #242424 !important;
}

:deep(.details-table .el-table__row--striped) {
  background: #1d1d1d;
}

:deep(.details-table .cell) {
  color: #e6e6e6;
}

/* 统计信息 */
.statistics {
  padding: 8px 12px;
  background: #202020;
  border: 1px solid #333;
  border-radius: 6px;
  margin-bottom: 12px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px 12px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 6px 8px;
  background: #232323;
  border: 1px solid #2b2b2b;
  border-radius: 6px;
}

.stat-label {
  color: #9aa0a6;
  font-size: 12px;
}

.stat-value {
  color: #e6e6e6;
  font-size: 12px;
  font-weight: 500;
}

.rec-title {
  color: #bdbdbd;
  font-size: 12px;
}

.rec-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.rec-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  background: #232323;
  border: 1px solid #333;
  border-radius: 16px;
}

.rec-label {
  color: #9aa0a6;
  font-size: 12px;
}

.rec-value {
  color: #e6e6e6;
  font-size: 12px;
  font-weight: 600;
}

/* 贡献条形图 */
.ratio-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
}

.ratio-bar-fill {
  height: 8px;
  background: linear-gradient(90deg, #5470c6, #73c0de);
  border-radius: 4px;
  transition: width 0.3s ease;
}

.ratio-percentage {
  color: #cfcfcf;
  font-size: 12px;
}

/* 全屏模式样式优化 */
.evr-container:fullscreen {
  background: #1a1a1a;
  padding: 20px;
  overflow: auto !important;
  height: 100vh !important;
  width: 100vw !important;
}

.evr-container:fullscreen .chart-wrapper {
  margin-bottom: 16px;
}

.evr-container:fullscreen .chart-box {
  height: calc(100vh - 320px);
  min-height: 400px;
  overflow: visible !important;
}

.evr-container:fullscreen .header-actions {
  gap: 12px;
}

.evr-container:fullscreen .details {
  max-height: 300px;
  overflow-y: auto;
}

/* 通用全屏覆盖，确保暗色主题与布局正常 */
:fullscreen {
  background: #1a1a1a !important;
}
</style>