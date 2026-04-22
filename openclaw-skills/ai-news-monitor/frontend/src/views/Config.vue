<template>
  <div class="config-page">
    <!-- 顶部 Tab 导航 -->
    <div class="config-tabs">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        class="tab-btn"
        :class="{ active: activeTab === tab.key }"
        @click="activeTab = tab.key"
      >
        <span class="tab-icon">{{ tab.icon }}</span>
        <span class="tab-label">{{ tab.label }}</span>
      </button>
    </div>

    <!-- ===================== Tab1: 拦截器阈值 ===================== -->
    <div v-show="activeTab === 'thresholds'" class="tab-content">
      <div class="config-card">
        <div class="card-header">
          <span class="card-title">⚡ 拦截器阈值配置</span>
          <button class="save-btn" @click="saveAll">💾 保存全部</button>
        </div>

        <!-- 分类数量上限 -->
        <div class="config-section">
          <div class="section-label">📂 分类数量上限</div>
          <div class="limits-grid">
            <div v-for="(_, cat) in config.limits" :key="cat" class="limit-item">
              <div class="limit-name">{{ cat }}</div>
              <div class="limit-stepper">
                <button class="step-btn" @click="config.limits[cat] = Math.max(1, config.limits[cat] - 1)">−</button>
                <span class="step-val">{{ config.limits[cat] }}</span>
                <button class="step-btn" @click="config.limits[cat] = Math.min(100, config.limits[cat] + 1)">+</button>
              </div>
            </div>
          </div>
        </div>

        <!-- BGE 阈值 -->
        <div class="config-section">
          <div class="section-label">🔁 BGE 语义去重阈值</div>
          <div class="slider-row">
            <span class="slider-hint">严格</span>
            <input type="range" v-model.number="config.bge_threshold" min="0.5" max="0.99" step="0.01" class="threshold-slider" />
            <span class="slider-hint">宽松</span>
            <span class="slider-val">{{ Number(config.bge_threshold).toFixed(2) }}</span>
          </div>
          <div class="section-hint">值越高过滤越严格，推荐 0.80–0.85</div>
        </div>
      </div>
    </div>

    <!-- ===================== Tab2: 提示词配置 ===================== -->
    <div v-show="activeTab === 'prompts'" class="tab-content">
      <div class="config-card">
        <div class="card-header">
          <span class="card-title">🤖 提示词配置</span>
          <button class="save-btn" @click="saveAll">💾 保存全部</button>
        </div>

        <!-- LLM 分类 -->
        <div class="config-section">
          <div class="section-label">🏷️ LLM 分类提示词</div>
          <div class="section-desc">决定新闻如何分类，以及哪些类型被过滤掉</div>
          <div class="prompt-tabs">
            <button
              v-for="p in promptVariants.llm_classify"
              :key="p.key"
              class="prompt-tab"
              :class="{ active: activePromptVariant.llm_classify === p.key }"
              @click="activePromptVariant.llm_classify = p.key; config.prompts.llm_classify = p.text"
            >{{ p.label }}</button>
          </div>
          <textarea
            v-model="config.prompts.llm_classify"
            class="prompt-editor"
            rows="12"
            placeholder="输入 LLM 分类提示词..."
          />
        </div>

        <!-- LLM 摘要 -->
        <div class="config-section">
          <div class="section-label">📝 LLM 摘要提示词</div>
          <div class="section-desc">控制摘要的长度和风格</div>
          <textarea
            v-model="config.prompts.llm_summary"
            class="prompt-editor"
            rows="8"
            placeholder="输入 LLM 摘要提示词..."
          />
        </div>

        <!-- 热点洞察 -->
        <div class="config-section">
          <div class="section-label">💡 热点洞察提示词</div>
          <textarea
            v-model="config.prompts.hot_insight"
            class="prompt-editor"
            rows="6"
            placeholder="输入热点洞察提示词..."
          />
        </div>
      </div>
    </div>

    <!-- ===================== Tab3: 来源管理 ===================== -->
    <div v-show="activeTab === 'sources'" class="tab-content">
      <div class="config-card">
        <div class="card-header">
          <span class="card-title">🌐 数据来源管理</span>
          <button class="save-btn" @click="saveAll">💾 保存全部</button>
        </div>
        <div class="section-desc" style="margin-bottom:16px">开启/关闭各数据源的采集开关</div>

        <div class="sources-grid">
          <div
            v-for="src in allSources"
            :key="src.key"
            class="source-card"
            :class="{ enabled: config.enabled_sources?.includes(src.key) }"
            @click="toggleSource(src.key)"
          >
            <div class="source-icon">{{ src.icon }}</div>
            <div class="source-info">
              <div class="source-name">{{ src.label }}</div>
              <div class="source-desc">{{ src.desc }}</div>
            </div>
            <div class="source-toggle">
              <div class="toggle-track" :class="{ on: config.enabled_sources?.includes(src.key) }">
                <div class="toggle-thumb" />
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- ===================== Tab4: 高级设置 ===================== -->
    <div v-show="activeTab === 'advanced'" class="tab-content">
      <div class="config-card">
        <div class="card-header">
          <span class="card-title">🔧 高级参数配置</span>
          <button class="save-btn" @click="saveAll">💾 保存全部</button>
        </div>

        <!-- 时间窗口 -->
        <div class="config-section">
          <div class="section-label">⏱️ 新闻时间窗口</div>
          <div class="slider-row">
            <span class="slider-hint">6h</span>
            <input type="range" v-model.number="config.time_window_hours" min="6" max="72" step="6" class="threshold-slider" />
            <span class="slider-hint">72h</span>
            <span class="slider-val">{{ config.time_window_hours }}h</span>
          </div>
          <div class="section-hint">只采集时间窗口内的新闻</div>
        </div>

        <!-- LLM 模型 -->
        <div class="config-section">
          <div class="section-label">🤖 LLM 模型</div>
          <el-select v-model="config.llm_model" style="width:280px">
            <el-option label="MiniMax-M2.5" value="MiniMax-M2.5" />
            <el-option label="MiniMax-M2" value="MiniMax-M2" />
            <el-option label="GPT-4o" value="gpt-4o" />
            <el-option label="Claude 3.5" value="claude-3.5-sonnet" />
            <el-option label="DeepSeek-V3" value="deepseek-v3" />
          </el-select>
        </div>

        <!-- Temperature -->
        <div class="config-section">
          <div class="section-label">🌡️ Temperature</div>
          <div class="slider-row">
            <span class="slider-hint">精确</span>
            <input type="range" v-model.number="config.temperature" min="0" max="1" step="0.05" class="threshold-slider" />
            <span class="slider-hint">创意</span>
            <span class="slider-val">{{ Number(config.temperature).toFixed(2) }}</span>
          </div>
          <div class="section-hint">控制 LLM 输出随机性，越高越有创意</div>
        </div>

        <!-- 摘要长度 -->
        <div class="config-section">
          <div class="section-label">📏 摘要长度范围</div>
          <div class="range-row">
            <div class="range-input">
              <label>最小</label>
              <el-input-number v-model="config.summary_min_chars" :min="50" :max="500" size="small" />
              <span>字</span>
            </div>
            <span class="range-sep">—</span>
            <div class="range-input">
              <label>最大</label>
              <el-input-number v-model="config.summary_max_chars" :min="50" :max="1000" size="small" />
              <span>字</span>
            </div>
          </div>
        </div>

        <!-- 热点洞察条数 -->
        <div class="config-section">
          <div class="section-label">💡 热点洞察条数</div>
          <div class="slider-row">
            <el-input-number v-model="config.hot_insight_count" :min="1" :max="10" size="small" />
            <span class="section-hint" style="margin-left:12px">每日生成的热点洞察数量</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 配置历史 -->
    <div class="config-card" style="margin-top:20px">
      <div class="card-header">
        <span class="card-title">📋 配置变更历史</span>
      </div>
      <el-table :data="configHistory" v-loading="historyLoading" stripe>
        <el-table-column prop="date" label="日期" width="140">
          <template #default="{ row }">
            <span class="date-text">{{ row.date?.slice(0,4) }}-{{ row.date?.slice(4,6) }}-{{ row.date?.slice(6,8) }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="保存时间" />
        <el-table-column label="操作" width="80">
          <template #default="{ row }">
            <button class="view-btn" @click="viewSnapshot(row)">查看</button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 快照弹窗 -->
    <el-dialog v-model="dialogVisible" title="📄 配置快照" width="600px">
      <pre class="snapshot-pre">{{ snapshotContent }}</pre>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getCurrentConfig, getConfigHistory, updateConfig } from '@/api'

