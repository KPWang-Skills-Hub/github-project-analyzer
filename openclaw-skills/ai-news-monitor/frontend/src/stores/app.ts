import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useAppStore = defineStore('app', () => {
  // 当前选中的日期
  const currentDate = ref(new Date().toISOString().slice(0, 10).replace(/-/g, ''))

  // 数据源列表
  const sources = [
    { value: 'huxiu', label: '虎嗅' },
    { value: 'infoq', label: 'InfoQ' },
    { value: '量子位', label: '量子位' },
    { value: 'huggingface', label: 'HuggingFace' },
    { value: 'github', label: 'GitHub' },
    { value: 'openrouter', label: 'OpenRouter' }
  ]

  // 拦截器列表
  const interceptors = [
    { value: 'time_filter', label: '时间过滤' },
    { value: 'keyword_filter', label: '关键词过滤' },
    { value: 'bge_dedup', label: '语义去重' },
    { value: 'llm_classify', label: 'LLM分类' },
    { value: 'llm_summary', label: 'LLM摘要' }
  ]

  function setCurrentDate(date: string) {
    currentDate.value = date
  }

  return { currentDate, sources, interceptors, setCurrentDate }
})
