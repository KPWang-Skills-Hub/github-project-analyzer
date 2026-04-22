<template>
  <div class="raw-news-page">
    <!-- 筛选栏 -->
    <div class="filter-bar">
      <div class="filter-group">
        <el-date-picker
          v-model="selectedDate"
          type="date"
          placeholder="选择日期"
          format="YYYY-MM-DD"
          value-format="YYYYMMDD"
          style="width: 150px"
          @change="onDateChange"
        />
        <el-select v-model="selectedRunId" placeholder="全部场次" clearable style="width: 200px">
          <el-option label="全部场次" :value="undefined" />
          <el-option v-for="run in runList" :key="run.id" :label="formatRunLabel(run)" :value="run.id" />
        </el-select>
        <el-select v-model="filterSource" clearable placeholder="全部来源" style="width: 130px">
          <el-option v-for="src in store.sources" :key="src.value" :label="src.label" :value="src.value" />
        </el-select>
        <button class="query-btn" @click="page = 1; loadData()">查询</button>
      </div>
      <div class="stats-bar" v-if="sourceStats.length">
        <span class="stats-label">采集统计：</span>
        <span v-for="st in sourceStats" :key="st.source" class="stats-chip">
          {{ sourceLabel(st.source) }}
          <span class="stats-num">{{ st.total }}</span>
          <span class="stats-kept">✓{{ st.kept }}</span>
          <span class="stats-filtered">✗{{ st.filtered }}</span>
        </span>
      </div>
    </div>

    <!-- 骨架 -->
    <div v-if="loading" class="table-card">
      <el-skeleton :rows="8" animated />
    </div>

    <!-- 表格 -->
    <div v-else-if="tableData.length" class="table-card">
      <el-table :data="tableData">
        <el-table-column prop="source" label="来源" width="120">
          <template #default="{ row }">
            <span class="source-badge" :class="`src-${row.source}`">
              {{ sourceLabel(row.source) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="标题" min-width="280" show-overflow-tooltip />
        <el-table-column prop="time_ago" label="时间" width="120" />
        <el-table-column prop="desc" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="filtered_by" label="状态" width="140">
          <template #default="{ row }">
            <span v-if="row.filtered_by" class="status-pill filtered">
              <span class="dot" />{{ interceptorLabel(row.filtered_by) }}
            </span>
            <span v-else class="status-pill kept">
              <span class="dot" />保留
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="80" align="center">
          <template #default="{ row }">
            <a v-if="row.link" :href="row.link" target="_blank" class="link-text">原文 ↗</a>
            <span v-else class="no-link">-</span>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :page-sizes="[20, 50, 100, 200]"
          :total="total"
          layout="sizes, prev, pager, next"
          @current-change="loadData"
          @size-change="page = 1; loadData()"
        />
      </div>
    </div>

    <!-- 空状态 -->
    <div v-else class="state-card">
      <div class="state-icon">📥</div>
      <div class="state-title">暂无原始数据</div>
      <div class="state-desc">当日还没有采集任务，请确认后端服务已正常运行</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { getRawNews, getRunsByDate } from '@/api'
import { useAppStore } from '@/stores/app'
import type { Run } from '@/api/types'

const store = useAppStore()
const tableData = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(50)
const filterSource = ref('')
const filterStatus = ref('')
const loading = ref(false)

// 日期和场次筛选
const today = new Date()
const selectedDate = ref(
  today.getFullYear().toString() +
  (today.getMonth()+1).toString().padStart(2,'0') +
  today.getDate().toString().padStart(2,'0')
)
const selectedRunId = ref<number | undefined>(undefined)
const runList = ref<Run[]>([])

function formatRunLabel(run: Run) {
  const t = new Date(run.started_at)
  return `${t.getHours().toString().padStart(2,'0')}:${t.getMinutes().toString().padStart(2,'0')} · ${run.total_collected}条`
}

async function loadRunList(date: string) {
  try {
    const data = await getRunsByDate(date)
    runList.value = data.runs
  } catch { runList.value = [] }
}

function onDateChange(date: string) {
  selectedRunId.value = undefined
  page.value = 1
  loadRunList(date)
  loadData()
}

const sourceStats = computed(() => {
  const stats: Record<string, any> = {}
  for (const item of tableData.value) {
    if (!stats[item.source]) stats[item.source] = { total: 0, kept: 0, filtered: 0 }
    stats[item.source].total++
    if (item.filtered_by) stats[item.source].filtered++
    else stats[item.source].kept++
  }
  return Object.entries(stats).map(([source, data]) => ({ source, ...data as any }))
})

function sourceLabel(src: string) { return store.sources.find(s => s.value === src)?.label || src }
function interceptorLabel(step: string) { return store.interceptors.find(s => s.value === step)?.label || step }

async function loadData() {
  loading.value = true
  try {
    const result = await getRawNews({
      run_id: selectedRunId.value || undefined,
      date: selectedRunId.value ? undefined : (selectedDate.value || undefined),
      source: filterSource.value || undefined,
      page: page.value, page_size: pageSize.value
    })
    let items = result.items
    if (filterStatus.value === 'kept') items = items.filter((i: any) => !i.filtered_by)
    if (filterStatus.value === 'filtered') items = items.filter((i: any) => !!i.filtered_by)
    tableData.value = items
    total.value = result.total
  } finally { loading.value = false }
}

onMounted(async () => { await loadRunList(selectedDate.value); await loadData() })
</script>

<style scoped>
.raw-news-page {}

/* 筛选栏 */
.filter-bar {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 16px 20px;
  margin-bottom: 16px;
}
.filter-group { display: flex; gap: 12px; align-items: center; margin-bottom: 12px; }

.query-btn {
  padding: 7px 18px;
  border-radius: var(--radius-sm);
  background: rgba(96,165,250,0.15);
  color: var(--accent-blue);
  border: 1px solid rgba(96,165,250,0.25);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}
.query-btn:hover { background: rgba(96,165,250,0.25); }

.stats-bar { display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }
.stats-label { font-size: 12px; color: var(--text-muted); }
.stats-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  border-radius: 6px;
  background: rgba(255,255,255,0.04);
  border: 1px solid var(--border-subtle);
  font-size: 12px;
  color: var(--text-secondary);
}
.stats-num { font-weight: 600; color: var(--text-primary); }
.stats-kept { color: var(--accent-green); }
.stats-filtered { color: var(--accent-orange); }

/* 表格卡片 */
.table-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 20px;
  animation: fadeInUp 0.3s ease both;
}

