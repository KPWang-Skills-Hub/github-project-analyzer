<template>
  <el-config-provider :locale="zhCn">
    <el-container class="app-container">
      <!-- 侧边栏 -->
      <el-aside width="240px" class="sidebar">
        <div class="sidebar-logo">
          <div class="logo-icon-wrap">
            <svg width="28" height="28" viewBox="0 0 28 28" fill="none">
              <circle cx="14" cy="14" r="13" stroke="#60a5fa" stroke-width="2"/>
              <circle cx="14" cy="14" r="6" fill="#60a5fa"/>
              <line x1="14" y1="1" x2="14" y2="6" stroke="#34d399" stroke-width="2" stroke-linecap="round"/>
              <line x1="14" y1="22" x2="14" y2="27" stroke="#34d399" stroke-width="2" stroke-linecap="round"/>
              <line x1="1" y1="14" x2="6" y2="14" stroke="#34d399" stroke-width="2" stroke-linecap="round"/>
              <line x1="22" y1="14" x2="27" y2="14" stroke="#34d399" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </div>
          <span class="logo-text">AI资讯监控</span>
        </div>

        <div class="sidebar-menu-wrap">
          <nav class="nav-list">
            <router-link
              v-for="item in navItems"
              :key="item.name"
              :to="item.path"
              class="nav-item"
              :class="{ active: item.names.includes(route.name as string) }"
            >
              <span class="nav-icon">{{ item.icon }}</span>
              <span class="nav-label">{{ item.label }}</span>
              <span v-if="item.names.includes(route.name as string)" class="nav-indicator" />
            </router-link>
          </nav>
        </div>

        <div class="sidebar-footer">
          <div class="version-tag">v1.0</div>
        </div>
      </el-aside>

      <!-- 主内容 -->
      <el-container class="main-wrapper">
        <!-- 顶栏 -->
        <el-header class="topbar">
          <div class="topbar-left" />
          <div class="topbar-right">
            <div class="status-indicator" :class="`status-${runStatus}`">
              <span class="status-dot" />
              <span class="status-text">{{ runStatusText }}</span>
            </div>
            <div class="time-display">{{ currentTime }}</div>
          </div>
        </el-header>

        <!-- 页面内容 -->
        <el-main class="main-content">
          <router-view v-slot="{ Component, route }">
            <transition name="page-fade-slide" mode="out-in" :key="route.path">
              <component :is="Component" />
            </transition>
          </router-view>
        </el-main>
      </el-container>
    </el-container>
  </el-config-provider>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'
const route = useRoute()

const currentTime = ref('')
const runStatus = ref<'running' | 'success' | 'failed' | 'none'>('none')

const navItems = [
  { path: '/', name: 'home', label: '概览', icon: '📊', names: ['home', 'dashboard'] },
  { path: '/raw-news', name: 'raw-news', label: '原始数据', icon: '📥', names: ['raw-news'] },
  { path: '/filtered', name: 'filtered', label: '过滤明细', icon: '🗑️', names: ['filtered'] },
  { path: '/config', name: 'config', label: '配置管理', icon: '⚙️', names: ['config'] },
  { path: '/logs', name: 'logs', label: '日志中心', icon: '📋', names: ['logs'] },
]

const runStatusText = computed(() => ({
  running: '运行中',
  success: '已完成',
  failed: '失败',
  none: '无数据'
}[runStatus.value]))

let timer: number
onMounted(() => {
  timer = window.setInterval(() => {
    currentTime.value = new Date().toLocaleString('zh-CN', {
      month: '2-digit', day: '2-digit',
      hour: '2-digit', minute: '2-digit', second: '2-digit',
      hour12: false
    })
  }, 1000)
})
onUnmounted(() => clearInterval(timer))
</script>

<style>
*, *::before, *::after { margin: 0; padding: 0; box-sizing: border-box; }

:root {
  --bg-primary: #0f1117;
  --bg-secondary: #16181f;
  --bg-tertiary: #1c1d26;
  --bg-elevated: #1e2029;

  --text-primary: #e8ecf8;
  --text-secondary: #8e96ab;
  --text-muted: #646880;

  --border-subtle: rgba(255, 255, 255, 0.055);
  --border-default: rgba(255, 255, 255, 0.1);

  --accent-blue: #5b8def;
  --accent-blue-dim: rgba(91, 141, 239, 0.12);
  --accent-green: #3eb98a;
  --accent-green-dim: rgba(62, 185, 138, 0.12);
  --accent-orange: #e89c38;
  --accent-orange-dim: rgba(232, 156, 56, 0.12);
  --accent-red: #e05c5c;
  --accent-red-dim: rgba(224, 92, 92, 0.12);
  --accent-purple: #9b82f5;

  --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.08);
  --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.1);
  --shadow-lg: 0 8px 24px rgba(0, 0, 0, 0.12);

  --radius-sm: 8px;
  --radius-md: 10px;
  --radius-lg: 14px;

  --transition-fast: 0.15s ease;
  --transition-base: 0.2s ease;
  --transition-slow: 0.3s ease;
}

