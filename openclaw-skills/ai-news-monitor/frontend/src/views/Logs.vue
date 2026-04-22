<template>
  <div class="logs-page">
    <div class="log-card">
      <div class="log-card-header">
        <span class="log-title">📋 运行日志</span>
        <div class="log-actions">
          <button class="action-btn" @click="refresh">🔄 刷新</button>
        </div>
      </div>
      <div class="log-container" ref="logContainerRef">
        <div v-if="loading" class="log-loading">加载中...</div>
        <div v-else-if="logLines.length" class="log-body">
          <div
            v-for="(line, i) in logLines"
            :key="i"
            class="log-line"
            :class="getLineClass(line)"
          >
            <span class="log-time">{{ extractTime(line) }}</span>
            <span class="log-content">{{ line }}</span>
          </div>
        </div>
        <div v-else class="log-empty">
          <div class="empty-icon">📋</div>
          <div class="empty-title">暂无日志数据</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAppStore } from '@/stores/app'

const store = useAppStore()
const logLines = ref<string[]>([])
const loading = ref(false)
const logContainerRef = ref<HTMLDivElement>()

function extractTime(line: string) {
  const match = line.match(/\[\d{2}:\d{2}:\d{2}\]/)
  return match ? match[0] : ''
}

function getLineClass(line: string) {
  if (line.includes('ERROR') || line.includes('Traceback')) return 'log-error'
  if (line.includes('WARN') || line.includes('⚠️')) return 'log-warn'
  if (line.includes('✅') || line.includes('完成')) return 'log-success'
  if (line.includes('▶') || line.includes('→')) return 'log-step'
  return 'log-info'
}

async function loadLogs() {
  loading.value = true
  logLines.value = []
  try {
    const resp = await fetch(`/api/logs/${store.currentDate}`)
    if (resp.ok) {
      const data = await resp.json()
      logLines.value = data.logs || []
    } else {
      logLines.value = [`日志接口返回错误: ${resp.status}`]
    }
  } catch (e: any) {
    logLines.value = [`加载失败: ${e.message}`, '提示: 后端 API 需要先启动 (uvicorn backend.api:app)']
  } finally {
    loading.value = false
  }
}

function refresh() { loadLogs() }

onMounted(loadLogs)
</script>

<style scoped>
.log-page {}

.log-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-sm);
}

.log-card-header {
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-subtle);
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.log-title { font-size: 13px; font-weight: 500; color: var(--text-secondary); }

.action-btn {
  padding: 5px 12px;
  border-radius: var(--radius-sm);
  background: rgba(255,255,255,0.05);
  border: 1px solid var(--border-subtle);
  color: var(--text-secondary);
  font-size: 12px;
  cursor: pointer;
  transition: all var(--transition-fast);
}
.action-btn:hover { background: rgba(255,255,255,0.08); color: var(--text-primary); }

.log-container {
  max-height: 520px;
  overflow-y: auto;
}

.log-loading {
  padding: 40px;
  text-align: center;
  font-size: 13px;
  color: var(--text-muted);
}

.log-body {
  padding: 12px 16px;
  font-family: 'JetBrains Mono', 'Fira Code', 'Menlo', monospace;
  font-size: 12px;
  line-height: 1.7;
}

.log-line {
  display: flex;
  gap: 14px;
  padding: 1px 0;
}
.log-time { color: #4a4a5a; flex-shrink: 0; min-width: 80px; }
.log-info .log-content { color: #8b8b9e; }
.log-step .log-content { color: #60a5fa; }
.log-warn .log-content { color: #fb923c; }
.log-error .log-content { color: #f87171; }
.log-success .log-content { color: #34d399; }

.log-empty {
  padding: 60px;
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
}
.empty-icon { font-size: 40px; margin-bottom: 10px; opacity: 0.5; }
.empty-title { font-size: 14px; color: var(--text-muted); }
</style>
