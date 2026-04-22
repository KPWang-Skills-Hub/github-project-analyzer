<template>
  <div class="home-redirect">
    <div v-if="loading" class="redirect-card">
      <div class="loading-icon">⏳</div>
      <div class="loading-text">正在加载最新采集场次...</div>
    </div>
    <div v-else-if="error" class="redirect-card">
      <div class="error-icon">⚠️</div>
      <div class="error-text">{{ error }}</div>
      <button class="retry-btn" @click="goToLatest">重试</button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getRuns } from '@/api'

const router = useRouter()
const loading = ref(true)
const error = ref('')

async function goToLatest() {
  loading.value = true
  error.value = ''
  try {
    const data = await getRuns({ days: 30, page: 1, page_size: 1 })
    if (data.runs.length > 0) {
      router.replace({ name: 'dashboard', params: { runId: data.runs[0].id } })
    } else {
      error.value = '暂无采集数据，请先运行采集脚本'
    }
  } catch (e: any) {
    error.value = '加载失败：' + (e.message || '未知错误')
  } finally {
    loading.value = false
  }
}

onMounted(goToLatest)
</script>

<style scoped>
.home-redirect {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 60vh;
}
.redirect-card {
  text-align: center;
  padding: 40px;
}
.loading-icon { font-size: 48px; margin-bottom: 16px; }
.loading-text { color: var(--text-muted); font-size: 14px; }
.error-icon { font-size: 48px; margin-bottom: 16px; }
.error-text { color: var(--text-muted); font-size: 14px; margin-bottom: 16px; }
.retry-btn {
  padding: 8px 20px;
  border-radius: var(--radius-sm);
  background: rgba(96,165,250,0.15);
  color: var(--accent-blue);
  border: 1px solid rgba(96,165,250,0.25);
  font-size: 13px;
  cursor: pointer;
}
</style>
