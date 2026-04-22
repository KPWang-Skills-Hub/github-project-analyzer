<template>
  <div class="dashboard">
    <!-- 左侧：日期选择 + 场次列表 -->
    <div class="run-selector">
      <div class="selector-header">
        <span class="selector-title">📅 选择日期</span>
      </div>
      <div class="date-picker-wrap">
        <el-date-picker
          v-model="selectedDate"
          type="date"
          placeholder="选择日期"
          format="YYYY-MM-DD"
          value-format="YYYYMMDD"
          style="width: 100%"
          @change="onDateChange"
        />
      </div>

      <!-- 当日场次列表 -->
      <div v-if="dateLoading" class="run-list-loading">
        <el-skeleton :rows="3" animated />
      </div>
      <div v-else-if="runList.length === 0" class="run-empty">
        <div class="empty-icon">📭</div>
        <div class="empty-text">当日暂无采集记录</div>
      </div>
      <div v-else class="run-list">
        <!-- 全选当日 -->
        <div
          class="run-item run-all"
          :class="{ active: selectedRunId === 'all' }"
          @click="selectAll()"
        >
          <div class="run-item-left">
            <div class="run-time">🌐 全选当日</div>
            <div class="run-meta">
              合并展示所有场次汇总
            </div>
          </div>
          <div class="run-item-right">
            <div class="run-stats">
              <span class="stat-collected">{{ totalCollected }} 条</span>
              <span class="stat-sep">/</span>
              <span class="stat-output">{{ totalOutput }} 条</span>
            </div>
          </div>
        </div>

        <!-- 单条场次 -->
        <div
          v-for="run in runList"
          :key="run.id"
          class="run-item"
          :class="{ active: selectedRunId === run.id }"
          @click="selectRun(run)"
        >
          <div class="run-item-left">
            <div class="run-time">{{ formatTime(run.started_at) }}</div>
            <div class="run-meta">
              <span class="run-status" :class="`status-${run.status}`">
                {{ run.status === 'success' ? '✅' : run.status === 'failed' ? '❌' : '⏳' }}
              </span>
            </div>
          </div>
          <div class="run-item-right">
            <div class="run-stats">
              <span class="stat-collected">📥 {{ run.total_collected }}</span>
              <span class="stat-sep">→</span>
              <span class="stat-output">✅ {{ run.total_output }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 右侧：详情区域 -->
    <div class="detail-area">
      <!-- 空状态 -->
      <div v-if="!selectedRunId" class="state-card">
        <div class="state-icon">👈</div>
        <div class="state-title">请选择左侧采集场次</div>
        <div class="state-desc">选择日期后，点击某个采集场次查看详情</div>
      </div>

      <!-- 全选当日模式 -->
      <div v-else-if="selectedRunId === 'all'" class="data-content">
        <div class="welcome-banner">
          <div class="banner-left">
            <div class="banner-greeting">当日汇总</div>
            <div class="banner-sub">{{ formatDate(selectedDate) }} · {{ runList.length }} 次采集合并</div>
          </div>
        </div>

        <div class="metrics-grid">
          <MetricCard v-for="m in mergedMetricCards" :key="m.label" v-bind="m" />
        </div>

        <div class="charts-grid">
          <div class="chart-card">
            <div class="chart-card-header">
              <span class="chart-title">📊 数据流转漏斗（合并）</span>
            </div>
            <FunnelChart :data="mergedFunnelData" />
          </div>
          <div class="chart-card">
            <div class="chart-card-header">
              <span class="chart-title">📈 近7天趋势</span>
            </div>
            <TrendChart :data="trendData" />
          </div>
        </div>

        <div class="source-rank-card">
          <div class="chart-card-header">
            <span class="chart-title">🏆 来源排名（当日合并）</span>
          </div>
          <SourceRankChart :data="mergedPerSource" />
        </div>
      </div>

      <!-- 单条 run 详情 -->
      <div v-else-if="runDetail" class="data-content">
        <div class="welcome-banner">
          <div class="banner-left">
            <div class="banner-greeting">{{ formatTime(runDetail.run.started_at) }}</div>
            <div class="banner-sub">{{ formatDate(runDetail.run.date) }} · AI资讯采集监控</div>
          </div>
          <div class="banner-right">
            <div class="banner-stat">
              <span class="banner-stat-val" :class="`status-${runDetail.run.status}`">
                {{ runDetail.run.status === 'success' ? '✅ 成功' : runDetail.run.status === 'failed' ? '❌ 失败' : '⏳ 运行中' }}
              </span>
            </div>
            <div class="banner-stat">
              <span class="banner-stat-label">耗时</span>
              <span class="banner-stat-val">{{ (runDetail.run.duration_seconds || 0).toFixed(1) }}s</span>
            </div>
          </div>
        </div>

        <div class="metrics-grid">
          <MetricCard v-for="m in metricCards" :key="m.label" v-bind="m" />
        </div>

        <div class="charts-grid">
          <div class="chart-card">
            <div class="chart-card-header">
              <span class="chart-title">📊 数据流转漏斗</span>
            </div>
            <FunnelChart :data="funnelData" />
          </div>
          <div class="chart-card">
            <div class="chart-card-header">
              <span class="chart-title">📈 近7天趋势</span>
            </div>
            <TrendChart :data="trendData" />
          </div>
        </div>

        <div class="source-rank-card">
          <div class="chart-card-header">
            <span class="chart-title">🏆 来源排名</span>
          </div>
          <SourceRankChart :data="sourceData" />
        </div>

        <!-- 平台详情排名 -->
        <div class="platform-ranks-grid">
          <PlatformRankChart
            :run-id="selectedRunId as number"
            source="github"
            title="GitHub 项目排名"
            badge-color="#60a5fa"
            score-color="#60a5fa"
            score-label="total_score"
          />
          <PlatformRankChart
            :run-id="selectedRunId as number"
            source="huggingface"
            title="HuggingFace 模型排名"
            badge-color="#34d399"
            score-color="#34d399"
            score-label="trendingScore"
          />
          <PlatformRankChart
            :run-id="selectedRunId as number"
            source="openrouter"
            title="OpenRouter 模型排名"
            badge-color="#a78bfa"
            score-color="#a78bfa"
            score-label="rank"
          />
        </div>

        <!-- 耗时排行 -->
        <div class="table-card">
          <div class="table-card-header">
            <span class="card-title">⏱️ 各环节耗时排行</span>
          </div>
          <el-table :data="stepDurations" stripe>
            <el-table-column prop="step" label="环节" width="180">
              <template #default="{ row }">
                <span class="step-badge">{{ interceptorLabel(row.step) }}</span>
              </template>
            </el-table-column>
            <el-table-column prop="duration_seconds" label="耗时（秒）" width="140">
              <template #default="{ row }">
                <span class="duration-val">{{ (row.duration_seconds || 0).toFixed(2) }}s</span>
              </template>
            </el-table-column>
            <el-table-column prop="input_count" label="输入" width="100" />
            <el-table-column prop="output_count" label="输出" width="100" />
            <el-table-column prop="removed_count" label="过滤">
              <template #default="{ row }">
                <span style="color: var(--accent-red)">{{ row.removed_count }}</span>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>

      <!-- 加载状态 -->
      <div v-else-if="detailLoading" class="skeleton-area">
        <div class="skeleton-grid">
          <div v-for="i in 4" :key="i" class="skeleton-card"><el-skeleton :rows="3" animated /></div>
        </div>
        <div class="skeleton-charts">
          <div class="skeleton-card" style="flex:1.4"><el-skeleton :rows="6" animated /></div>
          <div class="skeleton-card" style="flex:1"><el-skeleton :rows="5" animated /></div>
        </div>
      </div>

      <!-- 错误状态 -->
      <div v-else-if="loadError" class="state-card">
        <div class="state-icon">⚠️</div>
        <div class="state-title">数据加载失败</div>
        <div class="state-desc">请确认后端服务已启动</div>
        <button class="retry-btn" @click="retryLoad">重试</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import MetricCard from '@/components/MetricCard.vue'
import FunnelChart from '@/components/FunnelChart.vue'
import TrendChart from '@/components/TrendChart.vue'
import SourceRankChart from '@/components/SourceRankChart.vue'
import PlatformRankChart from '@/components/PlatformRankChart.vue'
import { getRunById, getRunsByDate, getRuns } from '@/api'
import { useAppStore } from '@/stores/app'
import type { Run, RunDetailResponse } from '@/api/types'

const route = useRoute()
const store = useAppStore()

const selectedDate = ref(store.currentDate)
const runList = ref<Run[]>([])
const selectedRunId = ref<number | 'all'>(null as any)
const runDetail = ref<RunDetailResponse | null>(null)
const trendData = ref<any[]>([])
const sourceData = ref<any[]>([])
const dateLoading = ref(false)
const detailLoading = ref(false)
const loadError = ref(false)

const STEP_LABELS: Record<string, string> = {
  time_filter: '时间过滤', keyword_filter: '关键词过滤',
  bge_dedup: '语义去重', llm_classify: 'LLM分类',
  llm_summary: 'LLM摘要', hot_insight: '热点洞察'
}

function interceptorLabel(s: string) { return STEP_LABELS[s] || s }

function formatDate(date: string) {
  if (!date || date.length !== 8) return date
  return `${date.slice(0, 4)}年${date.slice(4, 6)}月${date.slice(6, 8)}日`
}

function formatTime(iso: string) {
  if (!iso) return ''
  const d = new Date(iso)
  const today = new Date()
  const yesterday = new Date(today)
  yesterday.setDate(yesterday.getDate() - 1)
  if (d.toDateString() === today.toDateString()) {
    return `今天 ${d.getHours().toString().padStart(2,'0')}:${d.getMinutes().toString().padStart(2,'0')}`
  }
  if (d.toDateString() === yesterday.toDateString()) {
    return `昨天 ${d.getHours().toString().padStart(2,'0')}:${d.getMinutes().toString().padStart(2,'0')}`
  }
  return `${d.getMonth()+1}/${d.getDate()} ${d.getHours().toString().padStart(2,'0')}:${d.getMinutes().toString().padStart(2,'0')}`
}

// 合并模式汇总数据
const totalCollected = computed(() => runList.value.reduce((s, r) => s + (r.total_collected || 0), 0))
const totalOutput = computed(() => runList.value.reduce((s, r) => s + (r.total_output || 0), 0))

const mergedMetricCards = computed(() => [
  { label: '总采集', value: totalCollected.value, icon: '📥', color: '#60a5fa' },
  { label: '最终输出', value: totalOutput.value, icon: '✅', color: '#34d399' },
  { label: '总过滤', value: totalCollected.value - totalOutput.value, icon: '🗑️', color: '#fb923c' },
  { label: '采集场次', value: runList.value.length, icon: '🔄', color: '#a78bfa' },
])

const mergedFunnelData = computed(() => {
  // 全选当日模式下，漏斗数据暂时显示空，等待合并逻辑实现
  return []
})

const mergedPerSource = computed(() => {
  if (selectedRunId.value !== 'all') return []
  // Merged per_source not easily available without loading all runs
  // Show per_source of latest run as approximation
  return sourceData.value
})

// 单条 run 详情数据
const funnelData = computed(() => {
  if (!runDetail.value?.steps) return []
  return runDetail.value.steps.map((s: any) => ({
    step: s.step, input: s.input_count, output: s.output_count
  }))
})

const metricCards = computed(() => {
  const run = runDetail.value?.run
  if (!run) return []
  const c = run.total_collected || 0
  const o = run.total_output || 0
  return [
    { label: '总采集', value: c, icon: '📥', color: '#60a5fa' },
    { label: '最终输出', value: o, icon: '✅', color: '#34d399' },
    { label: '过滤率', value: c > 0 ? `${((c - o) / c * 100).toFixed(1)}%` : '0%', icon: '🗑️', color: '#fb923c' },
    { label: '总耗时', value: `${(run.duration_seconds || 0).toFixed(1)}s`, icon: '⏱️', color: '#a78bfa' },
  ]
})

const stepDurations = computed(() => {
  if (!runDetail.value?.steps) return []
  return [...runDetail.value.steps]
    .filter((s: any) => s.duration_seconds !== null)
    .sort((a: any, b: any) => (b.duration_seconds || 0) - (a.duration_seconds || 0))
})

async function loadRunsByDate(date: string) {
  dateLoading.value = true
  try {
    const data = await getRunsByDate(date)
    runList.value = data.runs
    // 自动选中当日最新一条
    if (runList.value.length > 0 && !selectedRunId.value) {
      selectRun(runList.value[0])
    }
  } catch { runList.value = [] }
  finally { dateLoading.value = false }
}

async function loadRunDetail(runId: number) {
  detailLoading.value = true
  loadError.value = false
  try {
    runDetail.value = await getRunById(runId)
    sourceData.value = runDetail.value.per_source || []
  } catch {
    loadError.value = true
    runDetail.value = null
  } finally {
    detailLoading.value = false
  }
}

async function loadTrend() {
  try {
    const { runs } = await getRuns({ days: 7 })
    trendData.value = [...runs].reverse().map((r: any) => ({
      date: r.date,
      collected: r.total_collected,
      output: r.total_output,
      removed: Math.max(0, r.total_collected - r.total_output)
    }))
  } catch { trendData.value = [] }
}

function selectRun(run: Run) {
  selectedRunId.value = run.id
  router.push({ name: 'dashboard', params: { runId: run.id } })
  loadRunDetail(run.id)
}

function selectAll() {
  selectedRunId.value = 'all'
  router.push({ name: 'dashboard', params: { runId: 'all' } })
}

function retryLoad() {
  if (typeof selectedRunId.value === 'number') {
    loadRunDetail(selectedRunId.value)
  }
}

function onDateChange(date: string) {
  selectedRunId.value = null as any
  runDetail.value = null
  loadRunsByDate(date)
}

// 如果 URL 里有 runId，直接加载
async function initFromRoute() {
  const runId = route.params.runId
  if (runId && runId !== 'all') {
    const id = Number(runId)
    if (!isNaN(id)) {
      selectedRunId.value = id
      detailLoading.value = true
      try {
        const detail = await getRunById(id)
        selectedDate.value = detail.run.date
        await loadRunsByDate(detail.run.date)
        runDetail.value = detail
        sourceData.value = detail.per_source || []
      } catch { loadError.value = true }
      finally { detailLoading.value = false }
      await loadTrend()
      return
    }
  }
  // 默认加载今天
  const today = new Date()
  selectedDate.value = today.getFullYear().toString() +
    (today.getMonth()+1).toString().padStart(2,'0') +
    today.getDate().toString().padStart(2,'0')
  await loadRunsByDate(selectedDate.value)
  await loadTrend()
}

import { useRouter } from 'vue-router'
const router = useRouter()

onMounted(initFromRoute)

watch(() => route.params.runId, () => {
  if (route.name !== 'dashboard') return
  const runId = route.params.runId
  if (!runId) return
  if (runId === 'all') {
    selectedRunId.value = 'all'
    runDetail.value = null
    return
  }
  const id = Number(runId)
  if (!isNaN(id) && id !== selectedRunId.value) {
    selectedRunId.value = id
    loadRunDetail(id)
  }
})
</script>

<style scoped>
.dashboard {
  display: flex;
  gap: 20px;
  height: 100%;
}

/* ========== 左侧场次选择器 ========== */
.run-selector {
  width: 280px;
  flex-shrink: 0;
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  overflow-y: auto;
  max-height: calc(100vh - 140px);
}

.selector-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.selector-title { font-size: 13px; font-weight: 600; color: var(--text-secondary); }

.run-list-loading, .run-empty { padding: 20px 0; }
.run-empty { text-align: center; }
.empty-icon { font-size: 32px; margin-bottom: 8px; opacity: 0.4; }
.empty-text { font-size: 13px; color: var(--text-muted); }

.run-list { display: flex; flex-direction: column; gap: 6px; }

.run-item {
  padding: 12px 14px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border-subtle);
  background: rgba(255,255,255,0.02);
  cursor: pointer;
  transition: all var(--transition-fast);
}
.run-item:hover { border-color: var(--border-default); background: rgba(255,255,255,0.04); }
.run-item.active {
  border-color: rgba(91,141,239,0.3);
  background: rgba(91,141,239,0.08);
}