const tabs = [
  { key: 'thresholds', label: '拦截器阈值', icon: '⚡' },
  { key: 'prompts', label: '提示词配置', icon: '🤖' },
  { key: 'sources', label: '来源管理', icon: '🌐' },
  { key: 'advanced', label: '高级设置', icon: '🔧' },
]

const activeTab = ref('thresholds')

const allSources = [
  { key: 'github', label: 'GitHub', desc: 'GitHub Trending', icon: '🐙' },
  { key: 'huggingface', label: 'HuggingFace', desc: '模型更新动态', icon: '🤗' },
  { key: 'openrouter', label: 'OpenRouter', desc: 'AI 模型排行', icon: '🪐' },
  { key: 'huxiu', label: '虎嗅', desc: 'AI 行业资讯', icon: '🐯' },
  { key: '量子位', label: '量子位', desc: 'AI 技术报道', icon: '⚛️' },
  { key: 'infoq', label: 'InfoQ', desc: '技术深度报道', icon: 'ℹ️' },
  { key: '36kr', label: '36kr', desc: '科技创业资讯', icon: '📡' },
]

const defaultPrompts = {
  llm_classify: `你是一个AI行业技术资讯筛选专家。请对以下新闻进行两项任务：

## 任务1: 过滤
剔除以下类型的新闻（只要符合任一条件就剔除）：
- 纯融资、债务，投资、股权相关
- 政治、宏观经济
- 纯招聘、裁员
- 纯会议活动

## 任务2: 分类
对保留的新闻进行分类：
- 国内AI资讯
- 国外AI资讯
- 智能硬件
- 其它科技资讯

输出JSON格式：
{
  "filtered_indices": [保留的新闻序号列表],
  "categories": [{"index": 序号, "category": "分类名称"}, ...]
}`,
  llm_summary: `根据以下新闻内容，生成一段100-300字的摘要，要求说清楚新闻的核心内容。

直接输出摘要，不要其它文字。`,
  hot_insight: `你是一个AI行业分析师，从以下新闻中提炼今日最重要的3条洞察。`,
}

