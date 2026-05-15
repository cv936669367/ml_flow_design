/*
 * @Author: AI Assistant
 * @Date: 2025-01-21
 * @Description: SVG图标库 - 基于nodeTypes.js中所有节点类型的SVG图标集合
 * @FilePath: /ai_flow_design/frontend/src/utils/svgIconLibrary.js
 */
const COLORS = {
  IMPORT: '#10b981',       // 绿色
  PROCESS: '#3b82f6',      // 蓝色
  MODEL: '#8b5cf6',        // 紫色
  DEEP_LEARNING: '#6366f1',// 靛蓝
  OPTIMIZATION: '#f59e0b', // 橙色
  VISUALIZATION: '#06b6d4',// 青色
  PREDICTION: '#ec4899',   // 粉色
  LOADING: '#64748b',      // 灰色
  SAVING: '#64748b',       // 灰色
  EVALUATION: '#8b5cf6'    // 紫色
};
// SVG图标库 - 包含所有节点类型的SVG图标
export const SVG_ICON_LIBRARY = {
  // ==================== 数据导入节点图标 ====================
  DATA_IMPORT: {
    // CSV导入
    csv_import: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M14 2H6C4.89543 2 4 2.89543 4 4V20C4 21.1046 4.89543 22 6 22H18C19.1046 22 20 21.1046 20 20V8L14 2Z" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="${COLORS.IMPORT}" fill-opacity="0.1"/>
        <path d="M14 2V8H20" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <text x="12" y="17" font-family="Arial, sans-serif" font-size="8" font-weight="bold" text-anchor="middle" fill="${COLORS.IMPORT}">CSV</text>
      </svg>
    `,

    // Excel导入
    excel_import: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M14 2H6C4.89543 2 4 2.89543 4 4V20C4 21.1046 4.89543 22 6 22H18C19.1046 22 20 21.1046 20 20V8L14 2Z" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="${COLORS.IMPORT}" fill-opacity="0.1"/>
        <path d="M14 2V8H20" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M8 13L16 17" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round"/>
        <path d="M16 13L8 17" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round"/>
      </svg>
    `,

    // API导入
    api_import: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="${COLORS.IMPORT}" stroke-width="2" fill="${COLORS.IMPORT}" fill-opacity="0.1"/>
        <path d="M8 12H16" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round"/>
        <path d="M12 8V16" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round"/>
        <path d="M15 9L17 12L15 15" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M9 15L7 12L9 9" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    `,

    // 数据库导入
    db_import: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M4 6V12C4 13.657 7.582 15 12 15C16.418 15 20 13.657 20 12V6" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M4 12V18C4 19.657 7.582 21 12 21C16.418 21 20 19.657 20 18V12" stroke="${COLORS.IMPORT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <ellipse cx="12" cy="6" rx="8" ry="3" stroke="${COLORS.IMPORT}" stroke-width="2" fill="${COLORS.IMPORT}" fill-opacity="0.1"/>
        <path d="M12 11V18" stroke="${COLORS.IMPORT}" stroke-width="1.5" stroke-dasharray="2 2" opacity="0.6"/>
      </svg>
    `
  },

  // ==================== 数据处理节点图标 ====================
  DATA_PROCESS: {
    // 数据补全
    data_completion: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M7 7h10" stroke="currentColor" stroke-width="2"/>
        <path d="M7 11h6" stroke="currentColor" stroke-width="2"/>
        <path d="M7 15h8" stroke="currentColor" stroke-width="2"/>
        <circle cx="16" cy="11" r="2" stroke="#1890ff" stroke-width="2" fill="#1890ff" opacity="0.3"/>
        <path d="M15 11l1 1 2-2" stroke="#1890ff" stroke-width="2"/>
      </svg>
    `,

    // X-Y分离
    xy_split: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="6" width="8" height="12" rx="1" stroke="currentColor" stroke-width="2" fill="none"/>
        <rect x="14" y="6" width="8" height="12" rx="1" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M10 12h4" stroke="currentColor" stroke-width="2"/>
        <path d="M12 10l2 2-2 2" stroke="currentColor" stroke-width="2"/>
        <text x="6" y="4" text-anchor="middle" font-size="5" fill="currentColor">X</text>
        <text x="18" y="4" text-anchor="middle" font-size="5" fill="currentColor">Y</text>
        <circle cx="5" cy="10" r="1" fill="currentColor"/>
        <circle cx="7" cy="10" r="1" fill="currentColor"/>
        <circle cx="5" cy="14" r="1" fill="currentColor"/>
        <circle cx="7" cy="14" r="1" fill="currentColor"/>
        <circle cx="17" cy="12" r="1" fill="currentColor"/>
        <circle cx="19" cy="12" r="1" fill="currentColor"/>
      </svg>
    `,

    // 数据清洗
    data_cleaning: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M8 8l8 8" stroke="#f5222d" stroke-width="2"/>
        <path d="M16 8l-8 8" stroke="#f5222d" stroke-width="2"/>
        <circle cx="12" cy="12" r="6" stroke="#1890ff" stroke-width="2" fill="none"/>
        <path d="M9 12l2 2 4-4" stroke="#52c41a" stroke-width="2"/>
      </svg>
    `,

    // 训练测试分割
    train_test_split: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="4" width="20" height="16" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M2 12h20" stroke="currentColor" stroke-width="2" stroke-dasharray="2,2"/>
        <rect x="4" y="6" width="16" height="4" fill="#52c41a" opacity="0.3"/>
        <rect x="4" y="14" width="16" height="4" fill="#1890ff" opacity="0.3"/>
        <text x="12" y="9" text-anchor="middle" font-size="5" fill="currentColor">train</text>
        <text x="12" y="17" text-anchor="middle" font-size="5" fill="currentColor">text</text>
      </svg>
    `,

    // 数据标准化
    data_normalization: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主容器框架 -->
        <rect x="2" y="4" width="20" height="16" rx="2" stroke="currentColor" stroke-width="1.5" fill="none"/>
        
        <!-- 原始数据（左侧，杂乱的数据点） -->
        <g opacity="0.7">
          <circle cx="5" cy="8" r="1" fill="#ff4d4f"/>
          <circle cx="7" cy="15" r="1.2" fill="#ff4d4f"/>
          <circle cx="6" cy="12" r="0.8" fill="#ff4d4f"/>
          <circle cx="8" cy="10" r="1.1" fill="#ff4d4f"/>
          <circle cx="4" cy="14" r="0.9" fill="#ff4d4f"/>
        </g>
        
        <!-- 转换箭头和AI处理器 -->
        <circle cx="12" cy="12" r="2.5" fill="#1890ff" opacity="0.2" stroke="#1890ff" stroke-width="1.5"/>
        <path d="M11 11l1 0.5-1 0.5M12.5 10.5l0.5 1-0.5 1" stroke="#1890ff" stroke-width="1.2" fill="none"/>
        
        <!-- 标准化后的数据（右侧，整齐的数据点） -->
        <g>
          <circle cx="17" cy="9" r="1" fill="#52c41a"/>
          <circle cx="19" cy="11" r="1" fill="#52c41a"/>
          <circle cx="18" cy="13" r="1" fill="#52c41a"/>
          <circle cx="20" cy="15" r="1" fill="#52c41a"/>
          <circle cx="16" cy="14" r="1" fill="#52c41a"/>
        </g>
        
        <!-- 标准化基线 -->
        <line x1="15.5" y1="12" x2="20.5" y2="12" stroke="#52c41a" stroke-width="1" stroke-dasharray="2,2" opacity="0.6"/>
        
        <!-- 箭头标记定义 -->
        <defs>
          <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="9" refY="3.5" orient="auto">
            <polygon points="0 0, 10 3.5, 0 7" fill="#1890ff"/>
          </marker>
        </defs>
      </svg>
    `,

    // 应用标准化器
    apply_scaler: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 标准化器工具图标 -->
        <rect x="3" y="6" width="6" height="12" rx="1" stroke="currentColor" stroke-width="1.5" fill="rgba(24, 144, 255, 0.1)"/>
        <rect x="15" y="6" width="6" height="12" rx="1" stroke="currentColor" stroke-width="1.5" fill="rgba(82, 196, 26, 0.1)"/>
        
        
        <!-- 应用箭头 -->
        <path d="M10 12h4" stroke="#1890ff" stroke-width="2"/>
        <path d="M13 10l2 2-2 2" stroke="#1890ff" stroke-width="2" fill="none"/>
        
        <!-- 输入数据（左侧） -->
        <g opacity="0.8">
          <rect x="4" y="8" width="4" height="1" fill="#ff7875" rx="0.5"/>
          <rect x="4" y="10" width="3" height="1" fill="#ff7875" rx="0.5"/>
          <rect x="4" y="12" width="5" height="1" fill="#ff7875" rx="0.5"/>
          <rect x="4" y="14" width="2" height="1" fill="#ff7875" rx="0.5"/>
          <rect x="4" y="16" width="4.5" height="1" fill="#ff7875" rx="0.5"/>
        </g>
        
        <!-- 标准化后的数据（右侧） -->
        <g>
          <rect x="16" y="8" width="4" height="1" fill="#52c41a" rx="0.5"/>
          <rect x="16" y="10" width="4" height="1" fill="#52c41a" rx="0.5"/>
          <rect x="16" y="12" width="4" height="1" fill="#52c41a" rx="0.5"/>
          <rect x="16" y="14" width="4" height="1" fill="#52c41a" rx="0.5"/>
          <rect x="16" y="16" width="4" height="1" fill="#52c41a" rx="0.5"/>
        </g>
        
        <!-- 标准化指示线 -->
        <line x1="15.5" y1="7" x2="15.5" y2="17" stroke="#52c41a" stroke-width="1" stroke-dasharray="1,1" opacity="0.5"/>
        <line x1="20.5" y1="7" x2="20.5" y2="17" stroke="#52c41a" stroke-width="1" stroke-dasharray="1,1" opacity="0.5"/>
      </svg>
    `,

    // 特征重要性
    feature_importance: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <rect x="5" y="15" width="2" height="4" fill="#52c41a"/>
        <rect x="8" y="12" width="2" height="7" fill="#1890ff"/>
        <rect x="11" y="8" width="2" height="11" fill="#722ed1"/>
        <rect x="14" y="10" width="2" height="9" fill="#fa8c16"/>
        <rect x="17" y="13" width="2" height="6" fill="#f5222d"/>
        <path d="M5 10l2-2 5 1 2-3 2 1 2-1" stroke="currentColor" stroke-width="2" fill="none"/>
      </svg>
    `,

    // 时间序列特征工程
    time_series_engineering: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <!-- 左侧时钟 -->
        <circle cx="8" cy="12" r="3" stroke="#1890ff" stroke-width="1.5" fill="none"/>
        <line x1="8" y1="12" x2="8" y2="10.2" stroke="#1890ff" stroke-width="1.3"/>
        <line x1="8" y1="12" x2="9.6" y2="12" stroke="#1890ff" stroke-width="1.3"/>
        <circle cx="8" cy="12" r="0.5" fill="#1890ff"/>
        <!-- 连接箭头 -->
        <path d="M11 12h2" stroke="#1890ff" stroke-width="1.5"/>
        <path d="M12.5 11l1.5 1-1.5 1" stroke="#1890ff" stroke-width="1.5" fill="none"/>
        <!-- 右侧特征芯片 -->
        <rect x="14" y="8" width="7" height="2.2" rx="1.1" fill="#52c41a" opacity="0.75"/>
        <text x="17.5" y="9.6" text-anchor="middle" font-size="2.5" fill="#ffffff">Y</text>
        <rect x="14" y="11" width="7" height="2.2" rx="1.1" fill="#52c41a" opacity="0.75"/>
        <text x="17.5" y="12.6" text-anchor="middle" font-size="2.5" fill="#ffffff">M</text>
        <rect x="14" y="14" width="7" height="2.2" rx="1.1" fill="#52c41a" opacity="0.75"/>
        <text x="17.5" y="15.6" text-anchor="middle" font-size="2.5" fill="#ffffff">D</text>
      </svg>
    `,

    // 数据切分
    data_cut: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主容器框架 -->
        <rect x="2" y="4" width="20" height="16" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 原始数据表格（左侧） -->
        <g opacity="0.8">
          <rect x="4" y="6" width="6" height="12" rx="1" stroke="#1890ff" stroke-width="1" fill="rgba(24, 144, 255, 0.1)"/>
          <!-- 表格线 -->
          <line x1="4" y1="9" x2="10" y2="9" stroke="#1890ff" stroke-width="0.8" opacity="0.6"/>
          <line x1="4" y1="12" x2="10" y2="12" stroke="#1890ff" stroke-width="0.8" opacity="0.6"/>
          <line x1="4" y1="15" x2="10" y2="15" stroke="#1890ff" stroke-width="0.8" opacity="0.6"/>
          <line x1="6.5" y1="6" x2="6.5" y2="18" stroke="#1890ff" stroke-width="0.8" opacity="0.6"/>
          <line x1="8.5" y1="6" x2="8.5" y2="18" stroke="#1890ff" stroke-width="0.8" opacity="0.6"/>
        </g>
        
        <!-- 切分工具（剪刀图标） -->
        <g transform="translate(12, 12)">
          <circle cx="0" cy="0" r="2" fill="#fa8c16" opacity="0.2" stroke="#fa8c16" stroke-width="1"/>
          <path d="M-1.5 -1l3 2M-1.5 1l3 -2" stroke="#fa8c16" stroke-width="1.5" stroke-linecap="round"/>
          <circle cx="-1.5" cy="-1" r="0.3" fill="#fa8c16"/>
          <circle cx="-1.5" cy="1" r="0.3" fill="#fa8c16"/>
        </g>
        
        <!-- 切分后的数据（右侧） -->
        <g>
          <rect x="14" y="6" width="6" height="12" rx="1" stroke="#52c41a" stroke-width="1" fill="rgba(82, 196, 26, 0.1)"/>
          <!-- 选中的列和行 -->
          <rect x="15" y="7" width="2" height="10" fill="#52c41a" opacity="0.4"/>
          <rect x="14" y="9" width="6" height="3" fill="#52c41a" opacity="0.3"/>
          <!-- 表格线 -->
          <line x1="14" y1="9" x2="20" y2="9" stroke="#52c41a" stroke-width="0.8" opacity="0.6"/>
          <line x1="14" y1="12" x2="20" y2="12" stroke="#52c41a" stroke-width="0.8" opacity="0.6"/>
          <line x1="17" y1="6" x2="17" y2="18" stroke="#52c41a" stroke-width="0.8" opacity="0.6"/>
        </g>
        
        <!-- 箭头指示 -->
        <path d="M10.5 12h3" stroke="#fa8c16" stroke-width="1.5"/>
        <path d="M13 11l1.5 1-1.5 1" stroke="#fa8c16" stroke-width="1.5" fill="none"/>
      </svg>
    `,

    // 添加派生列
    add_derive_columns: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主容器框架 -->
        <rect x="2" y="4" width="20" height="16" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 原始数据表格（左侧） -->
        <g opacity="0.8">
          <rect x="4" y="6" width="6" height="12" rx="1" stroke="#1890ff" stroke-width="1" fill="rgba(24, 144, 255, 0.1)"/>
          <!-- 表格线 -->
          <line x1="4" y1="9" x2="10" y2="9" stroke="#1890ff" stroke-width="0.8" opacity="0.6"/>
          <line x1="4" y1="12" x2="10" y2="12" stroke="#1890ff" stroke-width="0.8" opacity="0.6"/>
          <line x1="4" y1="15" x2="10" y2="15" stroke="#1890ff" stroke-width="0.8" opacity="0.6"/>
          <line x1="6.5" y1="6" x2="6.5" y2="18" stroke="#1890ff" stroke-width="0.8" opacity="0.6"/>
          <line x1="8.5" y1="6" x2="8.5" y2="18" stroke="#1890ff" stroke-width="0.8" opacity="0.6"/>
        </g>
        
        <!-- 添加符号（加号） -->
        <g transform="translate(12, 12)">
          <circle cx="0" cy="0" r="2" fill="#52c41a" opacity="0.2" stroke="#52c41a" stroke-width="1"/>
          <path d="M-1.2 0h2.4M0 -1.2v2.4" stroke="#52c41a" stroke-width="1.5" stroke-linecap="round"/>
        </g>
        
        <!-- 扩展后的数据表格（右侧） -->
        <g>
          <rect x="14" y="6" width="7" height="12" rx="1" stroke="#52c41a" stroke-width="1" fill="rgba(82, 196, 26, 0.1)"/>
          <!-- 新增列高亮 -->
          <rect x="19" y="7" width="1.5" height="10" fill="#52c41a" opacity="0.6"/>
          <!-- 表格线 -->
          <line x1="14" y1="9" x2="21" y2="9" stroke="#52c41a" stroke-width="0.8" opacity="0.6"/>
          <line x1="14" y1="12" x2="21" y2="12" stroke="#52c41a" stroke-width="0.8" opacity="0.6"/>
          <line x1="14" y1="15" x2="21" y2="15" stroke="#52c41a" stroke-width="0.8" opacity="0.6"/>
          <line x1="16.5" y1="6" x2="16.5" y2="18" stroke="#52c41a" stroke-width="0.8" opacity="0.6"/>
          <line x1="18.5" y1="6" x2="18.5" y2="18" stroke="#52c41a" stroke-width="0.8" opacity="0.6"/>
          <line x1="19.5" y1="6" x2="19.5" y2="18" stroke="#52c41a" stroke-width="1.2" opacity="0.8"/>
        </g>
        
        <!-- 箭头指示 -->
        <path d="M10.5 12h3" stroke="#52c41a" stroke-width="1.5"/>
        <path d="M13 11l1.5 1-1.5 1" stroke="#52c41a" stroke-width="1.5" fill="none"/>
        
        <!-- 新列标识 -->
        <text x="19.7" y="8" text-anchor="middle" font-size="2.5" fill="#52c41a" font-weight="bold">+</text>
      </svg>
    `,
  },

  // ==================== 机器学习模型节点图标 ====================
  MODEL: {
    // PCA降维
    pca: `<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M6 12l6-6 6 6" stroke="#722ed1" stroke-width="2" fill="none"/>
        <circle cx="12" cy="12" r="2" fill="#722ed1"/>
        <text x="12" y="18" text-anchor="middle" font-size="5" fill="currentColor">PCA</text>
      </svg>
    `,

    // PLS回归
    pls: `<svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M6 18l3-6 3 3 3-9 3 6" stroke="#722ed1" stroke-width="2" fill="none"/>
        <circle cx="6" cy="18" r="1.5" fill="#722ed1"/>
        <circle cx="9" cy="12" r="1.5" fill="#722ed1"/>
        <circle cx="12" cy="15" r="1.5" fill="#722ed1"/>
        <circle cx="15" cy="6" r="1.5" fill="#722ed1"/>
        <circle cx="18" cy="12" r="1.5" fill="#722ed1"/>
        <text x="16" y="19" text-anchor="middle" font-size="3" fill="currentColor">PLS</text>
      </svg>`,

    // 决策树
    decision_tree: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="4" r="2" stroke="#722ed1" stroke-width="2" fill="#722ed1" opacity="0.3"/>
        <circle cx="8" cy="10" r="1.5" stroke="#722ed1" stroke-width="2" fill="#722ed1" opacity="0.3"/>
        <circle cx="16" cy="10" r="1.5" stroke="#722ed1" stroke-width="2" fill="#722ed1" opacity="0.3"/>
        <circle cx="6" cy="16" r="1" stroke="#722ed1" stroke-width="2" fill="#722ed1"/>
        <circle cx="10" cy="16" r="1" stroke="#722ed1" stroke-width="2" fill="#722ed1"/>
        <circle cx="14" cy="16" r="1" stroke="#722ed1" stroke-width="2" fill="#722ed1"/>
        <circle cx="18" cy="16" r="1" stroke="#722ed1" stroke-width="2" fill="#722ed1"/>
        <path d="M12 6l-4 4" stroke="#722ed1" stroke-width="2"/>
        <path d="M12 6l4 4" stroke="#722ed1" stroke-width="2"/>
        <path d="M8 11.5l-2 4.5" stroke="#722ed1" stroke-width="2"/>
        <path d="M8 11.5l2 4.5" stroke="#722ed1" stroke-width="2"/>
        <path d="M16 11.5l-2 4.5" stroke="#722ed1" stroke-width="2"/>
        <path d="M16 11.5l2 4.5" stroke="#722ed1" stroke-width="2"/>
      </svg>
    `,

    // 随机森林
    random_forest: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="6" cy="6" r="1.5" stroke="#722ed1" stroke-width="1.5" fill="#722ed1" opacity="0.3"/>
        <circle cx="12" cy="6" r="1.5" stroke="#722ed1" stroke-width="1.5" fill="#722ed1" opacity="0.3"/>
        <circle cx="18" cy="6" r="1.5" stroke="#722ed1" stroke-width="1.5" fill="#722ed1" opacity="0.3"/>
        <circle cx="4" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="8" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="10" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="14" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="16" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="20" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="6" cy="18" r="0.8" fill="#722ed1"/>
        <circle cx="12" cy="18" r="0.8" fill="#722ed1"/>
        <circle cx="18" cy="18" r="0.8" fill="#722ed1"/>
        <path d="M6 7.5l-2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M6 7.5l2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M12 7.5l-2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M12 7.5l2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M18 7.5l-2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M18 7.5l2 4.5" stroke="#722ed1" stroke-width="1"/>
      </svg>
    `,

    // SARIMA时序
    sarima: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="2" y="2" width="20" height="20" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M4 18l2-4 2 2 2-6 2 4 2-2 2-4 2 2 2-6" stroke="#722ed1" stroke-width="2" fill="none"/>
        <path d="M4 12h16" stroke="currentColor" stroke-width="1" stroke-dasharray="1,1" opacity="0.5"/>
        <circle cx="6" cy="14" r="1" fill="#722ed1"/>
        <circle cx="8" cy="16" r="1" fill="#722ed1"/>
        <circle cx="10" cy="10" r="1" fill="#722ed1"/>
        <circle cx="12" cy="14" r="1" fill="#722ed1"/>
        <circle cx="14" cy="12" r="1" fill="#722ed1"/>
        <circle cx="16" cy="8" r="1" fill="#722ed1"/>
        <circle cx="18" cy="10" r="1" fill="#722ed1"/>
        <circle cx="20" cy="4" r="1" fill="#722ed1"/>
      </svg>
    `,

    // XGBoost
    xgboost: `
     <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="6" cy="6" r="1.5" stroke="#722ed1" stroke-width="1.5" fill="#722ed1" opacity="0.3"/>
        <circle cx="12" cy="6" r="1.5" stroke="#722ed1" stroke-width="1.5" fill="#722ed1" opacity="0.3"/>
        <circle cx="18" cy="6" r="1.5" stroke="#722ed1" stroke-width="1.5" fill="#722ed1" opacity="0.3"/>
        <circle cx="4" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="8" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="10" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="14" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="16" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="20" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <path d="M6 7.5l-2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M6 7.5l2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M12 7.5l-2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M12 7.5l2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M18 7.5l-2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M18 7.5l2 4.5" stroke="#722ed1" stroke-width="1"/>
        <text x="12" y="19" text-anchor="middle" font-size="3" fill="currentColor">XGBOOST</text>
      </svg>
    `,

    // LightGBM
    lightgbm: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="6" cy="6" r="1.5" stroke="#722ed1" stroke-width="1.5" fill="#722ed1" opacity="0.3"/>
        <circle cx="12" cy="6" r="1.5" stroke="#722ed1" stroke-width="1.5" fill="#722ed1" opacity="0.3"/>
        <circle cx="18" cy="6" r="1.5" stroke="#722ed1" stroke-width="1.5" fill="#722ed1" opacity="0.3"/>
        <circle cx="4" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="8" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="10" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="14" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="16" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <circle cx="20" cy="12" r="1" stroke="#722ed1" stroke-width="1.5" fill="#722ed1"/>
        <path d="M6 7.5l-2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M6 7.5l2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M12 7.5l-2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M12 7.5l2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M18 7.5l-2 4.5" stroke="#722ed1" stroke-width="1"/>
        <path d="M18 7.5l2 4.5" stroke="#722ed1" stroke-width="1"/>
        <text x="12" y="19" text-anchor="middle" font-size="3" fill="currentColor">lightGBM</text>
      </svg>
    `,

    // Ridge Regression
    ridge_regression: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M5 16l3-4 3 2 3-6 3 4" stroke="#722ed1" stroke-width="2" fill="none"/>
        <circle cx="5" cy="16" r="1" fill="#722ed1"/>
        <circle cx="8" cy="12" r="1" fill="#722ed1"/>
        <circle cx="11" cy="14" r="1" fill="#722ed1"/>
        <circle cx="14" cy="8" r="1" fill="#722ed1"/>
        <circle cx="17" cy="12" r="1" fill="#722ed1"/>
        <text x="9" y="8" text-anchor="middle" font-size="3.5" fill="currentColor">L2</text>
      </svg>
    `,

    // SVM
    svm: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <!-- 中间决策边界（实线） -->
        <path d="M5 19 L19 5" stroke="#9254de" stroke-width="2"/>
        <!-- 两侧支持线（虚线） -->
        <path d="M7 19 L22 7" stroke="#9254de" stroke-width="1.3" stroke-dasharray="2,2" opacity="0.7"/>
        <path d="M3 15 L17 3" stroke="#9254de" stroke-width="1.3" stroke-dasharray="2,2" opacity="0.7"/>
        <!-- 两类点：蓝色与红色，分隔于两侧 -->
        <circle cx="6" cy="10" r="1.3" fill="#1890ff"/>
        <circle cx="9" cy="9" r="1.3" fill="#1890ff"/>
        <circle cx="9" cy="5" r="1.3" fill="#1890ff"/>
        <circle cx="14" cy="16" r="1.3" fill="#f5222d"/>
        <circle cx="18" cy="16" r="1.3" fill="#f5222d"/>
        <circle cx="17" cy="12" r="1.3" fill="#f5222d"/>
        <text x="15" y="19" text-anchor="middle" font-size="3.5" fill="currentColor">SVM</text>
      </svg>
    `
  },

  // ==================== 优化算法节点图标 ====================
  OPTIMIZATION: {
    // 网格搜索
    grid_search: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M3 8h18" stroke="currentColor" stroke-width="1"/>
        <path d="M3 13h18" stroke="currentColor" stroke-width="1"/>
        <path d="M8 3v18" stroke="currentColor" stroke-width="1"/>
        <path d="M13 3v18" stroke="currentColor" stroke-width="1"/>
        <circle cx="5.5" cy="5.5" r="1" fill="#fa8c16"/>
        <circle cx="10.5" cy="5.5" r="1" fill="#fa8c16"/>
        <circle cx="15.5" cy="5.5" r="1" fill="#fa8c16"/>
        <circle cx="5.5" cy="10.5" r="1" fill="#fa8c16"/>
        <circle cx="10.5" cy="10.5" r="1.5" fill="#52c41a"/>
        <circle cx="15.5" cy="10.5" r="1" fill="#fa8c16"/>
        <circle cx="5.5" cy="15.5" r="1" fill="#fa8c16"/>
        <circle cx="10.5" cy="15.5" r="1" fill="#fa8c16"/>
        <circle cx="15.5" cy="15.5" r="1" fill="#fa8c16"/>
      </svg>
    `,

    // 贝叶斯优化
    bayesian_optimization: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M6 16c2-4 4-2 6-6s4-2 6 2" stroke="#fa8c16" stroke-width="2" fill="none"/>
        <circle cx="8" cy="14" r="1.5" fill="#fa8c16" opacity="0.7"/>
        <circle cx="12" cy="10" r="1.5" fill="#fa8c16" opacity="0.7"/>
        <circle cx="16" cy="12" r="1.5" fill="#fa8c16" opacity="0.7"/>
        <circle cx="14" cy="8" r="2" fill="#52c41a"/>
        <path d="M13 8l1 1 2-2" stroke="white" stroke-width="1.5"/>
      </svg>
    `,

    // 遗传算法
    genetic_algorithm: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M7 7h10" stroke="#fa8c16" stroke-width="2"/>
        <path d="M7 12h10" stroke="#fa8c16" stroke-width="2"/>
        <path d="M7 17h10" stroke="#fa8c16" stroke-width="2"/>
        <circle cx="9" cy="7" r="1" fill="#52c41a"/>
        <circle cx="15" cy="7" r="1" fill="#52c41a"/>
        <circle cx="11" cy="12" r="1" fill="#52c41a"/>
        <circle cx="13" cy="12" r="1" fill="#52c41a"/>
        <circle cx="8" cy="17" r="1" fill="#52c41a"/>
        <circle cx="16" cy="17" r="1" fill="#52c41a"/>
        <path d="M12 2l-1 2 1 1 1-2-1-1z" fill="#fadb14"/>
      </svg>
    `,

    // 粒子群优化
    pso: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
        <circle cx="8" cy="8" r="2" fill="#fa8c16" opacity="0.7"/>
        <circle cx="16" cy="8" r="2" fill="#fa8c16" opacity="0.7"/>
        <circle cx="8" cy="16" r="2" fill="#fa8c16" opacity="0.7"/>
        <circle cx="16" cy="16" r="2" fill="#fa8c16" opacity="0.7"/>
        <circle cx="12" cy="12" r="2.5" fill="#52c41a"/>
        <path d="M8 8l4 4" stroke="#fa8c16" stroke-width="1.5"/>
        <path d="M16 8l-4 4" stroke="#fa8c16" stroke-width="1.5"/>
        <path d="M8 16l4-4" stroke="#fa8c16" stroke-width="1.5"/>
        <path d="M16 16l-4-4" stroke="#fa8c16" stroke-width="1.5"/>
      </svg>
    `,

    // 差分进化
    differential_evolution: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <text x="11" y="19" text-anchor="middle" font-size="15.5" fill="#fa8c16">DE</text>
      </svg>
    `,
    slsqp: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <text x="12" y="16" text-anchor="middle" font-size="7.5" fill="#fa8c16">SLSQP</text>
      </svg>
    `,

    // 模拟退火
    simulated_annealing: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M6 18c2-8 4-4 6-12s4-4 6 4" stroke="#f5222d" stroke-width="2" fill="none"/>
        <circle cx="8" cy="14" r="1" fill="#f5222d"/>
        <circle cx="10" cy="10" r="1" fill="#fa8c16"/>
        <circle cx="12" cy="6" r="1" fill="#fadb14"/>
        <circle cx="14" cy="8" r="1" fill="#52c41a"/>
        <circle cx="16" cy="12" r="1" fill="#1890ff"/>
        <circle cx="18" cy="16" r="1" fill="#722ed1"/>
        <path d="M12 2l-1 2 1 1 1-2-1-1z" fill="#f5222d"/>
      </svg>
    `,

    // 灰狼优化
    gwo: `
      <svg t="1761935790906" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="4388" width="200" height="200">
      <path d="M919.098514 328.704c98.011429-151.990857 12.288-328.704 12.288-328.704C528.5888 113.956571 540.8768 407.917714 542.632229 488.886857c1.755429 56.173714 33.28 67.730286 52.516571 59.465143 75.337143-28.086857 171.593143-51.2 171.593143-51.2-7.021714 125.513143-178.614857 107.373714-178.614857 107.373714s31.524571 61.074286 56.027428 113.956572c22.820571 52.809143 40.301714 123.830857 3.510857 175.030857-38.473143 54.491429-110.299429 44.617143-110.299428 44.617143v-28.086857c29.769143 0 52.516571-6.582857 64.804571-21.504 12.214857-14.848 12.214857-39.643429 5.266286-52.809143-19.309714-33.060571-70.070857-34.669714-96.329143-34.669715-26.331429 0-77.019429 1.609143-96.329143 34.669715-6.948571 13.165714-6.948571 38.034286 5.266286 52.809143 12.288 14.921143 35.035429 21.504 64.804571 21.504v28.086857s-71.826286 9.874286-110.299428-44.617143c-36.790857-51.2-19.309714-122.148571 3.510857-175.030857 22.674286-52.882286 56.027429-113.956571 56.027429-113.956572s-171.593143 18.139429-178.614858-107.373714c0 0 96.256 21.430857 171.593143 51.2 19.236571 6.582857 52.516571-4.973714 52.516572-59.465143 1.755429-80.969143 14.043429-374.930286-386.925715-487.204571 0 0-85.869714 176.713143 12.214858 328.630857 0 0-115.565714 181.686857-103.350858 355.108571 0 0 171.666286 92.452571 231.131429 132.096 38.546286 24.868571 87.625143 59.465143 140.141714 135.460572 20.992 31.451429 36.717714 67.730286 140.068572 71.021714 103.277714-3.291429 119.076571-39.643429 140.068571-71.021714 52.516571-75.995429 101.595429-110.665143 140.068572-135.460572 59.538286-39.643429 231.131429-132.096 231.131428-132.096 8.777143-175.104-105.033143-356.717714-105.033143-356.717714z" fill="#fa8c16" p-id="4389">
      </path>
      </svg>
    `,

    // 鲸鱼优化
    woa: `
      <svg t="1761935723156" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="2076" width="200" height="200"><path d="M602.435048 486.965454s37.341698 178.138508 176.660149 113.563486c0 0-58.218828-55.20958-33.829657-87.635921 24.374163-32.448855 119.304322-129.427705 119.304322-129.427705s77.580078 79.44116 9.057763 154.94253c0 0 68.319697-58.061237 150.364871 8.337345 0 0-113.045686 172.360151-186.610932 104.633298 0 0-133.029798 209.499231-452.67803 234.518768" fill="#469B9D" p-id="2077"></path><path d="M301.960456 249.084732s-17.620238-26.437862-61.670835-23.503657c-44.050596 2.941709-17.620238-64.597535 30.835417-55.79492 48.46316 8.810119 24.967007 46.984801 30.835418 79.298577zM306.830785 168.998197s0.750436-19.901564-22.70069-34.587597c-23.458631-14.686033 14.78359-39.285327 36.148504-17.01989 21.379923 22.272942-4.57766 33.034195-13.447814 51.607487zM316.729037 249.084732s17.620238-26.437862 61.66333-23.503657c44.0581 2.941709 17.635247-64.597535-30.827913-55.79492-48.455655 8.810119-24.967007 46.984801-30.835417 79.298577z" fill="#2595CE" p-id="2078"></path><path d="M309.337242 585.857915m-309.337242 0a309.337242 309.337242 0 1 0 618.674484 0 309.337242 309.337242 0 1 0-618.674484 0Z" fill="#469B9D" p-id="2079"></path><path d="M0.41274 601.879725s106.374309 41.994401 186.010582-7.324256c45.168746-27.968751 40.966304 172.472716 172.007446 207.593123 131.033638 35.112903 348.532516-17.305055 478.958301-150.770105 0 0-275.552611 400.762865-681.283363 215.037448 0 0.007504-149.389303-63.824586-155.692966-264.53621z" fill="#D8D8D8" p-id="2080"></path><path d="M264.551219 584.004338c-0.067539 23.668753 3.204362 47.277471 9.830712 69.738022 1.70349 5.598253 3.647119 11.106453 5.853401 16.509593 2.243804 5.380626 4.802791 10.603661 7.586908 15.691618l4.502617 7.421812 5.020417 7.046595 5.45567 6.686385c1.883594 2.161256 3.984815 4.127398 5.965966 6.206106 4.187433 3.902267 8.554971 7.631935 13.365266 10.731235 2.296334 1.718499 4.795286 3.11431 7.324256 4.450086 2.498952 1.395811 4.982895 2.814135 7.669457 3.81972 5.185513 2.438917 10.686209 4.089876 16.186905 5.718322 5.613262 1.155672 11.173993 2.709074 16.95235 3.091797l8.599997 0.900523 8.667537 0.262653c5.785862 0.420244 11.594237-0.397731 17.395107-0.525306 5.785862-0.472775 11.564219-1.388307 17.357586-2.04869l17.215003-3.33944-1.928621 1.268236c1.448342-2.056195 2.791622-5.027921 3.932285-7.721986 1.05061-2.829144 2.018673-5.710818 2.686561-8.69005 0.87801-2.926701 1.103141-6.026001 1.70349-9.027745 0.24014-3.069283 0.652879-6.131062 0.750436-9.222859-0.037522-3.091797 0.12007-6.198602-0.075044-9.305407l-0.802966-9.312912-1.598429-9.252876c-0.435253-3.106805-1.485863-6.101045-2.191273-9.15532-0.802967-3.039266-1.508376-6.108549-2.64904-9.065267l-3.091796-8.937694c-1.013089-2.99424-2.378882-5.853401-3.564571-8.79511-1.238219-2.911692-2.393891-5.86841-3.714659-8.750084-2.881674-5.643279-5.620766-11.391619-8.637519-16.989872l-9.55305-16.562124 10.828792 15.804183c3.369458 5.425653 6.483767 11.023905 9.748164 16.547115 1.508376 2.82164 2.866666 5.740836 4.299998 8.599997 1.365794 2.911692 2.979231 5.710818 4.127399 8.720067l3.51204 8.997728c1.268237 2.971727 2.11623 6.093541 3.054275 9.185337 0.847993 3.11431 2.033682 6.146071 2.611518 9.342929l2.011168 9.530538 1.208202 9.703138c0.330192 3.249388 0.29267 6.528794 0.457766 9.808199 0.022513 3.279406-0.277661 6.566315-0.442757 9.853225-0.58534 3.256892-0.795462 6.566315-1.710994 9.785686a73.737846 73.737846 0 0 1-2.844153 9.583069c-1.328272 3.174344-2.498952 6.108549-4.675216 9.320415l-0.682897 1.013089-1.245724 0.255148-17.60523 3.639615c-5.958462 0.772949-11.894411 1.771029-17.882891 2.348865-6.026001 0.217626-12.014481 1.110645-18.078004 0.772949l-9.080276-0.1726c-3.016753-0.195113-6.033506-0.660384-9.050259-0.990576-6.056019-0.480279-11.976959-2.183769-17.897899-3.497032-5.838392-1.793542-11.661776-3.639615-17.184986-6.311167-2.851657-1.110645-5.493192-2.656544-8.15724-4.187433a59.059317 59.059317 0 0 1-7.774517-4.855321c-5.102965-3.384467-9.725651-7.421812-14.130711-11.639263-2.078708-2.228795-4.277485-4.352529-6.251132-6.671377l-5.673297-7.15916-4.997904-7.609421-4.412564-7.939614a170.093834 170.093834 0 0 1-7.256716-16.547114 194.107787 194.107787 0 0 1-5.365618-17.169977 210.647398 210.647398 0 0 1-3.699649-17.545195 244.34948 244.34948 0 0 1-2.033682-17.755317c-0.900523-11.864394-1.110645-23.788823 0.060035-35.600686z" fill="#218588" p-id="2081"></path><path d="M129.862957 482.110132m-28.756709 0a28.756709 28.756709 0 1 0 57.513419 0 28.756709 28.756709 0 1 0-57.513419 0Z" fill="#434849" p-id="2082"></path><path d="M140.721767 476.571914m-10.85881 0a10.85881 10.85881 0 1 0 21.71762 0 10.85881 10.85881 0 1 0-21.71762 0Z" fill="#FFFFFF" p-id="2083"></path></svg>
    `,
    hho: `<svg t="1762002098657" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="5903" width="200" height="200">
          <path d="M292.141176 86.337255c23.090196 0 45.176471 5.019608 66.258824 16.062745 14.054902 7.027451 29.113725 15.058824 51.2 26.101961 6.023529 3.011765 26.101961 14.054902 27.105882 14.054902 11.043137 6.023529 20.078431 10.039216 28.109804 14.054902 1.003922 0 1.003922 0 1.003922 1.003921 112.439216 58.227451 166.65098 86.337255 182.713725 96.376471 50.196078 30.117647 124.486275 88.345098 189.741177 149.584314 33.129412 30.117647 61.239216 60.235294 82.321568 85.333333 27.105882 32.12549 43.168627 57.223529 47.184314 81.317647v4.015686c4.015686 49.192157-11.043137 97.380392-42.164706 135.529412-17.066667 22.086275-38.14902 41.160784-62.243137 56.219608l-88.345098 54.211765c-4.015686 2.007843-9.035294 1.003922-11.043137-3.011765-1.003922-2.007843-1.003922-4.015686-1.003922-6.02353l25.098039-95.372549v-1.003921c-1.003922-1.003922-2.007843-3.011765-4.015686-5.019608-4.015686-4.015686-11.043137-9.035294-21.082353-13.05098-63.247059-27.105882-133.521569-34.133333-200.784314-22.086275h-2.007843c-28.109804 4.015686-56.219608 14.054902-80.313725 29.113726-6.023529 4.015686-12.047059 8.031373-18.070588 13.05098l-6.02353 6.023529-1.003921 1.003922c-25.098039 21.082353-40.156863 51.2-41.160785 84.329412 0 21.082353-8.031373 41.160784-21.082353 57.223529-32.12549 38.14902-89.34902 43.168627-127.498039 11.043137-92.360784-78.305882-151.592157-157.615686-175.686274-238.933333C43.168627 478.870588 67.262745 309.207843 156.611765 170.666667l3.011764-5.019608c2.007843-4.015686 4.015686-7.027451 7.027451-10.039216 2.007843-2.007843 3.011765-5.019608 5.019608-7.027451 0 0 1.003922-2.007843 2.007843-2.007843 1.003922-1.003922 1.003922-2.007843 2.007844-2.007843l1.003921-2.007843 2.007843-2.007843c27.105882-34.133333 68.266667-53.207843 113.443137-54.211765z m0 96.37647c-15.058824 0-30.117647 7.027451-40.156862 19.07451-1.003922 1.003922-2.007843 2.007843-3.011765 4.015687l-1.003922 1.003921c0 1.003922-1.003922 1.003922-1.003921 1.003922-1.003922 1.003922-1.003922 2.007843-1.003922 2.007843v1.003921l-2.007843 3.011765v1.003922l-5.019608 6.023529-2.007843 3.011765c-73.286275 114.447059-94.368627 254.996078-56.219608 385.505882 17.066667 58.227451 61.239216 120.470588 135.529412 184.721569 5.019608-56.219608 32.12549-107.419608 74.290196-143.560785l8.031373-7.027451 2.007843-2.007843c8.031373-6.023529 16.062745-13.05098 25.098039-18.070588l2.007843-1.003921 2.007843-1.003922c35.137255-22.086275 75.294118-36.141176 116.454902-42.164706 86.337255-16.062745 174.682353-6.023529 254.996079 28.109804h2.007843c19.07451 8.031373 35.137255 19.07451 48.188235 31.121569l4.015686 4.015686c12.047059-16.062745 18.070588-36.141176 17.066667-57.223529-1.003922-1.003922-1.003922-3.011765-2.007843-5.019608-4.015686-7.027451-12.047059-17.066667-23.090196-31.121569-18.070588-22.086275-44.172549-48.188235-75.294118-77.301961-61.239216-57.223529-130.509804-111.435294-172.67451-137.537255-12.047059-7.027451-62.243137-34.133333-177.694117-93.364706h-1.003922l-28.109804-14.054901-14.054902-7.027451c-6.023529-3.011765-11.043137-6.023529-13.05098-7.027451-23.090196-12.047059-37.145098-19.07451-50.196078-26.101961-8.031373-2.007843-15.058824-4.015686-23.090197-4.015687z m113.443138 125.490197c99.388235 45.176471 194.760784 98.384314 285.113725 160.627451-32.12549 29.113725-76.298039 41.160784-118.462745 31.121568-12.047059-3.011765-24.094118-8.031373-35.137255-13.05098-93.364706-41.160784-131.513725-178.698039-131.513725-178.698039z" fill="#fa8c16" p-id="5904"></path>
    </svg>`
  },

  // ==================== 可视化节点图标 ====================
  VISUALIZATION: {
    // 数据分析
    data_analysis: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <rect x="5" y="15" width="2" height="4" fill="#1890ff"/>
        <rect x="8" y="12" width="2" height="7" fill="#52c41a"/>
        <rect x="11" y="8" width="2" height="11" fill="#fa8c16"/>
        <rect x="14" y="10" width="2" height="9" fill="#722ed1"/>
        <rect x="17" y="13" width="2" height="6" fill="#f5222d"/>
        <circle cx="12" cy="5" r="1.5" fill="#fadb14"/>
        <path d="M11 5l1 1 2-2" stroke="white" stroke-width="1"/>
      </svg>
    `,

    // 趋势图表
    trend_chart: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M6 18l2-4 2 2 2-6 2 4 2-2 2-4" stroke="#1890ff" stroke-width="2" fill="none"/>
        <circle cx="6" cy="18" r="1.5" fill="#1890ff"/>
        <circle cx="8" cy="14" r="1.5" fill="#1890ff"/>
        <circle cx="10" cy="16" r="1.5" fill="#1890ff"/>
        <circle cx="12" cy="10" r="1.5" fill="#1890ff"/>
        <circle cx="14" cy="14" r="1.5" fill="#1890ff"/>
        <circle cx="16" cy="12" r="1.5" fill="#1890ff"/>
        <circle cx="18" cy="8" r="1.5" fill="#1890ff"/>
        <path d="M18 6l2 2-2 2" stroke="#52c41a" stroke-width="2"/>
      </svg>
    `,

    // 开关图表
    switch_chart: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="6" y="10" width="12" height="4" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <circle cx="16" cy="12" r="2" fill="#52c41a"/>
        <path d="M8 12h6" stroke="currentColor" stroke-width="1"/>
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M7 7h10" stroke="currentColor" stroke-width="1"/>
        <path d="M7 17h10" stroke="currentColor" stroke-width="1"/>
        <circle cx="9" cy="7" r="0.5" fill="currentColor"/>
        <circle cx="15" cy="7" r="0.5" fill="currentColor"/>
        <circle cx="9" cy="17" r="0.5" fill="currentColor"/>
        <circle cx="15" cy="17" r="0.5" fill="currentColor"/>
      </svg>
    `,

    // 关系热力图
    relationship_heatmap: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主容器框架 -->
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 热力图网格 -->
        <!-- 第一行 -->
        <rect x="5" y="5" width="2.5" height="2.5" fill="#f5222d" opacity="0.9" rx="0.3"/>
        <rect x="8" y="5" width="2.5" height="2.5" fill="#fa8c16" opacity="0.7" rx="0.3"/>
        <rect x="11" y="5" width="2.5" height="2.5" fill="#fadb14" opacity="0.5" rx="0.3"/>
        <rect x="14" y="5" width="2.5" height="2.5" fill="#52c41a" opacity="0.3" rx="0.3"/>
        <rect x="17" y="5" width="2.5" height="2.5" fill="#1890ff" opacity="0.2" rx="0.3"/>
        
        <!-- 第二行 -->
        <rect x="5" y="8" width="2.5" height="2.5" fill="#fa8c16" opacity="0.7" rx="0.3"/>
        <rect x="8" y="8" width="2.5" height="2.5" fill="#f5222d" opacity="0.9" rx="0.3"/>
        <rect x="11" y="8" width="2.5" height="2.5" fill="#fa8c16" opacity="0.6" rx="0.3"/>
        <rect x="14" y="8" width="2.5" height="2.5" fill="#fadb14" opacity="0.4" rx="0.3"/>
        <rect x="17" y="8" width="2.5" height="2.5" fill="#52c41a" opacity="0.3" rx="0.3"/>
        
        <!-- 第三行 -->
        <rect x="5" y="11" width="2.5" height="2.5" fill="#fadb14" opacity="0.5" rx="0.3"/>
        <rect x="8" y="11" width="2.5" height="2.5" fill="#fa8c16" opacity="0.6" rx="0.3"/>
        <rect x="11" y="11" width="2.5" height="2.5" fill="#f5222d" opacity="0.9" rx="0.3"/>
        <rect x="14" y="11" width="2.5" height="2.5" fill="#fa8c16" opacity="0.7" rx="0.3"/>
        <rect x="17" y="11" width="2.5" height="2.5" fill="#fadb14" opacity="0.4" rx="0.3"/>
        
        <!-- 第四行 -->
        <rect x="5" y="14" width="2.5" height="2.5" fill="#52c41a" opacity="0.3" rx="0.3"/>
        <rect x="8" y="14" width="2.5" height="2.5" fill="#fadb14" opacity="0.4" rx="0.3"/>
        <rect x="11" y="14" width="2.5" height="2.5" fill="#fa8c16" opacity="0.7" rx="0.3"/>
        <rect x="14" y="14" width="2.5" height="2.5" fill="#f5222d" opacity="0.9" rx="0.3"/>
        <rect x="17" y="14" width="2.5" height="2.5" fill="#fa8c16" opacity="0.6" rx="0.3"/>
        
        <!-- 第五行 -->
        <rect x="5" y="17" width="2.5" height="2.5" fill="#1890ff" opacity="0.2" rx="0.3"/>
        <rect x="8" y="17" width="2.5" height="2.5" fill="#52c41a" opacity="0.3" rx="0.3"/>
        <rect x="11" y="17" width="2.5" height="2.5" fill="#fadb14" opacity="0.4" rx="0.3"/>
        <rect x="14" y="17" width="2.5" height="2.5" fill="#fa8c16" opacity="0.6" rx="0.3"/>
        <rect x="17" y="17" width="2.5" height="2.5" fill="#f5222d" opacity="0.9" rx="0.3"/>
        
        <!-- 网格分隔线 -->
        <g stroke="currentColor" stroke-width="0.5" opacity="0.3">
          <line x1="7.5" y1="5" x2="7.5" y2="19.5"/>
          <line x1="10.5" y1="5" x2="10.5" y2="19.5"/>
          <line x1="13.5" y1="5" x2="13.5" y2="19.5"/>
          <line x1="16.5" y1="5" x2="16.5" y2="19.5"/>
          <line x1="5" y1="7.5" x2="19.5" y2="7.5"/>
          <line x1="5" y1="10.5" x2="19.5" y2="10.5"/>
          <line x1="5" y1="13.5" x2="19.5" y2="13.5"/>
          <line x1="5" y1="16.5" x2="19.5" y2="16.5"/>
        </g>
        
        <!-- 关系强度指示器 -->
        <g opacity="0.8">
          <circle cx="6.25" cy="6.25" r="0.3" fill="white"/>
          <circle cx="12.25" cy="12.25" r="0.3" fill="white"/>
          <circle cx="18.25" cy="18.25" r="0.3" fill="white"/>
        </g>
      </svg>
    `,

    // 因子重要得分图
    feature_importance: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主容器框架 -->
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 水平条形图 - 按重要性倒序排列 -->
        <!-- F1: 0.95 (最高，排在最上面) -->
        <text x="4" y="6.5" font-size="3" fill="currentColor" text-anchor="start">1</text>
        <rect x="7" y="5" width="12" height="1.5" fill="#f5222d" opacity="0.8" rx="0.3"/>
        
        <!-- F3: 0.82 -->
        <text x="4" y="9" font-size="3" fill="currentColor" text-anchor="start">3</text>
        <rect x="7" y="7.5" width="10" height="1.5" fill="#fa8c16" opacity="0.8" rx="0.3"/>
        
        <!-- F2: 0.67 -->
        <text x="4" y="11.5" font-size="3" fill="currentColor" text-anchor="start">2</text>
        <rect x="7" y="10" width="8" height="1.5" fill="#fadb14" opacity="0.8" rx="0.3"/>
        
        <!-- F5: 0.45 -->
        <text x="4" y="14" font-size="3" fill="currentColor" text-anchor="start">5</text>
        <rect x="7" y="12.5" width="5.5" height="1.5" fill="#52c41a" opacity="0.8" rx="0.3"/>
        
        <!-- F4: 0.28 -->
        <text x="4" y="16.5" font-size="3" fill="currentColor" text-anchor="start">4</text>
        <rect x="7" y="15" width="3.5" height="1.5" fill="#1890ff" opacity="0.8" rx="0.3"/>
        
        <!-- F6: 0.15 (最低) -->
        <text x="4" y="19" font-size="3" fill="currentColor" text-anchor="start">6</text>
        <rect x="7" y="17.5" width="2" height="1.5" fill="#722ed1" opacity="0.8" rx="0.3"/>
        
        <!-- 重要性指示器 -->
        <circle cx="19.5" cy="5.8" r="0.8" fill="#f5222d" opacity="0.3"/>
        <text x="19.5" y="6.2" text-anchor="middle" font-size="2" fill="currentColor" font-weight="bold">!</text>
      </svg>
    `,

    // 表格显示
    table_view: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主容器框架 -->
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 表格头部背景 -->
        <rect x="5" y="5" width="14" height="4" fill="currentColor" opacity="0.1" rx="1"/>
        
        <!-- 表格网格线 -->
        <!-- 水平分隔线 -->
        <line x1="5" y1="9" x2="19" y2="9" stroke="currentColor" stroke-width="1.5"/>
        <line x1="5" y1="13.5" x2="19" y2="13.5" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        <line x1="5" y1="18" x2="19" y2="18" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        
        <!-- 垂直分隔线 -->
        <line x1="9.7" y1="5" x2="9.7" y2="19" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        <line x1="14.3" y1="5" x2="14.3" y2="19" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        
        <!-- 表头内容 -->
        <circle cx="7.35" cy="7" r="1" fill="#1890ff" opacity="0.8"/>
        <circle cx="12" cy="7" r="1" fill="#52c41a" opacity="0.8"/>
        <circle cx="16.65" cy="7" r="1" fill="#fa8c16" opacity="0.8"/>
        
        <!-- 数据行内容 -->
        <!-- 第一行数据 -->
        <rect x="6" y="10.5" width="2.7" height="1" fill="#1890ff" opacity="0.6" rx="0.5"/>
        <rect x="10.5" y="10.5" width="2.8" height="1" fill="#52c41a" opacity="0.6" rx="0.5"/>
        <rect x="15" y="10.5" width="3.3" height="1" fill="#fa8c16" opacity="0.6" rx="0.5"/>
        
        <!-- 第二行数据 -->
        <rect x="6" y="15" width="3.2" height="1" fill="#1890ff" opacity="0.4" rx="0.5"/>
        <rect x="10.5" y="15" width="2.3" height="1" fill="#52c41a" opacity="0.4" rx="0.5"/>
        <rect x="15" y="15" width="2.8" height="1" fill="#fa8c16" opacity="0.4" rx="0.5"/>
        
      </svg>
    `,

    // 因子趋势折线图 (DataLine)
    factor_trend_line: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主容器框架 -->
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 坐标轴 -->
        <line x1="5" y1="19" x2="19" y2="19" stroke="currentColor" stroke-width="1.5" opacity="0.6"/>
        <line x1="5" y1="5" x2="5" y2="19" stroke="currentColor" stroke-width="1.5" opacity="0.6"/>
        
        <!-- 因子趋势线 - 主要趋势 -->
        <path d="M6 16l2-3 2 1 2-4 2 2 2-5 2 3" stroke="#1890ff" stroke-width="1.8" fill="none"/>
        
        <!-- 数据点 -->
        <circle cx="6" cy="16" r="1.2" fill="#1890ff"/>
        <circle cx="8" cy="13" r="1.2" fill="#1890ff"/>
        <circle cx="10" cy="14" r="1.2" fill="#1890ff"/>
        <circle cx="12" cy="10" r="1.2" fill="#1890ff"/>
        <circle cx="14" cy="12" r="1.2" fill="#1890ff"/>
        <circle cx="16" cy="7" r="1.2" fill="#1890ff"/>
        <circle cx="18" cy="10" r="1.2" fill="#1890ff"/>
        
        <!-- 趋势指示器 -->
        <path d="M16 6l2 1-1 2" stroke="#52c41a" stroke-width="2" fill="none"/>
        
        <!-- 因子标识 -->
        <text x="8" y="17.5" font-size="3" fill="currentColor" font-weight="bold">Factor</text>
      </svg>
    `,

    // 因子分布直方图 (BarChart)
    factor_distribution: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主容器框架 -->
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 坐标轴 -->
        <line x1="5" y1="19" x2="19" y2="19" stroke="currentColor" stroke-width="1.5" opacity="0.6"/>
        <line x1="5" y1="5" x2="5" y2="19" stroke="currentColor" stroke-width="1.5" opacity="0.6"/>
        
        <!-- 分布直方图柱状图 -->
        <rect x="6" y="17" width="1.5" height="2" fill="#1890ff" opacity="0.7" rx="0.2"/>
        <rect x="8" y="14" width="1.5" height="5" fill="#1890ff" opacity="0.8" rx="0.2"/>
        <rect x="10" y="11" width="1.5" height="8" fill="#1890ff" opacity="0.9" rx="0.2"/>
        <rect x="12" y="8" width="1.5" height="11" fill="#52c41a" opacity="0.9" rx="0.2"/>
        <rect x="14" y="10" width="1.5" height="9" fill="#1890ff" opacity="0.9" rx="0.2"/>
        <rect x="16" y="13" width="1.5" height="6" fill="#1890ff" opacity="0.8" rx="0.2"/>
        <rect x="18" y="16" width="1.5" height="3" fill="#1890ff" opacity="0.7" rx="0.2"/>
        
        <!-- 正态分布曲线覆盖 -->
        <path d="M6 17c2-1 4-3 6-5s4-2 6 0" stroke="#fa8c16" stroke-width="2" fill="none" opacity="0.8"/>
        
        <!-- 分布标识 -->
        <text x="7" y="6.5" font-size="3" fill="currentColor" font-weight="bold">Dist</text>
        
        <!-- 峰值指示器 -->
        <circle cx="12.75" cy="7" r="0.8" fill="#52c41a" opacity="0.6"/>
      </svg>
    `,

    // 预测折线对比图 (TrendCharts)
    prediction_line_comparison: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主容器框架 -->
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 坐标轴 -->
        <line x1="5" y1="19" x2="19" y2="19" stroke="currentColor" stroke-width="1.5" opacity="0.6"/>
        <line x1="5" y1="5" x2="5" y2="19" stroke="currentColor" stroke-width="1.5" opacity="0.6"/>
        
        <!-- 真实值折线 (实线) -->
        <path d="M6 15l2-2 2 1 2-3 2 2 2-4 2 3" stroke="#52c41a" stroke-width="1.8" fill="none"/>
        
        <!-- 预测值折线 (虚线) -->
        <path d="M6 16l2-1 2-1 2-2 2 1 2-3 2 2" stroke="#1890ff" stroke-width="1.8" fill="none" stroke-dasharray="4,2"/>
        
        <!-- 真实值数据点 -->
        <circle cx="6" cy="15" r="1" fill="#52c41a"/>
        <circle cx="8" cy="13" r="1" fill="#52c41a"/>
        <circle cx="10" cy="14" r="1" fill="#52c41a"/>
        <circle cx="12" cy="11" r="1" fill="#52c41a"/>
        <circle cx="14" cy="13" r="1" fill="#52c41a"/>
        <circle cx="16" cy="9" r="1" fill="#52c41a"/>
        <circle cx="18" cy="12" r="1" fill="#52c41a"/>
        
        <!-- 预测值数据点 -->
        <circle cx="6" cy="16" r="1" fill="#1890ff" opacity="0.8"/>
        <circle cx="8" cy="15" r="1" fill="#1890ff" opacity="0.8"/>
        <circle cx="10" cy="14" r="1" fill="#1890ff" opacity="0.8"/>
        <circle cx="12" cy="12" r="1" fill="#1890ff" opacity="0.8"/>
        <circle cx="14" cy="13" r="1" fill="#1890ff" opacity="0.8"/>
        <circle cx="16" cy="10" r="1" fill="#1890ff" opacity="0.8"/>
        <circle cx="18" cy="12" r="1" fill="#1890ff" opacity="0.8"/>
        
        <!-- 图例标识 -->
        <line x1="6.5" y1="6" x2="8.5" y2="6" stroke="#52c41a" stroke-width="2"/>
        <text x="9" y="6.5" font-size="2.5" fill="currentColor">Real</text>
        <line x1="13" y1="6" x2="15" y2="6" stroke="#1890ff" stroke-width="2" stroke-dasharray="2,1"/>
        <text x="15.5" y="6.5" font-size="2.5" fill="currentColor">Pred</text>
      </svg>
    `,

    // 预测散点交叉图 (ScatterChart)
    prediction_scatter_cross: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主容器框架 -->
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 坐标轴 -->
        <line x1="5" y1="19" x2="19" y2="19" stroke="currentColor" stroke-width="1.5" opacity="0.6"/>
        <line x1="5" y1="5" x2="5" y2="19" stroke="currentColor" stroke-width="1.5" opacity="0.6"/>
        
        <!-- 理想预测对角线 (y=x) -->
        <line x1="5" y1="19" x2="19" y2="5" stroke="red" stroke-width="1.5" stroke-dasharray="3,2" opacity="0.8"/>
        
        <!-- 散点数据 - 真实值 vs 预测值 -->
        <!-- 接近对角线的点（预测较准确） -->
        <circle cx="7" cy="17" r="1.2" fill="#61dd12" opacity="0.8"/>
        <circle cx="11" cy="13" r="1.2" fill="#52c41a" opacity="0.8"/>
        <circle cx="15" cy="9" r="1.2" fill="#52c41a" opacity="0.8"/>
        
        <!-- 偏离对角线的点（预测误差较大） -->
        <circle cx="8" cy="12" r="1.2" fill="#1890ff" opacity="0.7"/>
        <circle cx="10" cy="16" r="1.2" fill="#1890ff" opacity="0.7"/>
        <circle cx="12" cy="8" r="1.2" fill="#1890ff" opacity="0.7"/>
        <circle cx="14" cy="14" r="1.2" fill="#1890ff" opacity="0.7"/>
        <circle cx="16" cy="12" r="1.2" fill="#1890ff" opacity="0.7"/>
        
      </svg>
    `,
    loss_curve: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 图表框架 -->
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 坐标轴 -->
        <line x1="5" y1="19" x2="19" y2="19" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        <line x1="5" y1="19" x2="5" y2="5" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        
        <!-- 损失曲线（简洁的下降趋势） -->
        <path d="M6 8 Q9 15 12 16 Q15 16.5 18 17" stroke="#1890ff" stroke-width="2" fill="none"/>

        <text x="9.5" y="8.5" font-size="3.5" fill="currentColor">LOSS</text>
      </svg>
    `,

    // ROC曲线
    roc_curve: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 图表框架 -->
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        
        <!-- 坐标轴 -->
        <line x1="5" y1="19" x2="19" y2="19" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        <line x1="5" y1="19" x2="5" y2="5" stroke="currentColor" stroke-width="1" opacity="0.6"/>
        
        <!-- 对角线（随机分类器基准线） -->
        <line x1="5" y1="19" x2="19" y2="5" stroke="#d9d9d9" stroke-width="1" stroke-dasharray="2,2" opacity="0.8"/>
        
        <!-- ROC曲线（向左上角弯曲的良好分类器曲线） -->
        <path d="M5 19 Q6 14 8 10 Q10 7 13 6 Q16 5 19 5" stroke="#52c41a" stroke-width="1" fill="none"/>
        
        <!-- 关键点标记 -->
        <circle cx="5" cy="19" r="1.2" fill="#52c41a"/>
        <circle cx="8" cy="10" r="1.2" fill="#52c41a"/>
        <circle cx="13" cy="6" r="1.2" fill="#52c41a"/>
        <circle cx="19" cy="5" r="1.2" fill="#52c41a"/>
        
        <!-- AUC区域填充（简化表示） -->
        <path d="M5 19 Q6 14 8 10 Q10 7 13 6 Q16 5 19 5 L19 19 Z" fill="#52c41a" opacity="0.1"/>
        
        <!-- ROC标识 -->
        <text x="12" y="18" font-size="3" fill="currentColor" font-weight="bold">ROC</text>
      </svg>
    `
  },

  // ==================== 预测节点图标 ====================
  PREDICTION: {
    // 数据预测
    predict_data: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M6 12l3-3 3 3 3-3 3 3" stroke="currentColor" stroke-width="2" fill="none"/>
        <circle cx="6" cy="12" r="1" fill="#52c41a"/>
        <circle cx="9" cy="9" r="1" fill="#52c41a"/>
        <circle cx="12" cy="12" r="1" fill="#52c41a"/>
        <circle cx="15" cy="9" r="1" fill="#52c41a"/>
        <circle cx="18" cy="12" r="1" fill="#52c41a"/>
        <path d="M18 12l3 0" stroke="#fadb14" stroke-width="2" stroke-dasharray="2,2"/>
        <circle cx="21" cy="12" r="1.5" fill="#1890ff"/>
      </svg>
    `
  },

  // ==================== 深度学习模型节点图标 ====================
  DEEP_LEARNING: {
    // BP神经网络
    bp_neural_network: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="6" cy="6" r="2" fill="${COLORS.DEEP_LEARNING}" fill-opacity="0.4"/>
        <circle cx="6" cy="12" r="2" fill="${COLORS.DEEP_LEARNING}" fill-opacity="0.4"/>
        <circle cx="6" cy="18" r="2" fill="${COLORS.DEEP_LEARNING}" fill-opacity="0.4"/>
        
        <circle cx="12" cy="9" r="2" fill="${COLORS.DEEP_LEARNING}" fill-opacity="0.7"/>
        <circle cx="12" cy="15" r="2" fill="${COLORS.DEEP_LEARNING}" fill-opacity="0.7"/>
        
        <circle cx="18" cy="12" r="2" fill="${COLORS.DEEP_LEARNING}"/>
        
        <path d="M8 6L10 9" stroke="${COLORS.DEEP_LEARNING}" stroke-width="1" opacity="0.5"/>
        <path d="M8 12L10 9" stroke="${COLORS.DEEP_LEARNING}" stroke-width="1" opacity="0.5"/>
        <path d="M8 12L10 15" stroke="${COLORS.DEEP_LEARNING}" stroke-width="1" opacity="0.5"/>
        <path d="M8 18L10 15" stroke="${COLORS.DEEP_LEARNING}" stroke-width="1" opacity="0.5"/>
        
        <path d="M14 9L16 12" stroke="${COLORS.DEEP_LEARNING}" stroke-width="1" opacity="0.5"/>
        <path d="M14 15L16 12" stroke="${COLORS.DEEP_LEARNING}" stroke-width="1" opacity="0.5"/>
      </svg>
    `,

    // LSTM神经网络
    lstm_neural_network: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="6" width="16" height="12" rx="2" stroke="${COLORS.DEEP_LEARNING}" stroke-width="2" fill="${COLORS.DEEP_LEARNING}" fill-opacity="0.1"/>
        <circle cx="8" cy="12" r="1.5" stroke="${COLORS.DEEP_LEARNING}" stroke-width="1.5"/>
        <circle cx="12" cy="12" r="1.5" fill="${COLORS.DEEP_LEARNING}"/>
        <path d="M16 10L18 12L16 14" stroke="${COLORS.DEEP_LEARNING}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M6 12H10" stroke="${COLORS.DEEP_LEARNING}" stroke-width="1.5"/>
        <path d="M11 9C11 9 13 6 16 6" stroke="${COLORS.DEEP_LEARNING}" stroke-width="1.5" stroke-dasharray="2 2"/>
      </svg>
    `
  },

  // ==================== 加载节点图标 ====================
  LOADING: {
    // 加载模型
    load_model: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M5 15V19C5 20.1046 5.89543 21 7 21H17C18.1046 21 19 20.1046 19 19V15" stroke="${COLORS.LOADING}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M12 3V15" stroke="${COLORS.LOADING}" stroke-width="2" stroke-linecap="round"/>
        <path d="M8 11L12 15L16 11" stroke="${COLORS.LOADING}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <rect x="14" y="4" width="6" height="6" rx="1" fill="${COLORS.MODEL}" stroke="white" stroke-width="1.5"/>
      </svg>
    `,

    // 加载数据
    load_data: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M4 6C4 4.89543 4.89543 4 6 4H18C19.1046 4 20 4.89543 20 6V18C20 19.1046 19.1046 20 18 20H6C4.89543 20 4 19.1046 4 18V6Z" stroke="${COLORS.IMPORT}" stroke-width="2" fill="${COLORS.IMPORT}" fill-opacity="0.1"/>
        <path d="M4 10H20" stroke="${COLORS.IMPORT}" stroke-width="1.5" opacity="0.5"/>
        <path d="M10 4V20" stroke="${COLORS.IMPORT}" stroke-width="1.5" opacity="0.5"/>
        <circle cx="15" cy="15" r="5" fill="white" stroke="${COLORS.LOADING}" stroke-width="1.5"/>
        <path d="M15 12V16" stroke="${COLORS.LOADING}" stroke-width="1.5" stroke-linecap="round"/>
        <path d="M13.5 14.5L15 16L16.5 14.5" stroke="${COLORS.LOADING}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
    `,

    // 加载标准化器
    load_scaler: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M5 15V19C5 20.1046 5.89543 21 7 21H17C18.1046 21 19 20.1046 19 19V15" stroke="${COLORS.LOADING}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M12 3V15" stroke="${COLORS.LOADING}" stroke-width="2" stroke-linecap="round"/>
        <path d="M8 11L12 15L16 11" stroke="${COLORS.LOADING}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="17" cy="6" r="3" fill="${COLORS.PROCESS}" stroke="white" stroke-width="1.5"/>
        <path d="M16 7L18 5" stroke="white" stroke-width="1" stroke-linecap="round"/>
      </svg>
    `
  },

  // ==================== 保存节点图标 ====================
  SAVING: {
    // 保存模型
    save_model: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M5 15V19C5 20.1046 5.89543 21 7 21H17C18.1046 21 19 20.1046 19 19V15" stroke="${COLORS.SAVING}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M12 16V4" stroke="${COLORS.SAVING}" stroke-width="2" stroke-linecap="round"/>
        <path d="M8 8L12 4L16 8" stroke="${COLORS.SAVING}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <rect x="14" y="14" width="6" height="6" rx="1" fill="${COLORS.MODEL}" stroke="white" stroke-width="1.5"/>
      </svg>
    `,

    // 保存标准化器
    save_scaler: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M5 15V19C5 20.1046 5.89543 21 7 21H17C18.1046 21 19 20.1046 19 19V15" stroke="${COLORS.SAVING}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M12 16V4" stroke="${COLORS.SAVING}" stroke-width="2" stroke-linecap="round"/>
        <path d="M8 8L12 4L16 8" stroke="${COLORS.SAVING}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="17" cy="17" r="3" fill="${COLORS.PROCESS}" stroke="white" stroke-width="1.5"/>
        <path d="M16 18L18 16" stroke="white" stroke-width="1" stroke-linecap="round"/>
      </svg>
    `,
    // 保存数据分析
    save_data_analysis: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="2" width="16" height="20" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <rect x="6" y="12" width="2" height="6" fill="#1890ff"/>
        <rect x="9" y="10" width="2" height="8" fill="#52c41a"/>
        <rect x="12" y="8" width="2" height="10" fill="#fa8c16"/>
        <rect x="15" y="14" width="2" height="4" fill="#f5222d"/>
        <path d="M8 4h8" stroke="currentColor" stroke-width="1"/>
        <path d="M8 6h6" stroke="currentColor" stroke-width="1"/>
        <path d="M14 18l2 2 4-4" stroke="#52c41a" stroke-width="2"/>
      </svg>
    `,

    // 保存网格
    save_grid: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="2" width="16" height="20" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M4 8h16" stroke="currentColor" stroke-width="1"/>
        <path d="M4 12h16" stroke="currentColor" stroke-width="1"/>
        <path d="M4 16h16" stroke="currentColor" stroke-width="1"/>
        <path d="M8 2v20" stroke="currentColor" stroke-width="1"/>
        <path d="M12 2v20" stroke="currentColor" stroke-width="1"/>
        <path d="M16 2v20" stroke="currentColor" stroke-width="1"/>
        <circle cx="6" cy="6" r="1" fill="#52c41a"/>
        <circle cx="10" cy="6" r="1" fill="#52c41a"/>
        <circle cx="14" cy="6" r="1" fill="#52c41a"/>
        <circle cx="18" cy="6" r="1" fill="#52c41a"/>
        <path d="M14 18l2 2 4-4" stroke="#52c41a" stroke-width="2"/>
      </svg>
    `,

    // 保存文本
    save_text: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="2" width="16" height="20" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M8 6h8" stroke="currentColor" stroke-width="1"/>
        <path d="M8 9h6" stroke="currentColor" stroke-width="1"/>
        <path d="M8 12h8" stroke="currentColor" stroke-width="1"/>
        <path d="M8 15h5" stroke="currentColor" stroke-width="1"/>
        <path d="M14 18l2 2 4-4" stroke="#52c41a" stroke-width="2"/>
      </svg>
    `,

  },

  // ==================== 评估节点图标 ====================
  EVALUATION: {
    // 模型评估
    model_evaluation: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M7 7l10 10" stroke="#52c41a" stroke-width="2"/>
        <circle cx="7" cy="7" r="1.5" fill="#52c41a"/>
        <circle cx="12" cy="12" r="1.5" fill="#52c41a"/>
        <circle cx="17" cy="17" r="1.5" fill="#52c41a"/>
        <circle cx="9" cy="15" r="1" fill="#f5222d"/>
        <circle cx="15" cy="9" r="1" fill="#f5222d"/>
        <text x="10" y="18" text-anchor="middle" font-size="4" fill="currentColor">EVAL</text>
      </svg>
    `,

    // 交叉验证
    cross_validation: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M12 2v20" stroke="currentColor" stroke-width="1"/>
        <path d="M2 12h20" stroke="currentColor" stroke-width="1"/>
        <path d="M5.5 5.5l13 13" stroke="currentColor" stroke-width="1"/>
        <path d="M18.5 5.5l-13 13" stroke="currentColor" stroke-width="1"/>
        <circle cx="7" cy="7" r="1.5" fill="#52c41a"/>
        <circle cx="17" cy="7" r="1.5" fill="#1890ff"/>
        <circle cx="7" cy="17" r="1.5" fill="#fa8c16"/>
        <circle cx="17" cy="17" r="1.5" fill="#722ed1"/>
        <circle cx="12" cy="12" r="2" fill="#f5222d"/>
      </svg>
    `
  }
};

// ==================== 节点类型到SVG图标的映射 ====================
export const NODE_TYPE_TO_SVG_ICON = {
  // 数据导入
  "csv_import": SVG_ICON_LIBRARY.DATA_IMPORT.csv_import,
  "excel_import": SVG_ICON_LIBRARY.DATA_IMPORT.excel_import,
  "api_import": SVG_ICON_LIBRARY.DATA_IMPORT.api_import,
  "db_import": SVG_ICON_LIBRARY.DATA_IMPORT.db_import,

  // 数据处理
  "data_completion": SVG_ICON_LIBRARY.DATA_PROCESS.data_completion,
  "xy_split": SVG_ICON_LIBRARY.DATA_PROCESS.xy_split,
  "data_cleaning": SVG_ICON_LIBRARY.DATA_PROCESS.data_cleaning,
  "train_test_split": SVG_ICON_LIBRARY.DATA_PROCESS.train_test_split,
  "data_normalization": SVG_ICON_LIBRARY.DATA_PROCESS.data_normalization,
  "apply_scaler": SVG_ICON_LIBRARY.DATA_PROCESS.apply_scaler,
  "feature_importance": SVG_ICON_LIBRARY.DATA_PROCESS.feature_importance,
  "time_series_engineering": SVG_ICON_LIBRARY.DATA_PROCESS.time_series_engineering,
  "data_cut": SVG_ICON_LIBRARY.DATA_PROCESS.data_cut,
  "add_derive_columns": SVG_ICON_LIBRARY.DATA_PROCESS.add_derive_columns,

  // 机器学习模型
  "pca": SVG_ICON_LIBRARY.MODEL.pca,
  "pls": SVG_ICON_LIBRARY.MODEL.pls,
  "decision_tree": SVG_ICON_LIBRARY.MODEL.decision_tree,
  "random_forest": SVG_ICON_LIBRARY.MODEL.random_forest,
  "sarima": SVG_ICON_LIBRARY.MODEL.sarima,
  "xgboost": SVG_ICON_LIBRARY.MODEL.xgboost,
  "lightgbm": SVG_ICON_LIBRARY.MODEL.lightgbm,
  "ridge_regression": SVG_ICON_LIBRARY.MODEL.ridge_regression,
  "svm": SVG_ICON_LIBRARY.MODEL.svm,

  // 深度学习模型节点图标映射
  "bp_neural_network": SVG_ICON_LIBRARY.DEEP_LEARNING.bp_neural_network,
  "lstm_neural_network": SVG_ICON_LIBRARY.DEEP_LEARNING.lstm_neural_network,

  // 优化算法节点图标映射
  "grid_search": SVG_ICON_LIBRARY.OPTIMIZATION.grid_search,
  "bayesian_optimization": SVG_ICON_LIBRARY.OPTIMIZATION.bayesian_optimization,
  "genetic_algorithm": SVG_ICON_LIBRARY.OPTIMIZATION.genetic_algorithm,
  "pso": SVG_ICON_LIBRARY.OPTIMIZATION.pso,
  "differential_evolution": SVG_ICON_LIBRARY.OPTIMIZATION.differential_evolution,
  "simulated_annealing": SVG_ICON_LIBRARY.OPTIMIZATION.simulated_annealing,
  "slsqp": SVG_ICON_LIBRARY.OPTIMIZATION.slsqp,
  "gwo": SVG_ICON_LIBRARY.OPTIMIZATION.gwo,
  "woa": SVG_ICON_LIBRARY.OPTIMIZATION.woa,
  "hho": SVG_ICON_LIBRARY.OPTIMIZATION.hho,

  // 可视化节点
  "data_analysis": SVG_ICON_LIBRARY.VISUALIZATION.data_analysis,
  "trend_chart": SVG_ICON_LIBRARY.VISUALIZATION.trend_chart,
  "switch_chart": SVG_ICON_LIBRARY.VISUALIZATION.switch_chart,
  "relationship_heatmap": SVG_ICON_LIBRARY.VISUALIZATION.relationship_heatmap,
  "table_view": SVG_ICON_LIBRARY.VISUALIZATION.table_view,
  "feature_importance_score": SVG_ICON_LIBRARY.VISUALIZATION.feature_importance,
  "factor_trend_line": SVG_ICON_LIBRARY.VISUALIZATION.factor_trend_line,
  "factor_distribution": SVG_ICON_LIBRARY.VISUALIZATION.factor_distribution,
  "prediction_line_comparison": SVG_ICON_LIBRARY.VISUALIZATION.prediction_line_comparison,
  "prediction_scatter_cross": SVG_ICON_LIBRARY.VISUALIZATION.prediction_scatter_cross,
  "loss_curve": SVG_ICON_LIBRARY.VISUALIZATION.loss_curve,
  "roc_curve": SVG_ICON_LIBRARY.VISUALIZATION.roc_curve,
  // 预测
  "predict_data": SVG_ICON_LIBRARY.PREDICTION.predict_data,

  // 加载
  "load_model": SVG_ICON_LIBRARY.LOADING.load_model,
  "load_data": SVG_ICON_LIBRARY.LOADING.load_data,
  "load_scaler": SVG_ICON_LIBRARY.LOADING.load_scaler,

  // 保存
  "save_model": SVG_ICON_LIBRARY.SAVING.save_model,
  "save_scaler": SVG_ICON_LIBRARY.SAVING.save_scaler,
  "save_data_analysis": SVG_ICON_LIBRARY.SAVING.save_data_analysis,
  "save_grid": SVG_ICON_LIBRARY.SAVING.save_grid,
  "save_text": SVG_ICON_LIBRARY.SAVING.save_text,
  // "save_data_line": SVG_ICON_LIBRARY.SAVING.save_data_line,

  // 评估
  "model_evaluation": SVG_ICON_LIBRARY.EVALUATION.model_evaluation,
  "cross_validation": SVG_ICON_LIBRARY.EVALUATION.cross_validation
};

// ==================== 工具函数 ====================

/**
 * 根据节点类型获取对应的SVG图标
 * @param {string} nodeType - 节点类型
 * @returns {string} 对应的SVG图标字符串
 */
export function getSvgIconByNodeType(nodeType) {
  return NODE_TYPE_TO_SVG_ICON[nodeType] || SVG_ICON_LIBRARY.DATA_IMPORT.csv_import; // 默认图标
}

/**
 * 获取所有可用的SVG图标
 * @returns {Object} 所有SVG图标的对象
 */
export function getAllSvgIcons() {
  return SVG_ICON_LIBRARY;
}

/**
 * 根据分类获取SVG图标
 * @param {string} category - 分类名称
 * @returns {Object} 该分类下的所有SVG图标
 */
export function getSvgIconsByCategory(category) {
  const categoryMap = {
    "data_import": SVG_ICON_LIBRARY.DATA_IMPORT,
    "data_process": SVG_ICON_LIBRARY.DATA_PROCESS,
    "model": SVG_ICON_LIBRARY.MODEL,
    "deep_learning": SVG_ICON_LIBRARY.DEEP_LEARNING,
    "optimization": SVG_ICON_LIBRARY.OPTIMIZATION,
    "visualization": SVG_ICON_LIBRARY.VISUALIZATION,
    "prediction": SVG_ICON_LIBRARY.PREDICTION,
    "loading": SVG_ICON_LIBRARY.LOADING,
    "saving": SVG_ICON_LIBRARY.SAVING,
    "evaluation": SVG_ICON_LIBRARY.EVALUATION
  };

  return categoryMap[category] || {};
}

/**
 * 创建SVG图标组件
 * @param {string} svgString - SVG字符串
 * @param {Object} props - 组件属性
 * @returns {string} Vue组件模板字符串
 */
export function createSvgIconComponent(svgString, props = {}) {
  const { size = 24, color = 'currentColor', className = '' } = props;

  return svgString
    .replace(/viewBox="[^"]*"/, `viewBox="0 0 24 24"`)
    .replace(/width="[^"]*"/, `width="${size}"`)
    .replace(/height="[^"]*"/, `height="${size}"`)
    .replace(/class="[^"]*"/, `class="${className}"`)
    .replace(/currentColor/g, color);
}

/**
 * 搜索SVG图标
 * @param {string} keyword - 搜索关键词
 * @returns {Array} 匹配的图标数组
 */
export function searchSvgIcons(keyword) {
  const results = [];

  Object.entries(SVG_ICON_LIBRARY).forEach(([categoryName, categoryIcons]) => {
    Object.entries(categoryIcons).forEach(([iconName, iconSvg]) => {
      if (iconName.toLowerCase().includes(keyword.toLowerCase()) ||
        categoryName.toLowerCase().includes(keyword.toLowerCase())) {
        results.push({
          name: iconName,
          category: categoryName,
          svg: iconSvg
        });
      }
    });
  });

  return results;
}

// 默认导出
export default SVG_ICON_LIBRARY;