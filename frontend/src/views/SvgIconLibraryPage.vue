<!--
 * @Author: AI Assistant
 * @Date: 2025-01-21
 * @Description: SVG图标库页面 - 展示所有节点类型的SVG图标
 * @FilePath: /ai_flow_design/frontend/src/views/SvgIconLibraryPage.vue
-->

<template>
  <div class="svg-icon-library-page">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <div class="header-left">
          <h1 class="page-title">
            <svg viewBox="0 0 24 24" class="page-icon">
              <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
              <path d="M9 9h6v6H9z" fill="currentColor" opacity="0.3"/>
              <circle cx="7.5" cy="7.5" r="1.5" fill="currentColor"/>
              <circle cx="16.5" cy="7.5" r="1.5" fill="currentColor"/>
              <circle cx="7.5" cy="16.5" r="1.5" fill="currentColor"/>
              <circle cx="16.5" cy="16.5" r="1.5" fill="currentColor"/>
            </svg>
            AI Flow Design - SVG图标库
          </h1>
          <p class="page-description">
            基于 nodeTypes.js 中所有节点类型生成的专业SVG图标集合，支持搜索、分类和一键复制
          </p>
        </div>
        
        <div class="header-actions">
          <router-link to="/" class="back-btn">
            <svg viewBox="0 0 24 24">
              <path d="M19 12H5M12 19l-7-7 7-7" stroke="currentColor" stroke-width="2" fill="none"/>
            </svg>
            返回流程设计器
          </router-link>
          
          <button @click="showUsageGuide = true" class="guide-btn">
            <svg viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
              <path d="M9.09 9a3 3 0 015.83 1c0 2-3 3-3 3" stroke="currentColor" stroke-width="2" fill="none"/>
              <line x1="12" y1="17" x2="12.01" y2="17" stroke="currentColor" stroke-width="2"/>
            </svg>
            使用指南
          </button>
        </div>
      </div>
    </div>

    <!-- 统计信息卡片 -->
    <div class="stats-section">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon data-import">
            <svg viewBox="0 0 24 24">
              <rect x="3" y="4" width="18" height="16" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
              <path d="M3 8h18" stroke="currentColor" stroke-width="2"/>
              <circle cx="6" cy="6" r="1" fill="currentColor"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ getIconCountByCategory('DATA_IMPORT') }}</div>
            <div class="stat-label">数据导入</div>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon data-process">
            <svg viewBox="0 0 24 24">
              <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
              <path d="M9 12l2 2 4-4" stroke="currentColor" stroke-width="2"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ getIconCountByCategory('DATA_PROCESS') }}</div>
            <div class="stat-label">数据处理</div>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon model">
            <svg viewBox="0 0 24 24">
              <circle cx="12" cy="4" r="2" stroke="currentColor" stroke-width="2" fill="none"/>
              <circle cx="8" cy="10" r="1.5" stroke="currentColor" stroke-width="2" fill="none"/>
              <circle cx="16" cy="10" r="1.5" stroke="currentColor" stroke-width="2" fill="none"/>
              <path d="M12 6l-4 4" stroke="currentColor" stroke-width="2"/>
              <path d="M12 6l4 4" stroke="currentColor" stroke-width="2"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ getIconCountByCategory('MODEL') }}</div>
            <div class="stat-label">机器学习</div>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon optimization">
            <svg viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
              <path d="M6 16c2-4 4-2 6-6s4-2 6 2" stroke="currentColor" stroke-width="2" fill="none"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ getIconCountByCategory('OPTIMIZATION') }}</div>
            <div class="stat-label">优化算法</div>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon visualization">
            <svg viewBox="0 0 24 24">
              <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
              <rect x="5" y="15" width="2" height="4" fill="currentColor"/>
              <rect x="8" y="12" width="2" height="7" fill="currentColor"/>
              <rect x="11" y="8" width="2" height="11" fill="currentColor"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ getIconCountByCategory('VISUALIZATION') }}</div>
            <div class="stat-label">可视化</div>
          </div>
        </div>

        <div class="stat-card">
          <div class="stat-icon others">
            <svg viewBox="0 0 24 24">
              <circle cx="12" cy="12" r="3" stroke="currentColor" stroke-width="2" fill="none"/>
              <path d="M12 1v6m0 6v6m11-7h-6m-6 0H1" stroke="currentColor" stroke-width="2"/>
            </svg>
          </div>
          <div class="stat-info">
            <div class="stat-number">{{ getOtherIconsCount() }}</div>
            <div class="stat-label">其他功能</div>
          </div>
        </div>
      </div>
    </div>

    <!-- SVG图标库组件 -->
    <div class="library-section">
      <SvgIconLibrary />
    </div>

    <!-- 使用指南弹窗 -->
    <div v-if="showUsageGuide" class="usage-guide-overlay" @click="showUsageGuide = false">
      <div class="usage-guide-modal" @click.stop>
        <div class="guide-header">
          <h3>SVG图标库使用指南</h3>
          <button @click="showUsageGuide = false" class="close-guide">
            <svg viewBox="0 0 24 24">
              <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" stroke-width="2"/>
            </svg>
          </button>
        </div>
        
        <div class="guide-content">
          <div class="guide-section">
            <h4>🔍 搜索功能</h4>
            <p>在搜索框中输入图标名称或分类名称，快速找到需要的图标。支持中文和英文搜索。</p>
          </div>
          
          <div class="guide-section">
            <h4>📂 分类筛选</h4>
            <p>使用分类下拉菜单筛选特定类型的图标：</p>
            <ul>
              <li><strong>数据导入</strong> - CSV、Excel、API、数据库导入图标</li>
              <li><strong>数据处理</strong> - 数据清洗、标准化、分割等处理图标</li>
              <li><strong>机器学习</strong> - 各种ML模型算法图标</li>
              <li><strong>优化算法</strong> - 网格搜索、贝叶斯优化等图标</li>
              <li><strong>可视化</strong> - 图表、分析展示图标</li>
              <li><strong>其他功能</strong> - 加载、保存、预测、评估图标</li>
            </ul>
          </div>
          
          <div class="guide-section">
            <h4>📏 尺寸调节</h4>
            <p>使用右上角的尺寸按钮（小、中、大）调整图标显示大小，适应不同的查看需求。</p>
          </div>
          
          <div class="guide-section">
            <h4>📋 复制功能</h4>
            <p>每个图标都提供两种复制方式：</p>
            <ul>
              <li><strong>复制SVG代码</strong> - 点击复制按钮获取完整的SVG代码</li>
              <li><strong>复制图标名称</strong> - 点击名称按钮获取图标的标识名称</li>
            </ul>
          </div>
          
          <div class="guide-section">
            <h4>🔍 详情查看</h4>
            <p>点击任意图标可在右侧面板查看详细信息，包括大尺寸预览和完整的SVG代码。</p>
          </div>
          
          <div class="guide-section">
            <h4>💡 使用建议</h4>
            <ul>
              <li>所有图标都采用SVG格式，支持无损缩放</li>
              <li>图标使用 currentColor，可通过CSS轻松改变颜色</li>
              <li>建议在项目中统一图标尺寸和颜色规范</li>
              <li>可以直接在Vue组件中使用v-html渲染SVG代码</li>
            </ul>
          </div>
        </div>
        
        <div class="guide-footer">
          <button @click="showUsageGuide = false" class="got-it-btn">
            知道了
          </button>
        </div>
      </div>
    </div>

    <!-- 页面底部 -->
    <div class="page-footer">
      <div class="footer-content">
        <div class="footer-info">
          <p>
            <strong>AI Flow Design SVG图标库</strong> - 
            基于 <code>nodeTypes.js</code> 自动生成的专业图标集合
          </p>
          <p class="footer-note">
            所有图标均为SVG格式，支持自定义颜色和尺寸，适用于现代Web应用开发
          </p>
        </div>
        
        <div class="footer-stats">
          <span>总计 <strong>{{ totalIconsCount }}</strong> 个图标</span>
          <span>涵盖 <strong>{{ totalCategoriesCount }}</strong> 个分类</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import SvgIconLibrary from '@/components/SvgIconLibrary.vue'
