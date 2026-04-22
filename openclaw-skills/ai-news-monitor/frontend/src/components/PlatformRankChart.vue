<template>
  <div class="platform-rank-chart">
    <div class="chart-header">
      <span class="chart-title">{{ title }}</span>
      <span class="chart-badge" :style="{ background: badgeColor + '20', color: badgeColor }">
        {{ source }}
      </span>
    </div>
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner" />
      <span>加载中...</span>
    </div>
    <div v-else-if="!items.length" class="empty-state">
      暂无数据
    </div>
    <div v-else class="rank-list">
      <div
        v-for="(row, idx) in items"
        :key="row.id"
        class="rank-item"
        :style="{ animationDelay: idx * 30 + 'ms' }"
      >
        <!-- 排名 + 标题 + 描述 -->
        <div class="rank-left">
          <div class="rank-num" :class="`rank-${idx + 1}`">{{ idx + 1 }}</div>
          <div class="rank-content">
            <div class="rank-title-row">
              <a :href="row.link" target="_blank" class="rank-title" :title="row.title">
                {{ row.title }}
              </a>
              <span v-if="row.time_ago" class="time-tag">{{ row.time_ago }}</span>
            </div>
            <div v-if="row.desc" class="rank-desc">{{ row.desc }}</div>

            <!-- 平台指标标签 -->
            <div class="rank-tags">
              <!-- GitHub -->
              <template v-if="source === 'github'">
                <span v-if="row.stars" class="tag tag-star">
                  <span class="tag-icon">⭐</span> {{ formatNum(row.stars) }} stars
                </span>
                <span v-if="row.forks" class="tag">
                  <span class="tag-icon">🍴</span> {{ formatNum(row.forks) }} forks
                </span>
                <span v-if="row.language" class="tag tag-lang">{{ row.language }}</span>
              </template>
              <!-- HuggingFace -->
              <template v-if="source === 'huggingface'">
                <span v-if="row.downloads" class="tag">
                  <span class="tag-icon">⬇️</span> {{ formatNum(row.downloads) }} 下载
                </span>
                <span v-if="row.likes" class="tag tag-star">
                  <span class="tag-icon">❤️</span> {{ formatNum(row.likes) }} likes
                </span>
                <span v-if="row.pipeline_tag" class="tag tag-lang">{{ row.pipeline_tag }}</span>
              </template>
              <!-- OpenRouter -->
              <template v-if="source === 'openrouter'">
                <span v-if="row.price" class="tag">
                  <span class="tag-icon">💰</span> {{ row.price }}
                </span>
                <span v-if="row.context_length" class="tag">
                  <span class="tag-icon">📏</span> {{ formatContext(row.context_length) }}
                </span>
                <span v-if="row.tokens" class="tag">
                  <span class="tag-icon">🔢</span> {{ formatNum(row.tokens) }} tokens
                </span>
              </template>
            </div>
          </div>
        </div>

        <!-- 分数 -->
        <div class="rank-score-col">
          <div class="score-val" :style="{ color: scoreColor }">
            {{ formatScore(row.score) }}
          </div>
          <div class="score-label">{{ scoreLabel }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted } from 'vue'

interface RankItem {
  id: number
  title: string
  link: string
  score: number
  time_ago: string
  desc: string
  raw_extra: string
  [key: string]: any
}

const props = defineProps<{
  runId: number
  source: 'github' | 'huggingface' | 'openrouter'
  title: string
  badgeColor: string
  scoreColor: string
  scoreLabel: string
}>()

const loading = ref(false)
const items = ref<RankItem[]>([])

function formatNum(n: number | string | undefined): string {
  if (n === undefined || n === null || n === '') return ''
  const num = Number(n)
  if (isNaN(num)) return String(n)
  if (num >= 1_000_000) return (num / 1_000_000).toFixed(1) + 'M'
  if (num >= 1_000) return (num / 1_000).toFixed(1) + 'K'
  return num.toLocaleString()
}

function formatContext(n: number | string | undefined): string {
  if (n === undefined || n === null || n === '') return ''
  const num = Number(n)
  if (isNaN(num)) return String(n)
  if (num >= 1000) return (num / 1000).toFixed(0) + 'K'
  return num.toLocaleString()
}

