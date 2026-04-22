<template>
  <div class="metric-card" :style="cardStyle">
    <!-- 渐变色头部 -->
    <div class="metric-header" :style="{ background: gradientStyle }">
      <div class="metric-header-left">
        <div class="metric-label">{{ label }}</div>
        <div class="metric-value">{{ displayValue }}</div>
      </div>
      <div class="metric-icon-wrap">
        <span class="metric-icon">{{ icon }}</span>
      </div>
    </div>
    <!-- 趋势线（可选） -->
    <div class="metric-footer" v-if="trend !== undefined">
      <span class="trend-dot" :class="trend >= 0 ? 'up' : 'down'" />
      <span class="trend-text" :class="trend >= 0 ? 'up' : 'down'">
        {{ trend >= 0 ? '↑' : '↓' }} {{ Math.abs(trend) }}% vs昨日
      </span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, nextTick } from 'vue'

const props = defineProps<{
  label: string
  value: string | number
  icon: string
  color?: string
  trend?: number
}>()

const displayValue = ref<string>('')
const color = props.color || '#60a5fa'

// SoybeanAdmin style: 渐变色从浅到主色
const gradientStyle = computed(() => {
  return `linear-gradient(135deg, ${color}18 0%, ${color}08 100%)`
})

const cardStyle = computed(() => ({
  '--card-accent': color
}))

function isNumeric(v: string | number): boolean {
  return typeof v === 'number' || !isNaN(Number(v))
}

function animateCount(target: number, duration = 700) {
  const start = performance.now()
  function step(now: number) {
    const p = Math.min((now - start) / duration, 1)
    const ease = p === 1 ? 1 : 1 - Math.pow(2, -10 * p)
    displayValue.value = String(Math.round(target * ease))
    if (p < 1) requestAnimationFrame(step)
  }
  requestAnimationFrame(step)
}

function update(v: string | number) {
  if (isNumeric(v)) animateCount(Number(v))
  else displayValue.value = String(v)
}

onMounted(() => nextTick(() => update(props.value)))
watch(() => props.value, (n) => update(n))
</script>

<style scoped>
.metric-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
  transition: transform var(--transition-base), box-shadow var(--transition-base), border-color var(--transition-base);
  cursor: default;
}

.metric-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  border-color: var(--card-accent, var(--accent-blue));
}

/* 渐变色头部 */
.metric-header {
  padding: 18px 20px 16px;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  border-bottom: 1px solid rgba(255,255,255,0.04);
}

.metric-label {
  font-size: 12px;
  color: var(--text-muted);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.6px;
  margin-bottom: 10px;
}

.metric-value {
  font-size: 32px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1;
  letter-spacing: -1.5px;
  font-variant-numeric: tabular-nums;
}

.metric-icon-wrap {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  background: rgba(255,255,255,0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.metric-icon { font-size: 20px; }

/* 底部趋势 */
.metric-footer {
  padding: 10px 20px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.trend-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}
.trend-dot.up { background: var(--accent-green); }
.trend-dot.down { background: var(--accent-red); }

.trend-text { font-size: 12px; font-weight: 500; }
.trend-text.up { color: var(--accent-green); }
.trend-text.down { color: var(--accent-red); }
</style>