/* 来源标签 */
.source-badge {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
}
.src-huxiu { background: rgba(251,146,60,0.12); color: #fb923c; }
.src-量子位 { background: rgba(96,165,250,0.12); color: #60a5fa; }
.src-infoq { background: rgba(167,139,250,0.12); color: #a78bfa; }
.src-36kr { background: rgba(52,211,153,0.12); color: #34d399; }
.src-default { background: rgba(255,255,255,0.06); color: var(--text-secondary); }

/* 状态圆点 */
.status-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 500;
}
.status-pill .dot {
  width: 6px; height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}
.kept { color: var(--accent-green); }
.kept .dot { background: var(--accent-green); }
.filtered { color: var(--accent-orange); }
.filtered .dot { background: var(--accent-orange); }

/* 链接 */
.link-text {
  font-size: 12px;
  color: var(--accent-blue);
  text-decoration: none;
  transition: color var(--transition-fast);
}
.link-text:hover { color: #93c5fd; text-decoration: underline; }
.no-link { color: var(--text-muted); font-size: 12px; }

/* 分页 */
.pagination-wrap {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

/* 空状态 */
.state-card {
  display: flex; flex-direction: column; align-items: center;
  padding: 80px 0; text-align: center;
}
.state-icon { font-size: 48px; margin-bottom: 16px; opacity: 0.5; }
.state-title { font-size: 15px; color: var(--text-primary); font-weight: 600; margin-bottom: 6px; }
.state-desc { font-size: 13px; color: var(--text-muted); }

@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