.run-all {
  border-style: dashed;
  margin-bottom: 4px;
}

.run-item-left {}
.run-time { font-size: 13px; font-weight: 500; color: var(--text-primary); margin-bottom: 2px; }
.run-meta { font-size: 11px; color: var(--text-muted); }
.run-status { font-size: 12px; }

.run-item-right { margin-top: 6px; }
.run-stats { display: flex; align-items: center; gap: 4px; font-size: 12px; }
.stat-collected { color: var(--accent-blue); font-weight: 600; }
.stat-sep { color: var(--text-muted); }
.stat-output { color: var(--accent-green); font-weight: 600; }

/* ========== 右侧详情区 ========== */
.detail-area {
  flex: 1;
  overflow-y: auto;
  min-width: 0;
}

.state-card {
  display: flex; flex-direction: column; align-items: center;
  padding: 80px 0; text-align: center;
}
.state-icon { font-size: 48px; margin-bottom: 16px; opacity: 0.5; }
.state-title { font-size: 15px; color: var(--text-primary); font-weight: 600; margin-bottom: 6px; }
.state-desc { font-size: 13px; color: var(--text-muted); }
.retry-btn {
  margin-top: 16px; padding: 8px 20px;
  border-radius: var(--radius-sm);
  background: rgba(96,165,250,0.15); color: var(--accent-blue);
  border: 1px solid rgba(96,165,250,0.25);
  font-size: 13px; cursor: pointer;
}