function formatScore(score: number | string | undefined): string {
  if (score === undefined || score === null || score === '') return '0'
  const num = Number(score)
  if (isNaN(num)) return String(score)
  if (num >= 10000) return (num / 10000).toFixed(1) + 'w'
  if (num >= 1000) return num.toFixed(0)
  return num.toFixed(2)
}

function parseExtra(item: RankItem) {
  try {
    const extra = JSON.parse(item.raw_extra || '{}')
    Object.assign(item, extra)

    if (props.source === 'github') {
      item.score = parseFloat(extra.total_score || extra.stars || 0)
    } else if (props.source === 'huggingface') {
      item.score = parseFloat(extra.trendingScore || extra.downloads || 0)
    } else if (props.source === 'openrouter') {
      item.score = parseFloat(extra.rank || 0)
    }
    return item
  } catch {
    return item
  }
}

async function load() {
  if (!props.runId) return
  loading.value = true
  try {
    const { getSourceRanks } = await import('@/api')
    const res = await getSourceRanks(props.runId, props.source)
    items.value = (res.items || []).map((it: any) => parseExtra(it))
  } catch {
    items.value = []
  } finally {
    loading.value = false
  }
}

onMounted(load)
watch(() => props.runId, load)
</script>

<style scoped>
.platform-rank-chart {
  background: rgba(255,255,255,0.03);
  border: 1px solid rgba(255,255,255,0.07);
  border-radius: 12px;
  padding: 16px;
}

.chart-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 14px;
}

.chart-title {
  font-size: 14px;
  font-weight: 600;
  color: #e8ecf8;
}

.chart-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: 20px;
}

.loading-state,
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 10px;
  height: 160px;
  color: #8e96ab;
  font-size: 13px;
}

.loading-spinner {
  width: 24px;
  height: 24px;
  border: 2px solid rgba(255,255,255,0.1);
  border-top-color: #5b8def;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }

.rank-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: none;
  overflow-y: visible;
}

.rank-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 10px 12px;
  background: rgba(255,255,255,0.02);
  border-radius: 8px;
  border: 1px solid rgba(255,255,255,0.04);
  transition: background 0.15s, border-color 0.15s;
  animation: fadeSlideIn 0.3s ease both;
}

.rank-item:hover {
  background: rgba(255,255,255,0.05);
  border-color: rgba(255,255,255,0.08);
}

@keyframes fadeSlideIn {
  from { opacity: 0; transform: translateY(6px); }
  to { opacity: 1; transform: translateY(0); }
}

.rank-left {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  flex: 1;
  min-width: 0;
}

.rank-num {
  width: 24px;
  height: 24px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 700;
  flex-shrink: 0;
  margin-top: 1px;
  background: rgba(255,255,255,0.06);
  color: #8e96ab;
}

.rank-num.rank-1 { background: rgba(234,179,58,0.2); color: #eab33a; }
.rank-num.rank-2 { background: rgba(148,163,184,0.15); color: #94a3b8; }
.rank-num.rank-3 { background: rgba(180,120,60,0.15); color: #b4783c; }

.rank-content {
  flex: 1;
  min-width: 0;
}

.rank-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.rank-title {
  font-size: 13px;
  font-weight: 600;
  color: #c5cce0;
  text-decoration: none;
  transition: color 0.15s;
  line-height: 1.4;
}

.rank-title:hover { color: #5b8def; }

.time-tag {
  font-size: 10px;
  color: #6b7280;
  background: rgba(255,255,255,0.05);
  padding: 1px 6px;
  border-radius: 4px;
  white-space: nowrap;
  flex-shrink: 0;
}

.rank-desc {
  font-size: 11px;
  color: #6b7280;
  margin-top: 4px;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.rank-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 6px;
}

.tag {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  font-size: 10px;
  color: #8e96ab;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.07);
  padding: 2px 8px;
  border-radius: 4px;
  white-space: nowrap;
}

.tag-icon { font-size: 10px; }

.tag-star {
  color: #eab33a;
  border-color: rgba(234,179,58,0.2);
}

.tag-lang {
  color: #a78bfa;
  border-color: rgba(167,139,250,0.2);
}

.rank-score-col {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  flex-shrink: 0;
  padding-top: 2px;
}

.score-val {
  font-size: 14px;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
  line-height: 1.2;
}

.score-label {
  font-size: 9px;
  color: #6b7280;
  margin-top: 2px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
</style>
