import axios from 'axios'
import type {
  Run, RemovedItem, RawNewsItem, ConfigHistory, PaginatedResponse, RunDetailResponse
} from './types'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: { 'Content-Type': 'application/json' }
})

// ---------- runs ----------

export async function getRuns(params: {
  days?: number
  page?: number
  page_size?: number
}) {
  const { data } = await api.get<{
    runs: Run[]
    total: number
    page: number
    page_size: number
    pages: number
  }>('/runs', { params })
  return data
}

/** 按日期查询所有采集场次 */
export async function getRunsByDate(date: string) {
  const { data } = await api.get<{ runs: Run[] }>(`/runs/by-date/${date}`)
  return data
}

/** 按 run_id 查询单条采集详情 */
export async function getRunById(runId: number): Promise<RunDetailResponse> {
  const { data } = await api.get<RunDetailResponse>(`/runs/${runId}`)
  return data
}

export async function getFunnel(runId: number) {
  // 漏斗数据已内嵌在 getRunById 中，前端直接用 steps 数据
  return getRunById(runId)
}

/** 指定 run 内某个 source 的原始数据排名（按分数排序）*/
export async function getSourceRanks(runId: number, source: string) {
  const { data } = await api.get<{
    source: string
    run_id: number
    total: number
    items: any[]
  }>(`/runs/${runId}/source-ranks`, { params: { source } })
  return data
}

// ---------- raw_news ----------

export async function getRawNews(params: {
  run_id?: number
  date?: string
  source?: string
  page?: number
  page_size?: number
}) {
  const { data } = await api.get<PaginatedResponse<RawNewsItem>>('/raw-news', { params })
  return data
}

// ---------- removed ----------

export async function getRemoved(params: {
  run_id?: number
  date?: string
  step?: string
  source?: string
  page?: number
  page_size?: number
}) {
  const { data } = await api.get<PaginatedResponse<RemovedItem>>('/removed', { params })
  return data
}

// ---------- config ----------

export async function getCurrentConfig() {
  const { data } = await api.get<{ config: any; date: string | null }>('/config/current')
  return data
}

export async function getConfigHistory(limit = 30) {
  const { data } = await api.get<ConfigHistory[]>(`/config/history?limit=${limit}`)
  return data
}

export async function updateConfig(config: any) {
  const { data } = await api.post('/config', { config })
  return data
}
