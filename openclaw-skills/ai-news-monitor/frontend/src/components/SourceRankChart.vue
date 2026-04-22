<template>
  <div ref="chartRef" class="source-rank-chart" />
</template>

<script setup lang="ts">
import { ref, onMounted, watch, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'

interface SourceItem {
  source: string
  total: number
  kept: number
  filtered: number
}

const props = defineProps<{
  data: SourceItem[]
}>()

const chartRef = ref<HTMLDivElement>()
let chartInstance: echarts.ECharts | null = null

const SOURCE_COLORS: Record<string, string> = {
  github: '#60a5fa',
  huggingface: '#34d399',
  openrouter: '#a78bfa',
  huxiu: '#fb923c',
  '量子位': '#60a5fa',
  infoq: '#f472b6',
  '36kr': '#34d399',
  default: '#71717a'
}

function getColor(source: string): string {
  const key = source.toLowerCase().replace(/\s+/g, '')
  return SOURCE_COLORS[key] || SOURCE_COLORS.default
}

function buildChart() {
  if (!chartRef.value) return

  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value)
  }

  if (!props.data.length) {
    chartInstance.setOption({
      title: {
        text: '暂无来源数据',
        left: 'center',
        top: 'center',
        textStyle: { color: '#8e96ab', fontSize: 13 }
      }
    })
    return
  }

  const sorted = [...props.data].sort((a, b) => b.total - a.total)
  const sources = sorted.map(d => d.source)
  const totals = sorted.map(d => d.total)
  const kepts = sorted.map(d => d.kept)

  chartInstance.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      backgroundColor: '#1c1c27',
      borderColor: 'rgba(255,255,255,0.1)',
      borderWidth: 1,
      padding: [10, 14],
      textStyle: { color: '#e8ecf8', fontSize: 13 },
      formatter: (params: any[]) => {
        const idx = params[0].dataIndex
        const d = sorted[idx]
        return `
          <div style="font-weight:600;margin-bottom:8px">${d.source}</div>
          <div style="color:#8e96ab">总采集: <span style="color:#e8ecf8;font-weight:500">${d.total}</span></div>
          <div style="color:#34d399">保留: <span style="font-weight:500">${d.kept}</span></div>
          <div style="color:#fb923c">过滤: <span style="font-weight:500">${d.filtered}</span></div>
        `
      }
    },
    legend: {
      data: ['总采集', '保留'],
      top: 0,
      right: 0,
      textStyle: { color: '#939bb0', fontSize: 11 }
    },
    grid: { left: 8, right: 40, top: 40, bottom: 8, containLabel: true },
    xAxis: {
      type: 'value',
      axisLabel: { color: '#8e96ab', fontSize: 11 },
      splitLine: { lineStyle: { color: 'rgba(255,255,255,0.04)' } }
    },
    yAxis: {
      type: 'category',
      data: sources,
      inverse: true,
      axisLabel: { color: '#8e96ab', fontSize: 12, fontWeight: 500 },
      axisLine: { show: false },
      axisTick: { show: false }
    },
    series: [
      {
        name: '总采集', type: 'bar', data: totals, barWidth: 12, barGap: '-100%',
        itemStyle: {
          color: (params: any) => {
            const c = getColor(sorted[params.dataIndex].source)
            return new echarts.graphic.LinearGradient(0, 0, 1, 0, [
              { offset: 0, color: c + '40' }, { offset: 1, color: c + '10' }
            ])
          }, borderRadius: [0, 4, 4, 0]
        }, z: 1
      },
      {
        name: '保留', type: 'bar', data: kepts, barWidth: 12,
        itemStyle: {
          color: (params: any) => {
            const c = getColor(sorted[params.dataIndex].source)
            return new echarts.graphic.LinearGradient(0, 0, 1, 0, [
              { offset: 0, color: c }, { offset: 1, color: c + '80' }
            ])
          }, borderRadius: [0, 4, 4, 0]
        }, z: 2
      }
    ]
  }, true)
}

onMounted(() => { buildChart(); window.addEventListener('resize', buildChart) })
onBeforeUnmount(() => { window.removeEventListener('resize', buildChart); chartInstance?.dispose(); chartInstance = null })
watch(() => props.data, buildChart, { deep: true })
</script>

<style scoped>
.source-rank-chart { height: 280px; width: 100%; }
</style>