import { SVG_ICON_LIBRARY } from '@/utils/svgIconLibrary.js'

export default {
  name: 'SvgIconLibraryPage',
  components: {
    SvgIconLibrary
  },
  data() {
    return {
      showUsageGuide: false,
      iconLibrary: SVG_ICON_LIBRARY
    }
  },
  computed: {
    totalIconsCount() {
      let count = 0
      Object.values(this.iconLibrary).forEach(category => {
        count += Object.keys(category).length
      })
      return count
    },
    
    totalCategoriesCount() {
      return Object.keys(this.iconLibrary).length
    }
  },
  methods: {
    getIconCountByCategory(categoryKey) {
      return this.iconLibrary[categoryKey] ? Object.keys(this.iconLibrary[categoryKey]).length : 0
    },
    
    getOtherIconsCount() {
      const mainCategories = ['DATA_IMPORT', 'DATA_PROCESS', 'MODEL', 'OPTIMIZATION', 'VISUALIZATION']
      let count = 0
      Object.entries(this.iconLibrary).forEach(([key, category]) => {
        if (!mainCategories.includes(key)) {
          count += Object.keys(category).length
        }
      })
      return count
    }
  },
  mounted() {
    // 页面加载完成后的初始化逻辑
    console.log('SVG图标库页面已加载，共', this.totalIconsCount, '个图标')
  }
}
</script>

