<template>
  <el-card>
    <template #header>
      <div class="card-header">
        <span>📋 运行日志</span>
        <el-button size="small" @click="loadLogs">🔄 刷新</el-button>
      </div>
    </template>

    <div class="log-container" ref="logContainerRef">
      <div
        v-for="(line, i) in logLines"
        :key="i"
        class="log-line"
        :class="getLineClass(line)"
      >
        <span class="log-time">{{ extractTime(line) }}</span>
        <span class="log-content">{{ line }}</span>
      </div>
      <div v-if="loading" class="log-empty">加载中...</div>
      <div v-else-if="!logLines.length" class="log-empty">暂无日志数据</div>
    </div>
  </el-card>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'

const props = defineProps<{ date: string }>()

const logLines = ref<string[]>([])
const loading = ref(false)
const logContainerRef = ref<HTMLDivElement>()

function extractTime(line: string) {
  const match = line.match(/\[\d{2}:\d{2}:\d{2}\]/)
  return match ? match[0] : ''
}

function getLineClass(line: string) {
  if (line.includes('ERROR') || line.includes('失败') || line.includes('Traceback')) return 'log-error'
  if (line.includes('WARN') || line.includes('⚠️')) return 'log-warn'
  if (line.includes('✅') || line.includes('完成')) return 'log-success'
  if (line.includes('▶') || line.includes('→')) return 'log-step'
  return 'log-info'
}

async function loadLogs() {
  loading.value = true
  logLines.value = []
  try {
    const resp = await fetch(`/api/logs/${props.date}`)
    if (resp.ok) {
      const data = await resp.json()
      logLines.value = data.logs || []
    } else {
      logLines.value = [`日志接口返回错误: ${resp.status}`]
    }
  } catch (e: any) {
    logLines.value = [`加载失败: ${e.message}`, '提示: 后端 API 服务需要先启动 (uvicorn backend.api:app)']
  } finally {
    loading.value = false
  }
}

onMounted(loadLogs)
</script>

<style scoped>
.log-container {
  background: #0a0a14;
  padding: 12px;
  border-radius: 4px;
  max-height: 500px;
  overflow-y: auto;
  font-family: 'JetBrains Mono', 'Fira Code', 'Menlo', monospace;
  font-size: 12px;
}
.log-line {
  display: flex;
  gap: 12px;
  padding: 2px 0;
  line-height: 1.6;
}
.log-time {
  color: #5c6178;
  flex-shrink: 0;
}
.log-info .log-content { color: #939bb0; }
.log-step .log-content { color: #5b8def; }
.log-warn .log-content { color: #e89c38; }
.log-error .log-content { color: #e05c5c; }
.log-success .log-content { color: #3eb98a; }
.log-empty {
  color: #5c6178;
  text-align: center;
  padding: 20px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
