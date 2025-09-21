<!--
 * @Author: AI Assistant
 * @Date: 2025-01-21
 * @Description: SVG图标库展示组件 - 提供图标预览、搜索、分类和复制功能
 * @FilePath: /ai_flow_design/frontend/src/components/SvgIconLibrary.vue
-->

<template>
  <div class="svg-icon-library">
    <!-- 头部信息 -->
    <div class="library-header">
      <h2 class="library-title">
        <svg viewBox="0 0 24 24" class="title-icon">
          <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z" 
                fill="currentColor"/>
        </svg>
        SVG图标库
      </h2>
      <div class="library-stats">
        <span class="stat-item">
          <strong>{{ totalIcons }}</strong> 个图标
        </span>
        <span class="stat-item">
          <strong>{{ Object.keys(iconLibrary).length }}</strong> 个分类
        </span>
      </div>
    </div>

    <!-- 搜索和筛选 -->
    <div class="library-controls">
      <div class="search-box">
        <svg viewBox="0 0 24 24" class="search-icon">
          <circle cx="11" cy="11" r="8" stroke="currentColor" stroke-width="2" fill="none"/>
          <path d="m21 21-4.35-4.35" stroke="currentColor" stroke-width="2"/>
        </svg>
        <input 
          v-model="searchKeyword" 
          type="text" 
          placeholder="搜索图标名称或分类..."
          class="search-input"
        />
        <button 
          v-if="searchKeyword" 
          @click="clearSearch" 
          class="clear-search"
        >
          <svg viewBox="0 0 24 24">
            <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" stroke-width="2"/>
          </svg>
        </button>
      </div>

      <div class="filter-controls">
        <select v-model="selectedCategory" class="category-filter">
          <option value="">所有分类</option>
          <option v-for="(category, key) in iconLibrary" :key="key" :value="key">
            {{ getCategoryDisplayName(key) }}
          </option>
        </select>

        <div class="view-controls">
          <button 
            @click="iconSize = 'small'" 
            :class="{ active: iconSize === 'small' }"
            class="size-btn"
          >小</button>
          <button 
            @click="iconSize = 'medium'" 
            :class="{ active: iconSize === 'medium' }"
            class="size-btn"
          >中</button>
          <button 
            @click="iconSize = 'large'" 
            :class="{ active: iconSize === 'large' }"
            class="size-btn"
          >大</button>
        </div>
      </div>
    </div>

    <!-- 图标展示区域 -->
    <div class="library-content">
      <div v-if="filteredIcons.length === 0" class="empty-state">
        <svg viewBox="0 0 24 24" class="empty-icon">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
          <path d="M8 14s1.5 2 4 2 4-2 4-2" stroke="currentColor" stroke-width="2"/>
          <line x1="9" y1="9" x2="9.01" y2="9" stroke="currentColor" stroke-width="2"/>
          <line x1="15" y1="9" x2="15.01" y2="9" stroke="currentColor" stroke-width="2"/>
        </svg>
        <p>没有找到匹配的图标</p>
        <button @click="clearSearch" class="reset-btn">重置搜索</button>
      </div>

      <div v-else class="icons-grid" :class="`size-${iconSize}`">
        <div 
          v-for="icon in filteredIcons" 
          :key="`${icon.category}-${icon.name}`"
          class="icon-item"
          @click="selectIcon(icon)"
          :class="{ selected: selectedIcon?.name === icon.name }"
        >
          <div class="icon-preview" v-html="icon.svg"></div>
          <div class="icon-info">
            <div class="icon-name">{{ icon.name }}</div>
            <div class="icon-category">{{ getCategoryDisplayName(icon.category) }}</div>
          </div>
          <div class="icon-actions">
            <button 
              @click.stop="copyIconSvg(icon)" 
              class="action-btn copy-btn"
              :title="'复制 ' + icon.name + ' SVG代码'"
            >
              <svg viewBox="0 0 24 24">
                <rect x="9" y="9" width="13" height="13" rx="2" ry="2" stroke="currentColor" stroke-width="2" fill="none"/>
                <path d="M5 15H4a2 2 0 01-2-2V4a2 2 0 012-2h9a2 2 0 012 2v1" stroke="currentColor" stroke-width="2" fill="none"/>
              </svg>
            </button>
            <button 
              @click.stop="copyIconName(icon)" 
              class="action-btn name-btn"
              :title="'复制 ' + icon.name + ' 名称'"
            >
              <svg viewBox="0 0 24 24">
                <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z" stroke="currentColor" stroke-width="2" fill="none"/>
                <polyline points="14,2 14,8 20,8" stroke="currentColor" stroke-width="2"/>
                <line x1="16" y1="13" x2="8" y2="13" stroke="currentColor" stroke-width="2"/>
                <line x1="16" y1="17" x2="8" y2="17" stroke="currentColor" stroke-width="2"/>
                <polyline points="10,9 9,9 8,9" stroke="currentColor" stroke-width="2"/>
              </svg>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 详情面板 -->
    <div v-if="selectedIcon" class="icon-detail-panel">
      <div class="detail-header">
        <h3>{{ selectedIcon.name }}</h3>
        <button @click="selectedIcon = null" class="close-detail">
          <svg viewBox="0 0 24 24">
            <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" stroke-width="2"/>
          </svg>
        </button>
      </div>
      
      <div class="detail-content">
        <div class="detail-preview">
          <div class="preview-icon large" v-html="selectedIcon.svg"></div>
        </div>
        
        <div class="detail-info">
          <div class="info-row">
            <label>名称:</label>
            <span>{{ selectedIcon.name }}</span>
          </div>
          <div class="info-row">
            <label>分类:</label>
            <span>{{ getCategoryDisplayName(selectedIcon.category) }}</span>
          </div>
          <div class="info-row">
            <label>SVG代码:</label>
            <div class="code-block">
              <pre>{{ selectedIcon.svg }}</pre>
              <button @click="copyIconSvg(selectedIcon)" class="copy-code-btn">
                复制代码
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 复制提示 -->
    <div v-if="copyMessage" class="copy-toast" :class="{ show: copyMessage }">
      {{ copyMessage }}
    </div>
  </div>
