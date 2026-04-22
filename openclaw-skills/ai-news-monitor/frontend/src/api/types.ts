// API 类型定义

export interface Run {
  id: number
  date: string
  started_at: string
  finished_at: string | null
  status: 'running' | 'success' | 'failed'
  duration_seconds: number | null
  total_collected: number
  total_output: number
  error_message: string | null
}

export interface FunnelStep {
  step: string
  input: number
  output: number
  removed: number
  duration: number | null
}

export interface FunnelData {
  run: Run
  steps: FunnelStep[]
}

export interface StepDetail {
  step: string
  input_count: number
  output_count: number
  removed_count: number
  duration_seconds: number | null
  removed: RemovedItem[]
}

export interface RemovedItem {
  id: number
  title: string
  source: string
  reason: string
  reason_detail: string
  category: string
  step: string
  date: string
  run_id: number
}

export interface RawNewsItem {
  id: number
  source: string
  title: string
  link: string
  time_ago: string
  desc: string
  raw_extra: string
  collected_at: string
  filtered_by: string | null
}

export interface ConfigHistory {
  id: number
  date: string
  created_at: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  pages: number
}

export interface RunDetailResponse {
  run: Run
  steps: StepDetail[]
  per_source: { source: string; total: number; kept: number; filtered: number }[]
}
