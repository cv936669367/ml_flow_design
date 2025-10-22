<template>
  <div class="excel-select-container">
    <!-- 主输入区域 -->
    <div class="input-container">
      <el-input-number v-model="inputValue" :placeholder="placeholder" :min="min"
        :max="selectionType === 'column' ? 16384 : 1048576" @change="handleInputChange" style="width: 200px;" />
      <el-button type="primary" @click="openDialog" :disabled="!hasExcelFile" style="margin-left: 8px;">
        选择{{ selectionType === 'column' ? '列' : '行' }}
      </el-button>
    </div>

    <!-- 对话框 -->
    <el-dialog v-model="dialogVisible" :title="`选择Excel${selectionType === 'column' ? '列' : '行'}`" width="90%"
      :before-close="handleClose" destroy-on-close>
      <div class="dialog-content">
        <!-- 选择模式说明 -->
        <div class="selection-mode-info">
          <el-alert :title="`当前选择模式: ${selectionType === 'column' ? '列选择' : '行选择'}`" type="info" :closable="false"
            show-icon />
        </div>


        <!-- 选择信息显示 -->
        <div class="selection-info" v-if="selectedRange">
          <el-tag type="success">已选择: {{ selectedRange }}</el-tag>
          <el-tag type="warning" style="margin-left: 8px;">
            {{ selectionType === 'column' ? '列' : '行' }}号: {{ selectedNumber }}
          </el-tag>
        </div>

        <!-- SpreadJS容器 -->
        <div ref="spreadContainer" class="spread-container" v-loading="loading" element-loading-text="加载Excel数据中...">
        </div>
      </div>

      <!-- 对话框底部按钮 -->
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="handleClose">取消</el-button>
          <el-button type="primary" @click="handleConfirm" :disabled="!selectedRange">
            确定选择
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, nextTick, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import * as XLSX from 'xlsx'

// 导入SpreadJS
import * as GC from '@grapecity/spread-sheets'
import '@grapecity/spread-sheets/styles/gc.spread.sheets.excel2013white.css'
import * as ExcelIO from '@grapecity/spread-excelio'

// Props
const props = defineProps({
  modelValue: {
    type: Number,
    default: null
  },
  excelConfig: {
    type: Object,
    default: () => ({})
  },
  min: {
    type: Number,
  },
  selectionType: {
    type: String,
    default: 'row', // 'row' 或 'column'
    validator: value => ['row', 'column'].includes(value)
  }
})

// Emits
const emit = defineEmits(['update:modelValue', 'selection-confirmed'])

// 响应式数据
const dialogVisible = ref(false)
const loading = ref(false)
const spreadContainer = ref(null)
const inputValue = ref(props.modelValue)
const selectedNumber = ref(null)

// Excel数据
const sheetNames = ref([])
const selectedSheet = ref('')

// 选择相关
const selectedRange = ref('')
const selectedRows = ref([])
const selectedCols = ref([])

// 选择相关状态

// SpreadJS实例
let spreadInstance = null

// 文件缓存
const fileCache = new Map()

// 计算属性
const placeholder = computed(() => {
  return `请输入${props.selectionType === 'column' ? '列' : '行'}号`
})

const hasExcelFile = computed(() => {
  return props.excelConfig &&
    props.excelConfig.bucket &&
    props.excelConfig.object_name &&
    props.excelConfig.file_name
})

// 监听器
watch(() => props.modelValue, (newValue) => {
  inputValue.value = newValue
}, { immediate: true })

watch(() => props.excelConfig, (newConfig) => {
  if (newConfig && hasExcelFile.value) {
    console.log('Excel配置已更新:', newConfig)
  }
}, { deep: true, immediate: true })

// 处理数字输入框变化
const handleInputChange = (value) => {
  inputValue.value = value
  selectedNumber.value = value
  emit('update:modelValue', value)

  const range = props.selectionType === 'column'
    ? `${getColumnName(value)}:${getColumnName(value)}`
    : `${value}:${value}`

  emit('selection-confirmed', {
    type: props.selectionType,
    number: value,
    range: range
  })
}

// 将列号转换为Excel列名
const getColumnName = (colNumber) => {
  let result = ''
  while (colNumber > 0) {
    colNumber--
    result = String.fromCharCode(65 + (colNumber % 26)) + result
    colNumber = Math.floor(colNumber / 26)
  }
  return result
}