<style scoped>
.svg-icon-library-page {
  min-height: 100vh;
  height: auto;
  overflow-y: auto;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding-bottom: 20px;
}

/* 页面头部样式 */
.page-header {
  background: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  flex: 1;
}

.page-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 0 0 8px 0;
  font-size: 24px;
  font-weight: 600;
  color: #1890ff;
}

.page-icon {
  width: 28px;
  height: 28px;
  color: #722ed1;
}

.page-description {
  margin: 0;
  color: #666;
  font-size: 14px;
  line-height: 1.5;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.back-btn, .guide-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 8px;
  text-decoration: none;
  font-size: 14px;
  transition: all 0.3s;
  cursor: pointer;
}

.back-btn {
  background: #f6f8fa;
  color: #666;
  border: 1px solid #e8e8e8;
}

.back-btn:hover {
  background: #e8e8e8;
  color: #333;
}

.guide-btn {
  background: #1890ff;
  color: white;
  border: 1px solid #1890ff;
}

.guide-btn:hover {
  background: #40a9ff;
  border-color: #40a9ff;
}

.back-btn svg, .guide-btn svg {
  width: 16px;
  height: 16px;
}

/* 统计信息样式 */
.stats-section {
  max-width: 1200px;
  margin: 0 auto;
  padding: 30px 20px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 20px;
}

.stat-card {
  background: white;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 16px;
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-icon svg {
  width: 24px;
  height: 24px;
  color: white;
}

.stat-icon.data-import { background: linear-gradient(135deg, #52c41a, #73d13d); }
.stat-icon.data-process { background: linear-gradient(135deg, #1890ff, #40a9ff); }
.stat-icon.model { background: linear-gradient(135deg, #722ed1, #9254de); }
.stat-icon.optimization { background: linear-gradient(135deg, #fa8c16, #ffa940); }
.stat-icon.visualization { background: linear-gradient(135deg, #eb2f96, #f759ab); }
.stat-icon.others { background: linear-gradient(135deg, #13c2c2, #36cfc9); }

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 24px;
  font-weight: 600;
  color: #333;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 14px;
  color: #666;
}

/* 图标库区域样式 */
.library-section {
  background: white;
  margin: 0 auto;
  max-width: 1200px;
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  margin-bottom: 40px;
}

/* 使用指南弹窗样式 */
.usage-guide-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 2000;
  padding: 20px;
}

.usage-guide-modal {
  background: white;
  border-radius: 12px;
  max-width: 600px;
  width: 100%;
  max-height: 80vh;
  overflow-y: auto;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
}

.guide-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
}

.guide-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.close-guide {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
  color: #999;
}

.close-guide:hover {
  background: #f5f5f5;
  color: #666;
}

.close-guide svg {
  width: 20px;
  height: 20px;
}

.guide-content {
  padding: 20px;
}

.guide-section {
  margin-bottom: 24px;
}

.guide-section h4 {
  margin: 0 0 12px 0;
  font-size: 16px;
  color: #333;
}

.guide-section p {
  margin: 0 0 8px 0;
  color: #666;
  line-height: 1.6;
}

.guide-section ul {
  margin: 8px 0;
  padding-left: 20px;
  color: #666;
}

.guide-section li {
  margin-bottom: 4px;
  line-height: 1.5;
}

.guide-footer {
  padding: 20px;
  border-top: 1px solid #f0f0f0;
  text-align: center;
}

.got-it-btn {
  padding: 10px 24px;
  background: #1890ff;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: background 0.3s;
}

.got-it-btn:hover {
  background: #40a9ff;
}

/* 页面底部样式 */
.page-footer {
  background: white;
  border-top: 1px solid #f0f0f0;
  margin-top: 40px;
}

.footer-content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 30px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.footer-info p {
  margin: 0 0 8px 0;
  color: #666;
  line-height: 1.5;
}

.footer-note {
  font-size: 14px;
  color: #999;
}

.footer-info code {
  background: #f6f8fa;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 13px;
}

.footer-stats {
  display: flex;
  flex-direction: column;
  gap: 8px;
  text-align: right;
  font-size: 14px;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }
  
  .header-actions {
    width: 100%;
    justify-content: space-between;
  }
  
  .stats-grid {
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 16px;
  }
  
  .stat-card {
    padding: 16px;
  }
  
  .footer-content {
    flex-direction: column;
    gap: 20px;
    text-align: center;
  }
  
  .footer-stats {
    text-align: center;
  }
  
  .usage-guide-modal {
    margin: 20px;
    max-height: calc(100vh - 40px);
  }
}
</style>