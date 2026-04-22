<template>
  <div ref="chartRef" class="funnel-chart" />
</template>

<script setup lang="ts">
import { ref, onMounted, watch, onBeforeUnmount } from 'vue'
import * as echarts from 'echarts'

interface FunnelStep {
  step: string
  label?: string
  input: number
  output: number
}

const props = defineProps<{ data: FunnelStep[] }>()
const chartRef = ref<HTMLDivElement>()
let chartInstance: echarts.ECharts | null = null

const STEP_COLORS = ['#5b8def', '#9b82f5', '#ec4899', '#e89c38', '#3eb98a', '#22d3ee']
const RAW_COLOR = '#60a5fa'
const FINAL_COLOR = '#3eb98a'

function buildChart() {
  if (!chartRef.value) return
  if (!chartInstance) chartInstance = echarts.init(chartRef.value)

  const steps = props.data
  if (!steps || steps.length === 0) {
    chartInstance.setOption({
      backgroundColor: 'transparent',
      graphic: {
        type: 'text', left: 'center', top: 'middle',
        style: { text: '暂无数据', fill: '#8e96ab', fontSize: 14, fontWeight: 'normal' }
      }
    }, true)
    return
  }

  const funnelItems = steps.map((s, i) => {
    let name = s.label || (s.step === '__raw__' ? '📥 总采集' : s.step === '__final__' ? '✅ 最终输出' : s.step)
    let color = RAW_COLOR
    if (s.step === '__final__') color = FINAL_COLOR
    else if (s.step !== '__raw__') color = STEP_COLORS[(i - 1) % STEP_COLORS.length]
    return { name, value: s.output || s.input, input: s.input, output: s.output, color }
  })

  chartInstance.setOption({
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      backgroundColor: '#1c1d2e',
      borderColor: 'rgba(255,255,255,0.08)',
      borderWidth: 1,
      padding: [10, 14],
      textStyle: { color: '#e8ecf8', fontSize: 13 },
      formatter: (item: any) => {
        const d = funnelItems[item.dataIndex]
        if (d.input === d.output && (item.dataIndex === 0 || item.dataIndex === funnelItems.length - 1)) {
          return `<b>${d.name}</b><br/>${d.value} 条`
        }
        const removed = d.input - d.output
        return `<b>${d.name}</b><br/>输入: <b>${d.input}</b> → 输出: <b style="color:#3eb98a">${d.output}</b><br/>过滤: <b style="color:#e05c5c">${removed}</b>`
      }
    },
    legend: { show: false },
    series: [{
      type: 'funnel',
      left: '10%', right: '10%', top: 20, bottom: 20, width: '80%',
      minSize: '30px', maxSize: '100%',
      sort: 'none', gap: 6,
      label: {
        position: 'inside',
        color: '#e8ecf8', fontSize: 12, fontWeight: 500,
        formatter: (item: any) => `${funnelItems[item.dataIndex].name}\n${funnelItems[item.dataIndex].output || funnelItems[item.dataIndex].value}`
      },
      itemStyle: { borderWidth: 0, borderRadius: 4 },
      data: funnelItems.map(d => ({
        name: d.name, value: d.output || d.value,
        itemStyle: { color: d.color }
      }))
    }]
  }, true)
}

onMounted(() => { buildChart(); window.addEventListener('resize', buildChart) })
onBeforeUnmount(() => { window.removeEventListener('resize', buildChart); chartInstance?.dispose(); chartInstance = null })
watch(() => props.data, () => { buildChart() }, { deep: true })
</script>

<style scoped>
.funnel-chart { height: 280px; width: 100%; }
</style>