html, body {
  background: var(--bg-primary);
  color: var(--text-primary);
  font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', sans-serif;
  font-size: 14px;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}

#app { height: 100vh; overflow: hidden; }

.app-container { height: 100vh; background: var(--bg-primary); }

/* ========== Sidebar ========== */
.sidebar {
  width: 240px !important;
  background: #12141c !important;
  border-right: 1px solid rgba(255,255,255,0.05) !important;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar-logo {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 24px 20px 20px;
  border-bottom: 1px solid rgba(255,255,255,0.05);
}

.logo-icon-wrap {
  width: 36px;
  height: 36px;
  background: rgba(255,255,255,0.05);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
}

.logo-text { font-size: 15px; font-weight: 600; color: #dde0ea; letter-spacing: -0.2px; }

.sidebar-menu-wrap { flex: 1; padding: 16px 12px; overflow-y: auto; }

.nav-list { display: flex; flex-direction: column; gap: 2px; }

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 11px 14px;
  border-radius: var(--radius-md);
  text-decoration: none;
  color: #7c8099;
  font-size: 14px;
  font-weight: 450;
  transition: all var(--transition-fast);
}

.nav-item:hover { background: rgba(255,255,255,0.05); color: #b0b4cc; }

.nav-item.active { background: rgba(91,141,239,0.15); color: #5b8def; font-weight: 500; }

.nav-icon { font-size: 16px; flex-shrink: 0; }
.nav-label { flex: 1; }

.nav-indicator {
  position: absolute;
  right: 10px;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #5b8def;
}

.sidebar-footer { padding: 16px 20px; border-top: 1px solid rgba(255,255,255,0.05); }
.version-tag { font-size: 11px; color: #4a4d60; font-weight: 500; letter-spacing: 0.5px; }

/* ========== Topbar ========== */
.topbar {
  height: 64px !important;
  background: #12141c !important;
  border-bottom: 1px solid rgba(255,255,255,0.05) !important;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px !important;
  flex-shrink: 0;
}

.topbar-left, .topbar-right { display: flex; align-items: center; gap: 20px; }

.time-display { font-size: 13px; color: #5c6178; font-variant-numeric: tabular-nums; }

.status-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 5px 12px;
  border-radius: 20px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.05);
}

.status-dot { width: 7px; height: 7px; border-radius: 50%; flex-shrink: 0; }
.status-none .status-dot { background: #5c6178; }
.status-success .status-dot { background: var(--accent-green); }
.status-running .status-dot { background: var(--accent-orange); animation: status-pulse 1.5s ease-in-out infinite; }
.status-failed .status-dot { background: var(--accent-red); }

.status-text { font-size: 12px; font-weight: 500; color: var(--text-secondary); }
.status-success .status-text { color: var(--accent-green); }
.status-running .status-text { color: var(--accent-orange); }
.status-failed .status-text { color: var(--accent-red); }

@keyframes status-pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.6; transform: scale(1.15); }
}

/* ========== Main Content ========== */
.main-wrapper { flex: 1; flex-direction: column; overflow: hidden; }

.main-content {
  flex: 1;
  padding: 28px 32px;
  overflow-y: auto;
  background: var(--bg-primary);
}

/* ========== Page Transition ========== */
.page-fade-slide-enter-active, .page-fade-slide-leave-active {
  transition: opacity 0.2s ease, transform 0.2s ease;
}
.page-fade-slide-enter-from { opacity: 0; transform: translateX(8px); }
.page-fade-slide-leave-to { opacity: 0; transform: translateX(-8px); }

/* ========== Card ========== */
.el-card {
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: var(--radius-lg) !important;
  box-shadow: var(--shadow-sm) !important;
  transition: border-color var(--transition-fast), box-shadow var(--transition-fast) !important;
}
.el-card:hover { border-color: var(--border-default) !important; box-shadow: var(--shadow-md) !important; }
.el-card__header {
  border-bottom: 1px solid var(--border-subtle) !important;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 500;
  padding: 16px 20px;
}
.el-card__body { padding: 20px; }

/* ========== Table ========== */
.el-table {
  --el-table-bg-color: transparent;
  --el-table-tr-bg-color: transparent;
  --el-table-header-bg-color: rgba(0,0,0,0.02);
  --el-table-row-hover-bg-color: rgba(79,142,247,0.04);
  --el-table-border-color: rgba(0,0,0,0.04);
  --el-table-text-color: var(--text-secondary);
  --el-table-header-text-color: var(--text-muted);
  border-radius: var(--radius-md);
  overflow: hidden;
}
.el-table th.el-table__cell {
  background: rgba(0,0,0,0.02) !important;
  color: var(--text-secondary) !important;
  font-size: 13px;
  font-weight: 600;
  padding: 13px 16px !important;
  border-bottom: 1px solid var(--border-subtle) !important;
}
.el-table td.el-table__cell {
  padding: 12px 16px !important;
  border-bottom: 1px solid rgba(0,0,0,0.03) !important;
  color: var(--text-secondary);
  font-size: 13px;
  transition: background var(--transition-fast);
}
.el-table__row:last-child td.el-table__cell { border-bottom: none !important; }
.el-table__row:hover td.el-table__cell { background: rgba(79,142,247,0.04) !important; color: var(--text-primary); }

/* ========== Input ========== */
.el-input__wrapper {
  background: rgba(0,0,0,0.04) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: var(--radius-sm) !important;
  box-shadow: none !important;
  padding: 4px 12px !important;
  transition: border-color var(--transition-fast) !important;
}
.el-input__wrapper:hover { border-color: rgba(0,0,0,0.15) !important; }
.el-input__wrapper.is-focus { border-color: rgba(79,142,247,0.4) !important; background: rgba(79,142,247,0.03) !important; }
.el-input__inner { color: var(--text-primary) !important; font-size: 13px; }
.el-input__placeholder { color: var(--text-muted) !important; }

.el-select__wrapper {
  background: rgba(0,0,0,0.04) !important;
  border-radius: var(--radius-sm) !important;
  box-shadow: none !important;
  font-size: 13px;
}
.el-select-dropdown {
  background: var(--bg-elevated) !important;
  border: 1px solid var(--border-default) !important;
  border-radius: var(--radius-md) !important;
  box-shadow: var(--shadow-lg) !important;
}
.el-select-dropdown__item { color: var(--text-secondary) !important; font-size: 13px; padding: 8px 14px !important; }
.el-select-dropdown__item:hover { background: rgba(79,142,247,0.08) !important; color: var(--text-primary) !important; }
.el-select-dropdown__item.is-selected { background: var(--accent-blue-dim) !important; color: var(--accent-blue) !important; font-weight: 600; }

/* ========== Tag ========== */
.el-tag { border-radius: 6px !important; font-size: 12px !important; font-weight: 500 !important; border: none !important; padding: 0 8px !important; height: 24px !important; line-height: 22px !important; }

/* ========== Button ========== */
.el-button {
  border-radius: var(--radius-sm) !important;
  font-weight: 500 !important;
  font-size: 13px !important;
  transition: all var(--transition-fast) !important;
  border-color: var(--border-default) !important;
  background: rgba(0,0,0,0.04) !important;
  color: var(--text-secondary) !important;
}
.el-button:hover {
  background: rgba(0,0,0,0.07) !important;
  border-color: rgba(0,0,0,0.12) !important;
  color: var(--text-primary) !important;
  transform: translateY(-1px);
}
.el-button--primary {
  background: var(--accent-blue-dim) !important;
  border-color: rgba(79,142,247,0.25) !important;
  color: var(--accent-blue) !important;
}
.el-button--primary:hover {
  background: rgba(79,142,247,0.18) !important;
  border-color: rgba(79,142,247,0.35) !important;
  color: var(--accent-blue) !important;
}

/* ========== Pagination ========== */
.el-pagination {
  --el-pagination-bg-color: transparent;
  --el-pagination-text-color: var(--text-muted);
  --el-pagination-button-bg-color: rgba(0,0,0,0.04);
  --el-pagination-hover-color: var(--accent-blue);
}
.el-pager li {
  background: rgba(0,0,0,0.04) !important;
  color: var(--text-muted) !important;
  border-radius: var(--radius-sm) !important;
  min-width: 32px !important;
  height: 32px !important;
  line-height: 32px !important;
  font-size: 13px !important;
  margin: 0 2px;
  border: none !important;
  transition: all var(--transition-fast) !important;
}
.el-pager li:hover { background: rgba(79,142,247,0.1) !important; color: var(--text-primary) !important; }
.el-pager li.is-active {
  background: var(--accent-blue-dim) !important;
  color: var(--accent-blue) !important;
  font-weight: 600;
}

/* ========== Divider ========== */
.el-divider { border-color: var(--border-subtle) !important; }
.el-divider__text {
  background: transparent !important;
  color: var(--text-muted) !important;
  font-size: 11px !important;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 1px;
}

/* ========== Skeleton ========== */
.el-skeleton__item {
  background: linear-gradient(90deg, rgba(0,0,0,0.04) 25%, rgba(0,0,0,0.07) 50%, rgba(0,0,0,0.04) 75%) !important;
  background-size: 200% 100% !important;
  animation: skeleton-shine 1.5s ease infinite !important;
  border-radius: 4px !important;
}
@keyframes skeleton-shine {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

/* ========== Scrollbar ========== */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(0,0,0,0.1); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(0,0,0,0.18); }

/* ========== Dialog ========== */
.el-overlay { background: rgba(0,0,0,0.3); }
.el-dialog {
  border-radius: var(--radius-lg) !important;
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-subtle) !important;
}
.el-dialog__header { border-bottom: 1px solid var(--border-subtle) !important; padding: 18px 24px; }
.el-dialog__body { padding: 20px 24px; }
</style>