// 预置 prompt 变体
const promptVariants = {
  llm_classify: [
    { key: 'default', label: '标准', text: defaultPrompts.llm_classify },
    { key: 'strict', label: '严格过滤', text: defaultPrompts.llm_classify.replace(/剔除以下类型[^：]+：\n- [\s\S]*?\n\n/g, '剔除更多类型：\n- 任何含数字金额的新闻\n- 任何提及个人的新闻\n- 任何带"突发"字样\n\n') },
  ]
}

const activePromptVariant = reactive({
  llm_classify: 'default'
})

const config = ref<any>({
  limits: { '国内AI资讯': 15, '国外AI资讯': 15, '智能硬件': 5, '其它科技资讯': 5 },
  keyword_filter: [],
  bge_threshold: 0.8,
  time_window_hours: 24,
  temperature: 0.7,
  hot_insight_count: 3,
  summary_min_chars: 100,
  summary_max_chars: 300,
  llm_model: 'MiniMax-M2.5',
  enabled_sources: ['github', 'huggingface', 'openrouter', 'huxiu', '量子位', 'infoq', '36kr'],
  prompts: { ...defaultPrompts }
})

const configHistory = ref<any[]>([])
const dialogVisible = ref(false)
const snapshotContent = ref('')
const historyLoading = ref(false)

function toggleSource(key: string) {
  if (!config.value.enabled_sources) config.value.enabled_sources = []
  const idx = config.value.enabled_sources.indexOf(key)
  if (idx >= 0) config.value.enabled_sources.splice(idx, 1)
  else config.value.enabled_sources.push(key)
}

