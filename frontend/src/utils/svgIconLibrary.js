/*
 * @Author: AI Assistant
 * @Date: 2025-01-21
 * @Description: SVG图标库 - 基于nodeTypes.js中所有节点类型的SVG图标集合
 * @FilePath: /ai_flow_design/frontend/src/utils/svgIconLibrary.js
 */

// SVG图标库 - 包含所有节点类型的SVG图标
export const SVG_ICON_LIBRARY = {
  // ==================== 数据导入节点图标 ====================
  DATA_IMPORT: {
    // CSV导入
    csv_import: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 本子外框 -->
        <rect x="4" y="3" width="16" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <!-- 本子装订线 -->
        <line x1="4" y1="7" x2="20" y2="7" stroke="currentColor" stroke-width="1" opacity="0.3"/>
        <!-- 字母C -->
        <text x="12" y="16" font-family="Arial, sans-serif" font-size="10" font-weight="bold" text-anchor="middle" fill="#1890ff">C</text>
        <!-- 导入箭头 -->
        <path d="M8 9l2 2-2 2" stroke="#52c41a" stroke-width="2" fill="none"/>
      </svg>
    `,

    // Excel导入
    excel_import: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 本子外框 -->
        <rect x="4" y="3" width="16" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <!-- 本子装订线 -->
        <line x1="4" y1="7" x2="20" y2="7" stroke="currentColor" stroke-width="1" opacity="0.3"/>
        <!-- 字母E -->
        <text x="12" y="16" font-family="Arial, sans-serif" font-size="10" font-weight="bold" text-anchor="middle" fill="#52c41a">E</text>
        <!-- 导入箭头 -->
        <path d="M8 9l2 2-2 2" stroke="#fa8c16" stroke-width="2" fill="none"/>
      </svg>
    `,

    // API导入
    api_import: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M8 12h8" stroke="currentColor" stroke-width="2"/>
        <path d="M12 8v8" stroke="currentColor" stroke-width="2"/>
        <path d="M16 8l-8 8" stroke="currentColor" stroke-width="1.5"/>
        <path d="M8 8l8 8" stroke="currentColor" stroke-width="1.5"/>
        <circle cx="12" cy="12" r="3" fill="currentColor" opacity="0.3"/>
        <path d="M2 12h4" stroke="currentColor" stroke-width="2"/>
        <path d="M18 12h4" stroke="currentColor" stroke-width="2"/>
      </svg>
    `,

    // 数据库导入
    db_import: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <ellipse cx="12" cy="5" rx="9" ry="3" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M3 5v14c0 1.66 4.03 3 9 3s9-1.34 9-3V5" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M3 12c0 1.66 4.03 3 9 3s9-1.34 9-3" stroke="currentColor" stroke-width="2"/>
        <circle cx="8" cy="5" r="1" fill="currentColor"/>
        <circle cx="12" cy="5" r="1" fill="currentColor"/>
        <circle cx="16" cy="5" r="1" fill="currentColor"/>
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
        <rect x="3" y="3" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M6 12l3-6 3 3 3-3 3 6" stroke="#fa8c16" stroke-width="2" fill="none"/>
        <circle cx="6" cy="12" r="1.5" fill="#fa8c16"/>
        <circle cx="9" cy="6" r="1.5" fill="#fa8c16"/>
        <circle cx="12" cy="9" r="1.5" fill="#fa8c16"/>
        <circle cx="15" cy="6" r="1.5" fill="#fa8c16"/>
        <circle cx="18" cy="12" r="1.5" fill="#fa8c16"/>
        <circle cx="12" cy="18" r="2" fill="#52c41a"/>
        <path d="M11 18l1 1 2-2" stroke="white" stroke-width="1.5"/>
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
    `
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
        <!-- 输入层 -->
        <circle cx="5" cy="10" r="1.8" stroke="#40a9ff" stroke-width="2" fill="#40a9ff" opacity="0.6"/>
        <circle cx="5" cy="14" r="1.8" stroke="#40a9ff" stroke-width="2" fill="#40a9ff" opacity="0.6"/>
        
        <!-- 隐藏层 -->
        <circle cx="12" cy="8" r="1.8" stroke="#73d13d" stroke-width="2" fill="#73d13d" opacity="0.6"/>
        <circle cx="12" cy="12" r="1.8" stroke="#73d13d" stroke-width="2" fill="#73d13d" opacity="0.6"/>
        <circle cx="12" cy="16" r="1.8" stroke="#73d13d" stroke-width="2" fill="#73d13d" opacity="0.6"/>
        
        <!-- 输出层 -->
        <circle cx="19" cy="12" r="1.8" stroke="#ffb347" stroke-width="2" fill="#ffb347" opacity="0.6"/>
        
        <!-- 连接线 -->
        <g stroke="#9254de" stroke-width="1.8" opacity="0.8">
          <!-- 输入层到隐藏层 -->
          <line x1="6.8" y1="10" x2="10.2" y2="8"/>
          <line x1="6.8" y1="10" x2="10.2" y2="12"/>
          <line x1="6.8" y1="14" x2="10.2" y2="12"/>
          <line x1="6.8" y1="14" x2="10.2" y2="16"/>
          
          <!-- 隐藏层到输出层 -->
          <line x1="13.8" y1="8" x2="17.2" y2="12"/>
          <line x1="13.8" y1="12" x2="17.2" y2="12"/>
          <line x1="13.8" y1="16" x2="17.2" y2="12"/>
        </g>
        
        <!-- BP标识 -->
        <text x="12" y="23" text-anchor="middle" font-size="7" font-weight="bold" fill="#9254de">BP</text>
      </svg>
    `,

    // LSTM神经网络
    lstm_neural_network: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <!-- 主要单元框 -->
        <!-- 内部记忆单元（细胞状态） -->
        <rect x="9" y="10" width="6" height="4" rx="1" stroke="#ffffff" stroke-width="2" fill="#40a9ff" opacity="0.8"/>
        <text x="12" y="13" text-anchor="middle" font-size="7" font-weight="bold" fill="#ffffff">C</text>
        
        <!-- 输入箭头 -->
        <path d="M4 12h4" stroke="#40a9ff" stroke-width="2.5"/>
        <path d="M6 10l2 2-2 2" stroke="#40a9ff" stroke-width="2" fill="none"/>
        
        <!-- 输出箭头 -->
        <path d="M16 12h4" stroke="#40a9ff" stroke-width="2.5"/>
        <path d="M18 10l2 2-2 2" stroke="#40a9ff" stroke-width="2" fill="none"/>
        
        <!-- 循环箭头（简化的弧线） -->
        <path d="M12 8 Q12 5 16 5 Q19 5 19 8" stroke="#9254de" stroke-width="2.5" fill="none"/>
        <path d="M17 6l2 2-2 2" stroke="#9254de" stroke-width="2" fill="none"/>
        
        <!-- LSTM标识 -->
        <text x="12" y="22" text-anchor="middle" font-size="7" font-weight="bold" fill="#9254de">LSTM</text>
      </svg>
    `
  },

  // ==================== 加载节点图标 ====================
  LOADING: {
    // 加载模型
    load_model: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="4" width="16" height="16" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M9 12l2 2 4-4" stroke="#52c41a" stroke-width="2"/>
        <path d="M12 2l-2 4h4l-2-4z" fill="#1890ff"/>
        <circle cx="12" cy="12" r="6" stroke="#1890ff" stroke-width="1" fill="none" opacity="0.3"/>
        <text x="12" y="22" text-anchor="middle" font-size="8" fill="currentColor">MODEL</text>
      </svg>
    `,

    // 加载数据
    load_data: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="6" width="16" height="12" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M4 10h16" stroke="currentColor" stroke-width="2"/>
        <path d="M8 10v8" stroke="currentColor" stroke-width="1"/>
        <path d="M12 10v8" stroke="currentColor" stroke-width="1"/>
        <path d="M16 10v8" stroke="currentColor" stroke-width="1"/>
        <path d="M12 2l-2 4h4l-2-4z" fill="#52c41a"/>
        <circle cx="6" cy="8" r="1" fill="#52c41a"/>
        <circle cx="10" cy="8" r="1" fill="#52c41a"/>
        <circle cx="14" cy="8" r="1" fill="#52c41a"/>
        <circle cx="18" cy="8" r="1" fill="#52c41a"/>
      </svg>
    `,

    // 加载标准化器
    load_scaler: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="4" width="16" height="16" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M8 8l8 8" stroke="#1890ff" stroke-width="2"/>
        <path d="M8 16l8-8" stroke="#1890ff" stroke-width="2"/>
        <circle cx="12" cy="12" r="2" fill="#1890ff" opacity="0.3"/>
        <path d="M12 2l-2 4h4l-2-4z" fill="#fa8c16"/>
        <text x="12" y="22" text-anchor="middle" font-size="8" fill="currentColor">SCALER</text>
      </svg>
    `
  },

  // ==================== 保存节点图标 ====================
  SAVING: {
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

    // 保存数据线
    save_data_line: `
      <svg viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="2" width="16" height="20" rx="2" stroke="currentColor" stroke-width="2" fill="none"/>
        <path d="M6 16l2-4 2 2 2-6 2 4 2-2" stroke="#1890ff" stroke-width="2" fill="none"/>
        <circle cx="6" cy="16" r="1" fill="#1890ff"/>
        <circle cx="8" cy="12" r="1" fill="#1890ff"/>
        <circle cx="10" cy="14" r="1" fill="#1890ff"/>
        <circle cx="12" cy="8" r="1" fill="#1890ff"/>
        <circle cx="14" cy="12" r="1" fill="#1890ff"/>
        <circle cx="16" cy="10" r="1" fill="#1890ff"/>
        <path d="M14 18l2 2 4-4" stroke="#52c41a" stroke-width="2"/>
      </svg>
    `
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
  "save_data_analysis": SVG_ICON_LIBRARY.SAVING.save_data_analysis,
  "save_grid": SVG_ICON_LIBRARY.SAVING.save_grid,
  "save_text": SVG_ICON_LIBRARY.SAVING.save_text,
  "save_data_line": SVG_ICON_LIBRARY.SAVING.save_data_line,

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