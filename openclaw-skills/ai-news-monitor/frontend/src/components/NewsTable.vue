<template>
  <el-table
    :data="data"
    row-key="id"
    :expand-row-keys="expandedRows"
    @expand-change="onExpand"
    :row-class-name="rowClassName"
  >
    <el-table-column type="expand">
      <template #default="{ row }">
        <div class="expanded-content">
          <p><strong>标题：</strong>{{ row.title }}</p>
          <p v-if="row.reason_detail || row.reason">
            <strong>原因详情：</strong>{{ row.reason_detail || row.reason || '无' }}
          </p>
          <p v-if="row.category"><strong>分类：</strong>{{ row.category || '无' }}</p>
          <p><strong>日期：</strong>{{ row.date }}</p>
        </div>
      </template>
    </el-table-column>

    <el-table-column prop="source" label="来源" width="90">
      <template #default="{ row }">
        <el-tag size="small">{{ sourceLabel(row.source) }}</el-tag>
      </template>
    </el-table-column>

    <el-table-column prop="step" label="拦截器" width="130">
      <template #default="{ row }">
        <el-tag v-if="row.step" type="danger" size="small">{{ interceptorLabel(row.step) }}</el-tag>
        <span v-else style="color:var(--text-muted)">-</span>
      </template>
    </el-table-column>

    <el-table-column prop="title" label="标题" min-width="300" show-overflow-tooltip />

    <el-table-column prop="reason" label="过滤原因" min-width="150" show-overflow-tooltip>
      <template #default="{ row }">
        <span v-if="row.reason" style="color:var(--accent-orange)">{{ row.reason }}</span>
        <span v-else style="color:var(--text-muted)">-</span>
      </template>
    </el-table-column>

    <el-table-column prop="date" label="日期" width="100" />
  </el-table>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useAppStore } from '@/stores/app'

defineProps<{
  data: any[]
}>()

const store = useAppStore()
const expandedRows = ref<string[]>([])

function sourceLabel(src: string) {
  return store.sources.find(s => s.value === src)?.label || src
}

function interceptorLabel(step: string) {
  return store.interceptors.find(s => s.value === step)?.label || step
}

function onExpand(row: any) {
  const idx = expandedRows.value.indexOf(row.id)
  if (idx >= 0) {
    expandedRows.value.splice(idx, 1)
  } else {
    expandedRows.value.push(row.id)
  }
}

function rowClassName({ row }: { row: any }) {
  if (row.filtered_by) return 'row-filtered'
  return ''
}
</script>

<style scoped>
.expanded-content {
  padding: 8px 16px;
}
.expanded-content p {
  margin: 4px 0;
  font-size: 13px;
  color: var(--text-secondary);
}
.expanded-content strong {
  color: var(--text-primary);
}
:deep(.row-filtered) {
  background-color: rgba(239, 68, 68, 0.04) !important;
}
</style>
