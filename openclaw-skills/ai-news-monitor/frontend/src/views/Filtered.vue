<template>
  <div class="filtered-page">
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
        <el-select v-model="filterStep" clearable placeholder="全部拦截器" style="width: 150px">
          <el-option v-for="it in store.interceptors" :key="it.value" :label="it.label" :value="it.value" />
        </el-select>
        <el-select v-model="filterSource" clearable placeholder="全部来源" style="width: 130px">
          <el-option v-for="src in store.sources" :key="src.value" :label="src.label" :value="src.value" />
        </el-select>
        <button class="query-btn" @click="page = 1; loadData()">查询</button>
      </div>
      <div class="filter-chips">
        <span class="filter-label">快速筛选：</span>
        <button
          v-for="st in store.interceptors"
          :key="st.value"
          class="chip-btn"
          :class="{ active: filterStep === st.value }"
          @click="filterStep = filterStep === st.value ? '' : st.value; page = 1; loadData()"
        >{{ st.label }}</button>
      </div>
    </div>

    <!-- 骨架 -->
    <div v-if="loading" class="table-card">
      <el-skeleton :rows="8" animated />
    </div>

    <!-- 表格 -->
    <div v-else-if="tableData.length" class="table-card">
      <el-table :data="tableData">
        <el-table-column type="expand" width="40">
          <template #default="{ row }">
            <div class="expand-content">
              <p><strong>标题：</strong>{{ row.title }}</p>
              <p v-if="row.reason_detail || row.reason"><strong>原因：</strong>{{ row.reason_detail || row.reason }}</p>
              <p v-if="row.category"><strong>分类：</strong>{{ row.category }}</p>
              <p><strong>日期：</strong>{{ row.date }}</p>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="source" label="来源" width="110">
          <template #default="{ row }">
            <span class="source-badge" :class="`src-${row.source}`">
              {{ sourceLabel(row.source) }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="step" label="拦截器" width="130">
          <template #default="{ row }">
            <span v-if="row.step" class="step-tag">{{ interceptorLabel(row.step) }}</span>
            <span v-else style="color:var(--text-muted)">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="标题" min-width="280" show-overflow-tooltip />
        <el-table-column prop="reason" label="过滤原因" min-width="160" show-overflow-tooltip>
          <template #default="{ row }">
            <span v-if="row.reason" class="reason-text">{{ row.reason }}</span>
            <span v-else style="color:var(--text-muted)">-</span>
          </template>
        </el-table-column>
        <el-table-column prop="date" label="日期" width="100" />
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
      <div class="state-icon">🗑️</div>
      <div class="state-title">没有过滤记录</div>
      <div class="state-desc">当日所有新闻都被保留了，或者还没有采集数据</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getRemoved, getRunsByDate } from '@/api'
import { useAppStore } from '@/stores/app'
import type { Run } from '@/api/types'

const store = useAppStore()
const route = useRoute()

const tableData = ref<any[]>([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(50)
const filterStep = ref('')
const filterSource = ref('')
const filterKeyword = ref('')
const loading = ref(false)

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

function sourceLabel(src: string) { return store.sources.find(s => s.value === src)?.label || src }
function interceptorLabel(step: string) { return store.interceptors.find(s => s.value === step)?.label || step }

async function loadData() {
  loading.value = true
  try {
    const result = await getRemoved({
      run_id: selectedRunId.value || undefined,
      date: selectedRunId.value ? undefined : (selectedDate.value || undefined),
      step: filterStep.value || undefined,
      source: filterSource.value || undefined,
      page: page.value, page_size: pageSize.value
    })
    let items = result.items
    if (filterKeyword.value) {
      const kw = filterKeyword.value.toLowerCase()
      items = items.filter((i: any) => i.title.toLowerCase().includes(kw))
    }
    tableData.value = items
    total.value = result.total
  } finally { loading.value = false }
}

onMounted(async () => {
  if (route.query.step) filterStep.value = route.query.step as string
  await loadRunList(selectedDate.value)
  await loadData()
})
</script>

<style scoped>
.filtered-page {}

.filter-bar {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 16px 20px;
  margin-bottom: 16px;
}
.filter-group { display: flex; gap: 12px; align-items: center; margin-bottom: 12px; flex-wrap: wrap; }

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

.filter-chips { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.filter-label { font-size: 12px; color: var(--text-muted); }
.chip-btn {
  padding: 3px 10px;
  border-radius: 6px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  background: rgba(255,255,255,0.04);
  border: 1px solid var(--border-subtle);
  color: var(--text-secondary);
  transition: all var(--transition-fast);
}
.chip-btn:hover { background: rgba(255,255,255,0.07); color: var(--text-primary); }
.chip-btn.active { background: rgba(251,146,60,0.12); border-color: rgba(251,146,60,0.3); color: var(--accent-orange); }

.table-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 20px;
  animation: fadeInUp 0.3s ease both;
}

.source-badge {
  display: inline-block; padding: 3px 10px; border-radius: 6px; font-size: 12px; font-weight: 500;
}
.src-huxiu { background: rgba(251,146,60,0.12); color: #fb923c; }
.src-量子位 { background: rgba(96,165,250,0.12); color: #60a5fa; }
.src-infoq { background: rgba(167,139,250,0.12); color: #a78bfa; }
.src-default { background: rgba(255,255,255,0.06); color: var(--text-secondary); }

.step-tag {
  display: inline-block; padding: 3px 10px; border-radius: 6px; font-size: 12px; font-weight: 500;
  background: rgba(167,139,250,0.1); color: #a78bfa;
}

.reason-text { color: var(--accent-orange); font-size: 12px; }

.expand-content {
  padding: 8px 20px;
  background: rgba(0,0,0,0.2);
  border-radius: var(--radius-sm);
}
.expand-content p { margin: 4px 0; font-size: 13px; color: var(--text-secondary); }
.expand-content strong { color: var(--text-primary); font-weight: 500; }

.pagination-wrap { display: flex; justify-content: flex-end; margin-top: 16px; }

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