// 打开对话框
const openDialog = async () => {
  if (!hasExcelFile.value) {
    ElMessage.warning('请先配置Excel文件信息')
    return
  }
  dialogVisible.value = true

  // 恢复之前的选中状态
  if (props.modelValue) {
    selectedNumber.value = props.modelValue
    inputValue.value = props.modelValue

    // 设置选中范围显示
    const range = props.selectionType === 'column'
      ? `${getColumnName(props.modelValue)}:${getColumnName(props.modelValue)}`
      : `${props.modelValue}:${props.modelValue}`
    selectedRange.value = range

    console.log(`🔄 恢复之前的选中状态: ${props.selectionType} ${props.modelValue}, 范围: ${range}`)
  }

  await nextTick()
  await loadExcelFromConfig()
}

// 从配置加载Excel数据
const loadExcelFromConfig = async () => {
  try {
    loading.value = true

    console.log('🔍 开始从MinIO加载Excel文件:', props.excelConfig)

    // 检查是否有object_name
    if (!props.excelConfig?.object_name) {
      console.warn('⚠️ 没有提供object_name，使用模拟数据')
      await createMockExcelData()
      return
    }

    // 从MinIO加载真实Excel文件
    const univerData = await loadFromMinIO()

    // 使用加载的数据初始化SpreadJS
    await initSpreadJSWithData(univerData)

  } catch (error) {
    console.error('❌ 加载Excel数据失败:', error)
    ElMessage.error(`加载Excel数据失败: ${error.message}`)
    // 失败时使用模拟数据作为后备
    await createMockExcelData()
  } finally {
    loading.value = false
  }
}