/* 骨架屏 */
.skeleton-area { display: flex; flex-direction: column; gap: 20px; }
.skeleton-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.skeleton-card { background: var(--bg-secondary); border: 1px solid var(--border-subtle); border-radius: var(--radius-lg); padding: 20px; }
.skeleton-charts { display: flex; gap: 16px; }

/* 概览内容 */
.data-content {}

.welcome-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  margin-bottom: 20px;
}
.banner-greeting { font-size: 18px; font-weight: 700; color: var(--text-primary); }
.banner-sub { font-size: 13px; color: var(--text-muted); margin-top: 4px; }
.banner-right { display: flex; gap: 20px; }
.banner-stat { display: flex; flex-direction: column; align-items: flex-end; }
.banner-stat-label { font-size: 11px; color: var(--text-muted); }
.banner-stat-val { font-size: 14px; font-weight: 600; color: var(--text-primary); margin-top: 2px; }

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.charts-grid {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
}
.chart-card {
  flex: 1;
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 20px;
}
.chart-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}
.chart-title { font-size: 13px; font-weight: 600; color: var(--text-secondary); }

.source-rank-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 20px;
  margin-bottom: 20px;
}

.platform-ranks-grid {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 20px;
}

.table-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 20px;
}
.table-card-header {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}
.card-title { font-size: 13px; font-weight: 600; color: var(--text-secondary); }

.step-badge { font-size: 12px; color: var(--text-secondary); }
.duration-val { color: var(--accent-purple); font-weight: 600; font-variant-numeric: tabular-nums; }
</style>
