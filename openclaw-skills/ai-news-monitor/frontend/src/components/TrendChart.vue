<template>
  <div ref="chartRef" class="trend-chart" />
</template>

<script setup lang="ts">
import { ref, onMounted, watch, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'

interface TrendItem {
  date: string
  collected: number
  output: number
  removed: number
}

const props = defineProps<{ data: TrendItem[] }>()
const chartRef = ref<HTMLDivElement>()
let chartInstance: echarts.ECharts | null = null

function buildChart() {
  if (!chartRef.value) return
  if (!chartInstance) chartInstance = echarts.init(chartRef.value)

  if (!props.data.length) {
    chartInstance.setOption({
      title: { text: '暂无数据', left: 'center', top: 'center', textStyle: { color: '#8e96ab', fontSize: 14 } }
    })
    return
  }

  const dates = props.data.map(d => `${d.date.slice(4, 6)}-${d.date.slice(6, 8)}`)
  const collected = props.data.map(d => d.collected)
  const output = props.data.map(d => d.output)
  const removed = props.data.map(d => d.removed)

  chartInstance.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#1c1c27',
      borderColor: 'rgba(255,255,255,0.1)',
      borderWidth: 1,
      padding: [8, 12],
      textStyle: { color: '#e8ecf8', fontSize: 12 },
      axisPointer: { type: 'crosshair', lineStyle: { color: 'rgba(255,255,255,0.1)' } }
    },
    legend: {
      data: ['总采集', '最终输出', '过滤'],
      textStyle: { color: '#939bb0', fontSize: 12 },
      top: 0, right: 0
    },
    grid: { left: 40, right: 16, top: 36, bottom: 28 },
    xAxis: {
      type: 'category', data: dates,
      axisLabel: { color: '#8e96ab', fontSize: 11 },
      axisLine: { lineStyle: { color: 'rgba(255,255,255,0.06)' } },
      splitLine: { show: false }
    },
    yAxis: {
      type: 'value',
      axisLabel: { color: '#8e96ab', fontSize: 11 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.04)' } }
    },
    series: [
      {
        name: '总采集', type: 'line', data: collected,
        smooth: true, symbol: 'circle', symbolSize: 5,
        lineStyle: { color: '#60a5fa', width: 2 },
        itemStyle: { color: '#60a5fa' },
        areaStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(96,165,250,0.15)' },
          { offset: 1, color: 'rgba(96,165,250,0)' }
        ])}
      },
      {
        name: '最终输出', type: 'line', data: output,
        smooth: true, symbol: 'circle', symbolSize: 5,
        lineStyle: { color: '#34d399', width: 2 },
        itemStyle: { color: '#34d399' }
      },
      {
        name: '过滤', type: 'bar', data: removed, barWidth: 12,
        itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(251,146,60,0.7)' },
          { offset: 1, color: 'rgba(251,146,60,0.2)' }
        ]), borderRadius: [4, 4, 0, 0] }
      }
    ]
  }, true)
}

onMounted(() => { buildChart(); window.addEventListener('resize', buildChart) })
onBeforeUnmount(() => { window.removeEventListener('resize', buildChart); chartInstance?.dispose(); chartInstance = null })
watch(() => props.data, buildChart, { deep: true })
</script>

<style scoped>
.trend-chart { height: 280px; width: 100%; }
</style>