// 从MinIO加载Excel文件（优化版本）
const loadFromMinIO = async () => {
  const cacheKey = props.excelConfig.object_name
  console.log('🔍 开始从MinIO加载Excel文件:', props.excelConfig.object_name)

  // 检查缓存
  if (fileCache.has(cacheKey)) {
    console.log('✅ 使用缓存的Excel数据')
    return fileCache.get(cacheKey)
  }

  const downloadUrlApi = `/api/file-storage/download`
  console.log('📡 请求下载URL:', downloadUrlApi)

  try {
    // 获取预签名下载URL
    const urlResponse = await fetch(downloadUrlApi, {
      method: 'POST',
      body: JSON.stringify({
        bucket: props.excelConfig.bucket,
        object_name: props.excelConfig.object_name
      }),
      headers: {
        'Content-Type': 'application/json'
      }
    })

    console.log('📡 下载URL响应状态:', urlResponse.status)

    if (!urlResponse.ok) {
      throw new Error(`获取下载URL失败: ${urlResponse.status} ${urlResponse.statusText}`)
    }

    const urlData = await urlResponse.json()
    console.log('📡 下载URL响应数据:', urlData)

    if (!urlData.success) {
      throw new Error(`获取下载URL失败: ${urlData.message || '未知错误'}`)
    }

    // 使用预签名URL下载文件
    console.log('📥 开始下载文件:', urlData.data.downloadUrl)
    const fileResponse = await fetch(urlData.data.downloadUrl, {
      method: 'GET',
      headers: {
        'Accept': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,application/vnd.ms-excel,*/*'
      }
    })

    console.log('📥 文件下载响应状态:', fileResponse.status)

    if (!fileResponse.ok) {
      throw new Error(`下载文件失败: ${fileResponse.status} ${fileResponse.statusText}`)
    }

    const arrayBuffer = await fileResponse.arrayBuffer()
    console.log('📥 文件下载完成，大小:', arrayBuffer.byteLength, 'bytes')

    // 验证文件大小
    if (arrayBuffer.byteLength === 0) {
      throw new Error('下载的文件为空')
    }

    // 解析Excel文件
    console.log('📊 开始解析Excel文件...')
    const xlsxWorkbook = XLSX.read(arrayBuffer, {
      type: 'array',
      cellDates: true,
      cellNF: false,
      cellText: false
    })

    console.log('📊 Excel工作簿解析完成，工作表数量:', xlsxWorkbook.SheetNames?.length)
    console.log('📊 工作表名称:', xlsxWorkbook.SheetNames)

    if (!xlsxWorkbook.SheetNames || xlsxWorkbook.SheetNames.length === 0) {
      throw new Error('Excel文件中没有找到工作表')
    }

    // 获取第一个工作表
    const sheetName = xlsxWorkbook.SheetNames[0]
    const xlsxWorksheet = xlsxWorkbook.Sheets[sheetName]
    console.log('📊 选择工作表:', sheetName)
    console.log('📊 工作表范围:', xlsxWorksheet['!ref'])

    if (!xlsxWorksheet) {
      throw new Error(`无法读取工作表: ${sheetName}`)
    }

    // 转换为SpreadJS格式
    console.log('🔄 开始转换为SpreadJS格式...')
    const spreadData = convertXLSXToSpreadJSFormat(xlsxWorkbook)
    console.log('🔄 SpreadJS格式转换完成:', spreadData)

    // 缓存数据
    if (fileCache.size >= 10) { // MAX_CACHE_SIZE
      // 删除最旧的缓存项
      const firstKey = fileCache.keys().next().value
      fileCache.delete(firstKey)
    }
    fileCache.set(cacheKey, spreadData)
    console.log('💾 数据已缓存')

    return spreadData

  } catch (error) {
    console.error('❌ 从MinIO加载Excel文件失败:', error)
    throw new Error(`加载Excel文件失败: ${error.message}`)
  }
}

// 转换XLSX格式到SpreadJS格式
const convertXLSXToSpreadJSFormat = (xlsxWorkbook) => {
  const spreadData = {
    sheets: {}
  }

  xlsxWorkbook.SheetNames.forEach(sheetName => {
    const xlsxWorksheet = xlsxWorkbook.Sheets[sheetName]
    const sheetData = XLSX.utils.sheet_to_json(xlsxWorksheet, {
      header: 1,
      defval: '',
      raw: false
    })

    spreadData.sheets[sheetName] = {
      name: sheetName,
      data: sheetData,
      rowCount: sheetData.length,
      columnCount: sheetData.length > 0 ? Math.max(...sheetData.map(row => row.length)) : 0
    }
  })

  return spreadData
}

// 使用加载的数据初始化SpreadJS
const initSpreadJSWithData = async (spreadData) => {
  try {
    // 设置工作表名称
    sheetNames.value = Object.keys(spreadData.sheets)
    selectedSheet.value = sheetNames.value[0]

    // 初始化SpreadJS并等待完成
    await initSpreadJS()

    // 确保SpreadJS实例已创建
    if (!spreadInstance) {
      throw new Error('SpreadJS实例创建失败')
    }

    // 加载数据到当前工作表
    const worksheet = spreadInstance.getActiveSheet()
    if (!worksheet) {
      throw new Error('无法获取活动工作表')
    }

    const currentSheetData = spreadData.sheets[selectedSheet.value]

    if (currentSheetData && currentSheetData.data) {
      // 设置工作表数据
      worksheet.setArray(0, 0, currentSheetData.data)

      // 设置工作表大小
      worksheet.setRowCount(Math.max(currentSheetData.rowCount, 100))
      worksheet.setColumnCount(Math.max(currentSheetData.columnCount, 26))
    }

    console.log('✅ SpreadJS数据加载完成')
  } catch (error) {
    console.error('❌ 初始化SpreadJS数据失败:', error)
    throw error
  }
}

// 创建模拟Excel数据用于演示
const createMockExcelData = async () => {
  try {
    sheetNames.value = [props.excelConfig.sheet_name || 'Sheet1']
    selectedSheet.value = sheetNames.value[0]

    // 等待SpreadJS初始化完成
    await initSpreadJS()

    // 确保SpreadJS实例已创建
    if (!spreadInstance) {
      throw new Error('SpreadJS实例创建失败')
    }

    // 创建模拟数据
    const worksheet = spreadInstance.getActiveSheet()
    if (!worksheet) {
      throw new Error('无法获取活动工作表')
    }

    const mockData = []

    // 生成10行10列的模拟数据
    for (let row = 0; row < 10; row++) {
      const rowData = []
      for (let col = 0; col < 10; col++) {
        if (row === 0) {
          rowData.push(`列${col + 1}`)
        } else {
          rowData.push(`数据${row}-${col + 1}`)
        }
      }
      mockData.push(rowData)
    }

    worksheet.setArray(0, 0, mockData)
    worksheet.autoFitColumn(0, 10)

    console.log('✅ 模拟Excel数据创建完成')
  } catch (error) {
    console.error('❌ 创建模拟Excel数据失败:', error)
    throw error
  }
}


// 初始化SpreadJS
const initSpreadJS = async (workbookData) => {
  try {
    await nextTick()

    if (!spreadContainer.value) {
      console.error('SpreadJS容器未找到')
      return
    }

    // 清理之前的实例
    if (spreadInstance) {
      spreadInstance.destroy()
      spreadInstance = null
    }

    // 清空容器
    spreadContainer.value.innerHTML = ''

    // 创建SpreadJS实例
    spreadInstance = new GC.Spread.Sheets.Workbook(spreadContainer.value, {
      sheetCount: workbookData ? 0 : 1, // 如果没有工作簿数据，创建一个默认工作表
      allowUserResize: true,
      allowUserZoom: true,
      allowContextMenu: false,
      allowUserEditFormula: false,
      allowUserDragDrop: false,
      allowUserDragFill: false,
      newTabVisible: false,
      tabStripVisible: sheetNames.value.length > 1,
      showVerticalScrollbar: true,
      showHorizontalScrollbar: true
    })

    // 如果有工作簿数据，加载它
    if (workbookData) {
      if (typeof workbookData.toJSON === 'function') {
        spreadInstance.fromJSON(workbookData.toJSON())
      } else {
        spreadInstance.fromJSON(workbookData)
      }
    } else {
      // 如果没有工作簿数据，确保有一个活动工作表
      const sheet = spreadInstance.getActiveSheet()
      if (sheet) {
        sheet.name('Sheet1') // 设置默认工作表名称
      }
    }

    // 设置为只读模式
    const activeSheet = spreadInstance.getActiveSheet()
    if (activeSheet) {
      activeSheet.options.isProtected = true
      activeSheet.options.protectionOptions = {
        allowSelectLockedCells: true,
        allowSelectUnlockedCells: true,
        allowSort: false,
        allowFilter: false,
        allowEditObjects: false,
        allowResizeRows: false,
        allowResizeColumns: false
      }
    }

    // 绑定选择事件
    spreadInstance.bind(GC.Spread.Sheets.Events.SelectionChanged, handleSelectionChange)

    // 恢复之前的选中状态
    if (props.modelValue && selectedRange.value) {
      restorePreviousSelection(activeSheet)
    }

    console.log('✅ SpreadJS初始化成功')

  } catch (error) {
    console.error('❌ 初始化SpreadJS失败:', error)
    ElMessage.error('初始化表格失败: ' + error.message)
  }
}

// 处理选择变化
const handleSelectionChange = (sender, args) => {
  try {
    const sheet = spreadInstance.getActiveSheet()
    if (!sheet) return

    const selections = sheet.getSelections()

    if (selections && selections.length > 0) {
      const selection = selections[0]
      const { row, col, rowCount, colCount } = selection

      // 使用更安全的方法构建单元格地址
      const getColumnName = (colIndex) => {
        let result = ''
        while (colIndex >= 0) {
          result = String.fromCharCode(65 + (colIndex % 26)) + result
          colIndex = Math.floor(colIndex / 26) - 1
        }
        return result
      }

      const startCellAddress = `${getColumnName(col)}${row + 1}`
      const endCellAddress = `${getColumnName(col + colCount - 1)}${row + rowCount + 1}`

      if (rowCount === 1 && colCount === 1) {
        selectedRange.value = startCellAddress
      } else {
        selectedRange.value = `${startCellAddress}:${endCellAddress}`
      }

      // 更新选择的行列
      selectedRows.value = Array.from({ length: rowCount }, (_, i) => row + i + 1)
      selectedCols.value = Array.from({ length: colCount }, (_, i) => {
        return getColumnName(col + i)
      })

      // 根据选择类型更新对应的数字
      if (props.selectionType === 'row') {
        selectedNumber.value = row + 1
      } else if (props.selectionType === 'column') {
        selectedNumber.value = col + 1
      }

      console.log('📍 选择范围:', selectedRange.value)
    }
  } catch (error) {
    console.error('处理选择变化失败:', error)
    // 设置默认值避免显示错误
    selectedRange.value = 'A1'
    selectedRows.value = [1]
    selectedCols.value = ['A']
  }
}


// 恢复之前的选中状态
const restorePreviousSelection = (sheet) => {
  try {
    if (!props.modelValue) return

    const number = props.modelValue
    let row, col, rowCount, colCount

    if (props.selectionType === 'column') {
      // 列选择
      row = 0
      col = number - 1 // 列号从1开始，索引从0开始
      rowCount = sheet.getRowCount()
      colCount = 1

      // 设置SpreadJS的选择
      sheet.setSelection(row, col, rowCount, colCount)

    } else {
      // 行选择
      row = number - 1 // 行号从1开始，索引从0开始
      col = 0
      rowCount = 1
      colCount = sheet.getColumnCount()

      // 设置SpreadJS的选择
      sheet.setSelection(row, col, rowCount, colCount)
    }

    console.log(`🎯 恢复选中状态: ${props.selectionType} ${number}, 位置: (${row}, ${col}), 大小: (${rowCount}, ${colCount})`)

  } catch (error) {
    console.error('恢复选中状态失败:', error)
  }
}




// 确认选择
const handleConfirm = () => {
  if (!selectedRange.value && !selectedNumber.value) {
    ElMessage.warning(`请先选择${props.selectionType === 'column' ? '列' : '行'}范围`)
    return
  }

  const selectionData = {
    type: props.selectionType,
    number: selectedNumber.value,
    range: selectedRange.value,
    rows: selectedRows.value,
    cols: selectedCols.value,
    sheet: selectedSheet.value,
    file: props.excelConfig?.file_name || 'unknown'
  }

  // 更新输入框的值
  inputValue.value = selectedNumber.value
  emit('update:modelValue', selectedNumber.value)
  emit('selection-confirmed', selectionData)
  handleClose()

  ElMessage.success(`已选择${props.selectionType === 'column' ? '列' : '行'}: ${selectedNumber.value}`)
}

// 关闭对话框
const handleClose = () => {

  dialogVisible.value = false
  cleanupSpreadJS()

  // 清空选择状态和高亮记录
  selectedRange.value = ''
  selectedRows.value = []
  selectedCols.value = []
}

// 清理SpreadJS资源
const cleanupSpreadJS = () => {
  try {
    if (spreadInstance) {
      spreadInstance.destroy()
      spreadInstance = null
    }

    // 清理容器
    if (spreadContainer.value) {
      spreadContainer.value.innerHTML = ''
    }

  } catch (error) {
    console.error('清理SpreadJS资源失败:', error)
  }
}

// 组件卸载时清理
onUnmounted(() => {
  cleanupSpreadJS()
})

// 暴露方法
defineExpose({
  openDialog
})
</script>

<style scoped>
.excel-select-container {
  width: 100%;
}

.input-container {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
}

.dialog-content {
  height: 70vh;
  display: flex;
  flex-direction: column;
}

.selection-mode-info {
  margin-bottom: 10px;
}

.sheet-selector {
  margin-bottom: 10px;
}

.selection-info {
  margin-bottom: 10px;
}

.spread-container {
  flex: 1;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  overflow: hidden;
  position: relative;
  z-index: 1;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
  position: relative;
  z-index: 10;
  padding: 10px 0;
}

/* SpreadJS样式覆盖 */
:deep(.gc-spread-sheet) {
  font-family: inherit;
  position: relative !important;
  z-index: 1 !important;
}

:deep(.gc-spread-sheet .gc-header-container) {
  background-color: #f5f7fa;
}

/* 确保SpreadJS的弹出菜单不会覆盖对话框控件 */
:deep(.gc-spread-sheet .gc-popup) {
  z-index: 2000 !important;
}

/* 确保对话框内容有正确的层级 */
.dialog-content {
  position: relative;
  z-index: 1;
}

.selection-mode-info,
.sheet-selector,
.selection-info {
  position: relative;
  z-index: 5;
  background-color: white;
}

:deep(.gc-spread-sheet .gc-cell-editor) {
  font-family: inherit;
}

/* 选中行/列的高亮样式 */
:deep(.gc-spread-sheet .gc-row-header.gc-selected) {
  background-color: #409eff !important;
  color: white !important;
}

:deep(.gc-spread-sheet .gc-column-header.gc-selected) {
  background-color: #409eff !important;
  color: white !important;
}
</style>