async function loadConfig() {
  try {
    const result = await getCurrentConfig()
    if (result.config) {
      const saved = result.config
      config.value = {
        limits: saved.limits || config.value.limits,
        keyword_filter: saved.keyword_filter || [],
        bge_threshold: saved.bge_threshold ?? 0.8,
        time_window_hours: saved.time_window_hours ?? 24,
        temperature: saved.temperature ?? 0.7,
        hot_insight_count: saved.hot_insight_count ?? 3,
        summary_min_chars: saved.summary_min_chars ?? 100,
        summary_max_chars: saved.summary_max_chars ?? 300,
        llm_model: saved.llm_model || 'MiniMax-M2.5',
        enabled_sources: saved.enabled_sources || allSources.map(s => s.key),
        prompts: saved.prompts || { ...defaultPrompts }
      }
      activePromptVariant.llm_classify = promptVariants.llm_classify.find(
        p => p.text === config.value.prompts.llm_classify
      )?.key || 'default'
    }
  } catch {}
  await loadHistory()
}

async function loadHistory() {
  historyLoading.value = true
  try { configHistory.value = await getConfigHistory() }
  catch {}
  finally { historyLoading.value = false }
}

async function saveAll() {
  try {
    await updateConfig({ ...config.value })
    ElMessage.success('✅ 配置已保存，下次任务生效')
    await loadHistory()
  } catch (e: any) {
    ElMessage.error('❌ 保存失败: ' + (e.message || '未知错误'))
  }
}

function viewSnapshot(row: any) {
  try { snapshotContent.value = JSON.stringify(JSON.parse(row.config_json || '{}'), null, 2) }
  catch { snapshotContent.value = row.config_json || '无' }
  dialogVisible.value = true
}

onMounted(loadConfig)
</script>

<style scoped>
.config-page {}

/* ===== Tab 导航 ===== */
.config-tabs {
  display: flex;
  gap: 6px;
  margin-bottom: 20px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 8px;
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 9px 18px;
  border-radius: var(--radius-md);
  border: none;
  background: transparent;
  color: var(--text-muted);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.tab-btn:hover { background: rgba(255,255,255,0.04); color: var(--text-secondary); }

.tab-btn.active {
  background: var(--accent-blue-dim);
  color: var(--accent-blue);
}

.tab-icon { font-size: 15px; }
.tab-label {}

/* ===== 内容区 ===== */
.tab-content {}

/* ===== 卡片 ===== */
.config-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
  margin-bottom: 16px;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
}

.card-title { font-size: 14px; font-weight: 600; color: var(--text-primary); }

.save-btn {
  padding: 8px 18px;
  border-radius: var(--radius-sm);
  background: rgba(96,165,250,0.15);
  color: var(--accent-blue);
  border: 1px solid rgba(96,165,250,0.25);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}
.save-btn:hover { background: rgba(96,165,250,0.25); }

/* ===== Section ===== */
.config-section { margin-bottom: 32px; }
.config-section:last-child { margin-bottom: 0; }

.section-label {
  font-size: 12px;
  font-weight: 700;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.8px;
  margin-bottom: 8px;
}

.section-desc { font-size: 12px; color: var(--text-muted); margin-bottom: 12px; }
.section-hint { font-size: 12px; color: var(--text-muted); margin-top: 8px; }

/* ===== 分类数量上限 ===== */
.limits-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.limit-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 18px;
  background: rgba(255,255,255,0.03);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  transition: border-color var(--transition-fast);
}
.limit-item:hover { border-color: var(--border-default); }

.limit-name { font-size: 13px; color: var(--text-secondary); font-weight: 500; }

.limit-stepper { display: flex; align-items: center; gap: 10px; }
.step-val {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  min-width: 32px;
  text-align: center;
  font-variant-numeric: tabular-nums;
}

.step-btn {
  width: 28px; height: 28px;
  border-radius: 6px;
  background: rgba(255,255,255,0.06);
  border: 1px solid var(--border-subtle);
  color: var(--text-secondary);
  font-size: 16px;
  cursor: pointer;
  display: flex; align-items: center; justify-content: center;
  transition: all var(--transition-fast);
}
.step-btn:hover { background: rgba(255,255,255,0.1); color: var(--text-primary); }