</template>

<script>
import { 
  SVG_ICON_LIBRARY, 
  searchSvgIcons, 
  getSvgIconsByCategory 
} from '@/utils/svgIconLibrary.js'

export default {
  name: 'SvgIconLibrary',
  data() {
    return {
      iconLibrary: SVG_ICON_LIBRARY,
      searchKeyword: '',
      selectedCategory: '',
      iconSize: 'medium',
      selectedIcon: null,
      copyMessage: ''
    }
  },
  computed: {
    totalIcons() {
      let count = 0
      Object.values(this.iconLibrary).forEach(category => {
        count += Object.keys(category).length
      })
      return count
    },
    
    filteredIcons() {
      let icons = []
      
      // 获取所有图标
      Object.entries(this.iconLibrary).forEach(([categoryName, categoryIcons]) => {
        Object.entries(categoryIcons).forEach(([iconName, iconSvg]) => {
          icons.push({
            name: iconName,
            category: categoryName,
            svg: iconSvg
          })
        })
      })
      
      // 按分类筛选
      if (this.selectedCategory) {
        icons = icons.filter(icon => icon.category === this.selectedCategory)
      }
      
      // 按关键词搜索
      if (this.searchKeyword) {
        const keyword = this.searchKeyword.toLowerCase()
        icons = icons.filter(icon => 
          icon.name.toLowerCase().includes(keyword) ||
          this.getCategoryDisplayName(icon.category).toLowerCase().includes(keyword)
        )
      }
      
      return icons
    }
  },
  methods: {
    getCategoryDisplayName(categoryKey) {
      const categoryNames = {
        'DATA_IMPORT': '数据导入',
        'DATA_PROCESS': '数据处理',
        'MODEL': '机器学习模型',
        'OPTIMIZATION': '优化算法',
        'VISUALIZATION': '可视化',
        'PREDICTION': '预测',
        'LOADING': '加载',
        'SAVING': '保存',
        'EVALUATION': '评估'
      }
      return categoryNames[categoryKey] || categoryKey
    },
    
    selectIcon(icon) {
      this.selectedIcon = icon
    },
    
    clearSearch() {
      this.searchKeyword = ''
      this.selectedCategory = ''
    },
    
    async copyIconSvg(icon) {
      try {
        await navigator.clipboard.writeText(icon.svg)
        this.showCopyMessage(`已复制 ${icon.name} 的SVG代码`)
      } catch (err) {
        console.error('复制失败:', err)
        this.showCopyMessage('复制失败，请手动复制')
      }
    },
    
    async copyIconName(icon) {
      try {
        await navigator.clipboard.writeText(icon.name)
        this.showCopyMessage(`已复制图标名称: ${icon.name}`)
      } catch (err) {
        console.error('复制失败:', err)
        this.showCopyMessage('复制失败，请手动复制')
      }
    },
    
    showCopyMessage(message) {
      this.copyMessage = message
      setTimeout(() => {
        this.copyMessage = ''
      }, 2000)
    }
  }
}
</script>

