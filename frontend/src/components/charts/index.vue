<!--
 * @Author: H_x
 * @Date: 2025-09-19 13:02:27
 * @LastEditTime: 2025-09-19 23:10:35
 * @LastEditors: H_x
 * @Description: 
 * @FilePath: /ai_flow_design/frontend/src/components/charts/index.vue
-->
<template>
  <div class="charts-container">
    <!-- 表格视图 -->
    <TableView v-if="shouldShowTable" :execution-data="executionData" />

    <!-- 关系热力图视图 -->
    <HeatmapView v-if="shouldShowHeatmap" :execution-data="executionData" />

    <!-- 特征重要性视图 -->
    <FeatureImportanceView v-if="shouldShowFeatureImportance" :execution-data="executionData" />

    <!-- 因子趋势折线图视图 -->
    <FactorTrendLineView v-if="shouldShowFactorTrendLine" :execution-data="executionData" />

    <!-- 因子分布直方图视图 -->
    <FactorDistributionView v-if="shouldShowFactorDistribution" :execution-data="executionData" />

    <!-- 预测折线对比图视图 -->
    <PredictionLineComparisonView v-if="shouldShowPredictionLineComparison" :execution-data="executionData" />

    <!-- 预测散点交叉图视图 -->
    <PredictionScatterCrossView v-if="shouldShowPredictionScatterCross" :execution-data="executionData" />

    <!-- 损失曲线图视图 -->
    <LossCurveView v-if="shouldShowLossCurve" :execution-data="executionData" />

    <!-- ROC曲线视图 -->
    <ROCCurveView v-if="shouldShowROCCurve" :execution-data="executionData" />

    <!-- 主成分方差解释率视图 -->
    <ExplainedVarianceRatioView v-if="shouldShowExplainedVarianceRatio" :execution-data="executionData" />

    <!-- 暂无数据提示 -->
    <div
      v-if="!shouldShowTable && !shouldShowHeatmap && !shouldShowFeatureImportance && !shouldShowFactorTrendLine && !shouldShowFactorDistribution && !shouldShowPredictionLineComparison && !shouldShowPredictionScatterCross && !shouldShowLossCurve && !shouldShowROCCurve && !shouldShowExplainedVarianceRatio"
      class="no-data">
      <p>暂无可视化数据</p>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import TableView from './TableView.vue'
import HeatmapView from './HeatmapView.vue'
import FeatureImportanceView from './FeatureImportanceView.vue'
import FactorTrendLineView from './FactorTrendLineView.vue'
import FactorDistributionView from './FactorDistributionView.vue'
import PredictionLineComparisonView from './PredictionLineComparisonView.vue'
import PredictionScatterCrossView from './PredictionScatterCrossView.vue'
import LossCurveView from './LossCurveView.vue'
import ROCCurveView from './ROCCurveView.vue'
import ExplainedVarianceRatioView from './ExplainedVarianceRatioView.vue'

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

// 判断是否显示关系热力图
const shouldShowHeatmap = computed(() => {
  return props.executionData &&
    props.executionData.view_info &&
    props.executionData.view_info.type === 'relationship_heatmap'
})

// 判断是否显示特征重要性
const shouldShowFeatureImportance = computed(() => {
  return props.executionData &&
    props.executionData.chart_type === 'feature_importance' &&
    props.executionData.chart_data &&
    props.executionData.chart_data.features &&
    props.executionData.chart_data.importance
})

// 判断是否显示因子趋势折线图
const shouldShowFactorTrendLine = computed(() => {
  return props.executionData &&
    props.executionData.chart_type === 'factor_trend_line' &&
    props.executionData.chart_data
})

// 判断是否显示因子分布直方图
const shouldShowFactorDistribution = computed(() => {
  return props.executionData &&
    props.executionData.chart_type === 'factor_distribution' &&
    props.executionData.chart_data
})

// 判断是否显示预测折线对比图
const shouldShowPredictionLineComparison = computed(() => {
  return props.executionData &&
    props.executionData.chart_type === 'prediction_line_comparison' &&
    props.executionData.chart_data
})

// 判断是否显示预测散点交叉图
const shouldShowPredictionScatterCross = computed(() => {
  return props.executionData &&
    props.executionData.chart_type === 'prediction_scatter_cross' &&
    props.executionData.chart_data
})

// 判断是否显示损失曲线图
const shouldShowLossCurve = computed(() => {
  return props.executionData &&
    props.executionData.chart_type === 'loss_curve' &&
    props.executionData.chart_data &&
    props.executionData.chart_data.epochs &&
    props.executionData.chart_data.losses
})

// 判断是否显示ROC曲线
const shouldShowROCCurve = computed(() => {
  return props.executionData &&
    props.executionData.chart_type === 'roc_curve' &&
    props.executionData.chart_data
})

// 判断是否显示主成分方差解释率图
const shouldShowExplainedVarianceRatio = computed(() => {
  return props.executionData &&
    props.executionData.chart_type === 'explained_variance_ratio' &&
    props.executionData.chart_data
})
</script>

<style scoped>
.charts-container {
  width: 100%;
  height: 100%;
}

.no-data {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 200px;
  background: #1a1a1a;
  border-radius: 8px;
  margin: 16px 0;
}

.no-data p {
  color: #cccccc;
  font-size: 14px;
  margin: 0;
}
</style>