/* ===== 滑块 ===== */
.slider-row { display: flex; align-items: center; gap: 12px; }
.slider-hint { font-size: 11px; color: var(--text-muted); min-width: 28px; }

.threshold-slider {
  flex: 1;
  accent-color: var(--accent-blue);
  height: 4px;
  cursor: pointer;
}

.slider-val {
  font-size: 18px;
  font-weight: 700;
  color: var(--accent-blue);
  min-width: 48px;
  text-align: right;
  font-variant-numeric: tabular-nums;
}

/* ===== Prompt 编辑器 ===== */
.prompt-tabs { display: flex; gap: 6px; margin-bottom: 10px; flex-wrap: wrap; }

.prompt-tab {
  padding: 5px 14px;
  border-radius: 20px;
  border: 1px solid var(--border-subtle);
  background: transparent;
  color: var(--text-muted);
  font-size: 12px;
  cursor: pointer;
  transition: all var(--transition-fast);
}
.prompt-tab:hover { border-color: var(--accent-blue); color: var(--accent-blue); }
.prompt-tab.active {
  background: var(--accent-blue-dim);
  border-color: rgba(96,165,250,0.3);
  color: var(--accent-blue);
  font-weight: 500;
}

.prompt-editor {
  width: 100%;
  background: rgba(0,0,0,0.3);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 16px;
  color: var(--text-secondary);
  font-size: 12.5px;
  font-family: 'JetBrains Mono', 'Fira Code', monospace;
  line-height: 1.7;
  resize: vertical;
  outline: none;
  transition: border-color var(--transition-fast);
  box-sizing: border-box;
}
.prompt-editor:focus { border-color: rgba(96,165,250,0.4); color: var(--text-primary); }
.prompt-editor::placeholder { color: var(--text-muted); }

/* ===== 来源管理 ===== */
.sources-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }

.source-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  background: rgba(255,255,255,0.02);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.source-card:hover { background: rgba(255,255,255,0.04); border-color: var(--border-default); }

.source-card.enabled {
  background: rgba(96,165,250,0.04);
  border-color: rgba(96,165,250,0.2);
}

.source-icon { font-size: 24px; flex-shrink: 0; }

.source-info { flex: 1; min-width: 0; }
.source-name { font-size: 14px; font-weight: 600; color: var(--text-primary); }
.source-desc { font-size: 12px; color: var(--text-muted); margin-top: 2px; }

/* Toggle 开关 */
.toggle-track {
  width: 36px;
  height: 20px;
  border-radius: 10px;
  background: rgba(255,255,255,0.1);
  position: relative;
  transition: background var(--transition-fast);
  flex-shrink: 0;
}
.toggle-track.on { background: rgba(96,165,250,0.4); }
.toggle-thumb {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: #71717a;
  position: absolute;
  top: 3px;
  left: 3px;
  transition: all var(--transition-fast);
}
.toggle-track.on .toggle-thumb {
  left: 19px;
  background: var(--accent-blue);
}

/* ===== 高级设置 ===== */
.range-row { display: flex; align-items: center; gap: 12px; }
.range-input { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--text-secondary); }
.range-input label { color: var(--text-muted); font-size: 12px; }
.range-sep { color: var(--text-muted); }

/* ===== 历史表格 ===== */
.date-text { font-size: 13px; color: var(--text-secondary); }
.view-btn {
  padding: 4px 12px;
  border-radius: 6px;
  background: rgba(255,255,255,0.05);
  border: 1px solid var(--border-subtle);
  color: var(--text-secondary);
  font-size: 12px;
  cursor: pointer;
  transition: all var(--transition-fast);
}
.view-btn:hover { background: rgba(255,255,255,0.08); color: var(--text-primary); }

/* ===== 快照 ===== */
.snapshot-pre {
  background: #0a0a0f;
  padding: 16px;
  border-radius: var(--radius-md);
  font-size: 12px;
  color: #34d399;
  font-family: 'JetBrains Mono', monospace;
  max-height: 400px;
  overflow-y: auto;
  line-height: 1.7;
}
</style>