<style scoped>
.svg-icon-library {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

/* 头部样式 */
.library-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding-bottom: 20px;
  border-bottom: 2px solid #f0f0f0;
}

.library-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 0;
  font-size: 28px;
  font-weight: 600;
  color: #1890ff;
}

.title-icon {
  width: 32px;
  height: 32px;
  color: #fadb14;
}

.library-stats {
  display: flex;
  gap: 20px;
}

.stat-item {
  padding: 8px 16px;
  background: #f6f8fa;
  border-radius: 8px;
  font-size: 14px;
  color: #666;
}

/* 控制区域样式 */
.library-controls {
  display: flex;
  gap: 20px;
  margin-bottom: 30px;
  flex-wrap: wrap;
}

.search-box {
  position: relative;
  flex: 1;
  min-width: 300px;
}

.search-icon {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  width: 18px;
  height: 18px;
  color: #999;
}

.search-input {
  width: 100%;
  padding: 12px 12px 12px 40px;
  border: 2px solid #e8e8e8;
  border-radius: 8px;
  font-size: 14px;
  transition: border-color 0.3s;
}

.search-input:focus {
  outline: none;
  border-color: #1890ff;
}

.clear-search {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  color: #999;
}

.clear-search:hover {
  background: #f5f5f5;
  color: #666;
}

.clear-search svg {
  width: 16px;
  height: 16px;
}

.filter-controls {
  display: flex;
  gap: 12px;
  align-items: center;
}

.category-filter {
  padding: 10px 12px;
  border: 2px solid #e8e8e8;
  border-radius: 8px;
  font-size: 14px;
  background: white;
  cursor: pointer;
}

.view-controls {
  display: flex;
  border: 2px solid #e8e8e8;
  border-radius: 8px;
  overflow: hidden;
}

.size-btn {
  padding: 8px 12px;
  border: none;
  background: white;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.size-btn:hover {
  background: #f5f5f5;
}

.size-btn.active {
  background: #1890ff;
  color: white;
}

/* 图标网格样式 */
.icons-grid {
  display: grid;
  gap: 16px;
  margin-bottom: 30px;
}

.icons-grid.size-small {
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
}

.icons-grid.size-medium {
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
}

.icons-grid.size-large {
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
}

.icon-item {
  position: relative;
  padding: 16px;
  border: 2px solid #f0f0f0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  background: white;
}

.icon-item:hover {
  border-color: #1890ff;
  box-shadow: 0 4px 12px rgba(24, 144, 255, 0.15);
  transform: translateY(-2px);
}

.icon-item.selected {
  border-color: #1890ff;
  background: #f6f8ff;
}

.icon-preview {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 60px;
  margin-bottom: 12px;
}

.size-small .icon-preview {
  height: 40px;
}

.size-large .icon-preview {
  height: 80px;
}

.icon-preview :deep(svg) {
  width: 48px;
  height: 48px;
  color: #1890ff;
}

.size-small .icon-preview :deep(svg) {
  width: 32px;
  height: 32px;
}

.size-large .icon-preview :deep(svg) {
  width: 64px;
  height: 64px;
}

.icon-info {
  text-align: center;
  margin-bottom: 12px;
}

.icon-name {
  font-weight: 500;
  font-size: 14px;
  color: #333;
  margin-bottom: 4px;
}

.icon-category {
  font-size: 12px;
  color: #999;
}

.icon-actions {
  display: flex;
  justify-content: center;
  gap: 8px;
  opacity: 0;
  transition: opacity 0.3s;
}

.icon-item:hover .icon-actions {
  opacity: 1;
}

.action-btn {
  padding: 6px;
  border: 1px solid #e8e8e8;
  border-radius: 6px;
  background: white;
  cursor: pointer;
  transition: all 0.3s;
}

.action-btn:hover {
  border-color: #1890ff;
  color: #1890ff;
}

.action-btn svg {
  width: 14px;
  height: 14px;
}

/* 空状态样式 */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #999;
}

.empty-icon {
  width: 64px;
  height: 64px;
  margin: 0 auto 16px;
  color: #ccc;
}

.reset-btn {
  margin-top: 16px;
  padding: 8px 16px;
  border: 1px solid #1890ff;
  border-radius: 6px;
  background: white;
  color: #1890ff;
  cursor: pointer;
  transition: all 0.3s;
}

.reset-btn:hover {
  background: #1890ff;
  color: white;
}

/* 详情面板样式 */
.icon-detail-panel {
  position: fixed;
  top: 0;
  right: 0;
  width: 400px;
  height: 100vh;
  background: white;
  box-shadow: -4px 0 12px rgba(0, 0, 0, 0.15);
  z-index: 1000;
  overflow-y: auto;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
}

.detail-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.close-detail {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  color: #999;
}

.close-detail:hover {
  background: #f5f5f5;
  color: #666;
}

.close-detail svg {
  width: 20px;
  height: 20px;
}

.detail-content {
  padding: 20px;
}

.detail-preview {
  text-align: center;
  margin-bottom: 30px;
}

.preview-icon.large :deep(svg) {
  width: 120px;
  height: 120px;
  color: #1890ff;
}

.info-row {
  margin-bottom: 20px;
}

.info-row label {
  display: block;
  font-weight: 500;
  margin-bottom: 8px;
  color: #333;
}

.code-block {
  position: relative;
  background: #f6f8fa;
  border-radius: 8px;
  padding: 16px;
  border: 1px solid #e8e8e8;
}

.code-block pre {
  margin: 0;
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 12px;
  line-height: 1.5;
  color: #333;
  white-space: pre-wrap;
  word-break: break-all;
}

.copy-code-btn {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 4px 8px;
  border: 1px solid #e8e8e8;
  border-radius: 4px;
  background: white;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.copy-code-btn:hover {
  border-color: #1890ff;
  color: #1890ff;
}

/* 复制提示样式 */
.copy-toast {
  position: fixed;
  top: 20px;
  right: 20px;
  padding: 12px 20px;
  background: #52c41a;
  color: white;
  border-radius: 8px;
  font-size: 14px;
  z-index: 2000;
  transform: translateX(100%);
  transition: transform 0.3s;
}

.copy-toast.show {
  transform: translateX(0);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .svg-icon-library {
    padding: 16px;
  }
  
  .library-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .library-controls {
    flex-direction: column;
  }
  
  .search-box {
    min-width: auto;
  }
  
  .icons-grid {
    grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)) !important;
  }
  
  .icon-detail-panel {
    width: 100%;
  }
}
</style>