<template>
  <div class="fx-columns-input">
    <!-- 摘要只读展示 + 编辑按钮 -->
    <el-input type="textarea" :rows="8" v-model="displayText" readonly placeholder="暂无派生列配置" />
    <el-button type="primary" size="small" @click="openEditDialog" style="margin-top: 8px; width: 100%">编辑</el-button>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="dialogVisible" title="编辑派生列" width="900px" :before-close="handleClose">
      <div class="dialog-header">
        <el-button type="success" @click="addColumn">添加列</el-button>
        <el-button type="danger" @click="clearAllColumns">清空全部</el-button>
      </div>

      <div class="columns-list" v-if="editingColumns.length > 0">
        <div v-for="(col, index) in editingColumns" :key="index" class="column-item">
          <div class="column-header">
            <span class="column-index">#{{ index + 1 }}</span>
            <el-button type="danger" size="small" circle @click="removeColumn(index)" class="remove-btn">×</el-button>
          </div>

          <div class="column-content">
            <el-form :model="col" :rules="formRules" ref="rowForm" label-width="120px">
              <el-form-item label="列名 (name):" prop="name" required>
                <el-input v-model="col.name" placeholder="例如: col_ratio" size="small" />
                <div class="name-hint">用于新列的名称，建议使用字母数字下划线</div>
              </el-form-item>

              <el-form-item label="函数 (func):" prop="func" required>
                <!-- 公式编辑器显示区 -->
                <div class="formula-editor" @click="activeColumnIndex = index">
                  <el-input class="formula-textarea" :ref="el => setEditorRef(index, el)" v-model="col.func"
                    @focus="activeColumnIndex = index" style="width: 100%" :rows="3" type="textarea"
                    placeholder="请输入函数，如 x0 + x1" />
                </div>

                <!-- 三栏编辑面板：参数 / 函数 / 说明 -->
                <div class="editor-panels">
                  <!-- 参数列表 -->
                  <div class="panel params">
                    <div class="panel-header">
                      <span>参数列表</span>
                      <div class="panel-actions">
                        <el-button size="small" type="primary" @click="requestParams">获取参数列</el-button>
                      </div>
                    </div>
                    <div class="panel-tip">最好运行之前节点再获取</div>
                    <div class="param-tags">
                      <el-tag v-for="p, idx in paramColumns" :key="p.name" size="small" type="info"
                        style="cursor:pointer" @click="insertParam(index, p.name)">
                        #{{ idx + 1 }}:{{ p.name }}
                        <span class="dtype">{{ p.desc }}</span>
                      </el-tag>
                    </div>
                  </div>

                  <!-- 函数列表 -->
                  <div class="panel funcs">
                    <div class="panel-header">
                      <span>函数列表</span>
                    </div>
                    <div class="func-tags">
                      <el-tag v-for="f in flatFuncList" :key="f.id || f.name" size="small" :type="fTagType"
                        style="cursor: default">
                        <span class="func-name" style="cursor:pointer" @click="insertFunc(index, f)">{{ f.name }}</span>
                        ｜
                        <el-icon class="func-doc-icon" style="cursor:pointer" @click="showFuncDoc(f)">
                          <Search />
                        </el-icon>
                      </el-tag>
                    </div>
                  </div>

                  <!-- 说明 -->
                  <div class="panel desc">
                    <div class="panel-header"><span>说明</span></div>
                    <div class="desc-html" v-html="currentDesc"></div>
                  </div>
                </div>
              </el-form-item>
            </el-form>
          </div>

          <div class="column-preview">
            <el-tag size="small" type="info">{{ getColumnPreview(col) }}</el-tag>
          </div>
        </div>
      </div>

      <div v-if="editingColumns.length === 0" class="empty-state">
        <p>暂无派生列，请点击"添加列"进行编辑</p>
      </div>

      <!-- 示例 -->
      <!-- <div class="function-examples" v-if="showEx">
        <h4>常用派生列示例:</h4>
        <div class="example-tags">
          <el-tag v-for="example in examples" :key="example.name + example.func" size="small" style="cursor: pointer"
            @click="applyExample(example)">{{ example.label }}</el-tag>
        </div>
      </div> -->

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="handleClose">取消</el-button>
          <el-button type="primary" @click="saveColumns">保存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch, computed, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'
import { nodeUtilsApi } from "@/api/nodeUtilsApi"
import { useFlowStore } from "@/stores/flowStore"

// 定义组件名称
defineOptions({
  name: 'AddDeriveColumnsInput'
})

// 定义 props
const props = defineProps({
  modelValue: {
    type: Array,
    default: () => []
  },
  nodeParams: {
    type: Object,
    default: () => ({})
  },
  // 可选：函数列表（不传则使用内置）
  funcListProp: {
    type: Array,
    default: () => []
  }
})

// 定义 emits
const emit = defineEmits(['update:modelValue'])
const flowStore = useFlowStore()

const columns = ref([])
const dialogVisible = ref(false)
const editingColumns = ref([])
const activeColumnIndex = ref(-1)
const currentDesc = ref('')
const paramColumns = ref([])
// 表单验证规则
const formRules = {
  name: [
    { required: true, message: '请输入列名', trigger: 'blur' },
    { min: 1, max: 50, message: '列名长度应在 1 到 50 个字符', trigger: 'blur' }
  ],
  func: [
    { required: true, message: '请输入函数表达式', trigger: 'blur' },
    { min: 1, message: '函数表达式不能为空', trigger: 'blur' }
  ]
}

// 表单引用
const rowForm = ref([])

const displayText = computed(() => {
  if (!columns.value || columns.value.length === 0) return ''
  const result = columns.value.map((c, i) => {
    const name = (c.name || '').trim() || '(未命名)'
    const func = (c.func || '').trim() || '(未设置)'
    return `#${i + 1} ${name} = ${func}`
  }).join('\n')
  return result
})




// 内置函数列表（可被 props 覆盖）
const builtinFuncList = [
  {
    id: '1',
    name: '计算方法',
    children: [
      {
        id: '11', name: 'SUM', type: 'func', dataType: 'number', dataTypeName: '数字', desc: `
            <ul>
              <li class="info">合计公式 SUM(1,2)=3</li>
              <li class="example"><span class="func">SUM(<span class="param">数值</span>,<span class="param">...</span>)</span></li>
            </ul>` },
      {
        id: '12', name: 'MIN', type: 'func', dataType: 'number', dataTypeName: '数字', desc: `
            <ul>
              <li class="info">取最小 MIN(1,2)=1</li>
              <li class="example"><span class="func">MIN(<span class="param">数值</span>,<span class="param">...</span>)</span></li>
            </ul>` },
      {
        id: '13', name: 'MAX', type: 'func', dataType: 'number', dataTypeName: '数字', desc: `
            <ul>
              <li class="info">取最大 MAX(1,2)=2</li>
              <li class="example"><span class="func">MAX(<span class="param">数值</span>,<span class="param">...</span>)</span></li>
            </ul>` },
      {
        id: '14', name: 'ABS', type: 'func', dataType: 'number', dataTypeName: '数字', desc: `
            <ul>
              <li class="info">绝对值 ABS(-3)=3</li>
              <li class="example"><span class="func">ABS(<span class="param">数值</span>)</span></li>
            </ul>` },
      {
        id: '15', name: 'SQRT', type: 'func', dataType: 'number', dataTypeName: '数字', desc: `
            <ul>
              <li class="info">平方根 SQRT(9)=3</li>
              <li class="example"><span class="func">SQRT(<span class="param">数值</span>)</span></li>
            </ul>` },
      {
        id: '16', name: 'WHERE', type: 'func', dataType: 'number', dataTypeName: '数字', desc: `
            <ul>
              <li class="info">条件选择 WHERE(cond, a, b)</li>
              <li class="example"><span class="func">WHERE(<span class="param">条件</span>,<span class="param">真值</span>,<span class="param">假值</span>)</span></li>
            </ul>` },
    ]
  }
]
const funcList = ref(props.funcListProp.length ? props.funcListProp : builtinFuncList)
const flatFuncList = computed(() => funcList.value.flatMap(g => g.children || []))
const fTagType = 'success'


watch(() => props.modelValue, (newValue) => {
  console.log('watch modelValue - newValue:', newValue)
  if (Array.isArray(newValue)) {
    columns.value = newValue.map(c => ({
      name: c?.name || '',
      func: c?.func || ''
    }))
  } else {
    columns.value = []
  }
}, { immediate: true })

const openEditDialog = async () => {
  editingColumns.value = columns.value.map(c => ({ ...c }))
  dialogVisible.value = true
  await nextTick()
  // textarea 回填由 v-model 自动完成，无需手动渲染
}

const addColumn = () => {
  editingColumns.value.push({ name: '', func: '' })
}

const removeColumn = (index) => {
  editingColumns.value.splice(index, 1)
  ElMessage.success('已删除派生列')
}

const clearAllColumns = () => {
  editingColumns.value = []
  ElMessage.success('已清空所有派生列')
}

// 富文本编辑器引用与工具
const editorRefs = ref({})
const setEditorRef = (idx, el) => { if (el) editorRefs.value[idx] = el }

// 文本编辑引用与工具（el-input textarea）
const insertTextAtCaret = (idx, text) => {
  const elInputComponent = editorRefs.value[idx]
  if (!elInputComponent) return

  // 获取 el-input 内部的 textarea DOM 元素
  const textareaEl = elInputComponent.textarea || elInputComponent.input
  if (!textareaEl) return

  const start = typeof textareaEl.selectionStart === 'number' ? textareaEl.selectionStart : (editingColumns.value[idx].func || '').length
  const end = typeof textareaEl.selectionEnd === 'number' ? textareaEl.selectionEnd : start
  const old = editingColumns.value[idx].func || ''
  const nextVal = old.slice(0, start) + text + old.slice(end)
  editingColumns.value[idx].func = nextVal

  nextTick(() => {
    textareaEl.focus()
    const newPos = start + text.length
    textareaEl.selectionStart = newPos
    textareaEl.selectionEnd = newPos
  })
}

// 删除富文本相关方法，改为 textarea 文本插入

const insertParam = (idx, name) => insertTextAtCaret(idx, `df['${name}']`)

const insertFunc = (idx, f) => {
  const name = f?.name || ''
  if (!name) return
  const text = `${name}()`
  const elInputComponent = editorRefs.value[idx]
  if (!elInputComponent) return

  // 获取 el-input 内部的 textarea DOM 元素
  const textareaEl = elInputComponent.textarea || elInputComponent.input
  if (!textareaEl) return

  const startPos = typeof textareaEl.selectionStart === 'number' ? textareaEl.selectionStart : (editingColumns.value[idx].func || '').length
  insertTextAtCaret(idx, text)

  // 将光标放到括号内
  nextTick(() => {
    const caret = startPos + name.length + 1
    textareaEl.selectionStart = caret
    textareaEl.selectionEnd = caret
    textareaEl.focus()
  })
  currentDesc.value = f.desc || ''
}

// 点击放大镜显示说明到右侧说明面板
const showFuncDoc = (f) => {
  currentDesc.value = f?.desc || ''
}


const requestParams = async () => {
  try {
    const response = await nodeUtilsApi.get_temp_input_options({
      flow_instance_id: flowStore.currentInstanceId,
      node_id: flowStore.selectedNode.id,
      input_param_name: props.nodeParams.input_param_name,
      flow_execution_id: flowStore.currentExecutionId
    })
    if (response.data.options) {
      // 更新参数列表
      paramColumns.value = response.data.options.map(item => ({
        name: item.value,
        desc: item.type
      }))
    }
  } catch (error) {
    console.error('获取参数列表失败:', error)
    ElMessage.error('获取参数列表失败')
  }
}

const getColumnPreview = (c) => {
  const name = (c.name || '').trim()
  const func = (c.func || '').trim()
  if (!func && !name) return '请输入列名与函数'
  if (!func) return `${name || '(未命名)'} = (未设置函数)`
  if (!name) return `${func}`
  return `${name} = ${func}`
}

const saveColumns = async () => {
  // 检查是否至少有一行数据
  if (editingColumns.value.length === 0) {
    ElMessage.warning('请至少添加一个派生列')
    return
  }

  // 验证所有表单
  try {
    const formInstances = rowForm.value.filter(form => form) // 过滤掉空引用
    const validationPromises = formInstances.map(form => form.validate())
    await Promise.all(validationPromises)
  } catch (error) {
    ElMessage.error('请填写完整的列名和函数表达式')
    return
  }

  // 清理数据并保存
  const valid = editingColumns.value.map(c => ({
    name: (c.name || '').trim(),
    func: (c.func || '').trim()
  }))

  // 将编辑中的列保存到最终的 columns
  columns.value = valid

  // 触发更新事件并关闭弹窗
  emit('update:modelValue', columns.value)
  dialogVisible.value = false

  ElMessage.success(`已保存 ${valid.length} 个派生列`)
}

const handleClose = () => { dialogVisible.value = false }

const examples = [
  { name: 'sum_x0_x1', func: 'x0 + x1', label: 'sum_x0_x1 = x0 + x1' },
  { name: 'ratio_y1_y0', func: 'y1 / (y0 + 1e-12)', label: 'ratio_y1_y0 = y1/(y0+1e-12)' },
  { name: 'log_colA', func: 'LOG(colA)', label: 'log_colA = LOG(colA)' },
  { name: 'norm_x0', func: '(x0 - 0) / (1 + 1e-12)', label: 'norm_x0 = (x0-0)/(1+1e-12)' },
  { name: 'clip_x1', func: 'MIN(MAX(x1, 0), 100)', label: 'clip_x1 = clip to [0,100]' }
]
const applyExample = (ex) => {
  editingColumns.value.push({ name: ex.name, func: ex.func })
  ElMessage.success('已添加示例')
}

const showEx = ref(true)
</script>

<style scoped>
:deep(.func) {
  font-weight: bold;
  color: #074bc8;
}

:deep(.param) {
  font-weight: bold;
  color: #e27f16;
}

.fx-columns-input {
  width: 100%;
}

.dialog-header {
  display: flex;
  gap: 10px;
  margin-bottom: 16px;
}

.columns-list {
  max-height: 520px;
  overflow-y: auto;
}

.column-item {
  border: 1px solid var(--el-border-color);
  border-radius: 6px;
  padding: 16px;
  margin-bottom: 12px;
  background-color: var(--el-bg-color-overlay);
  box-shadow: var(--el-box-shadow-light);
}

.column-header {
  display: flex;
  align-items: center;
  position: relative;
  margin-bottom: 12px;
}

.column-index {
  font-weight: bold;
  color: var(--el-color-primary);
}

.remove-btn {
  position: absolute;
  right: 0;
  top: -8px;
  width: 24px;
  height: 24px;
  font-size: 16px;
  line-height: 1;
}

.column-content {
  /* display: flex; */
  gap: 20px;
  align-items: flex-start;
}

.name-input,
.function-input {
  flex-direction: column;
  gap: 6px;
}

.name-input label,
.function-input label {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  font-weight: 500;
}

.name-hint,
.function-hint {
  font-size: 11px;
  color: var(--el-text-color-secondary);
}

.formula-editor {
  width: 100%;
  padding: 8px;
  border-radius: 6px;
  background: var(--el-fill-color);
  border: 1px solid var(--el-border-color);
}

.formula-display {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  min-height: 36px;
  align-items: center;
}

.formula-toolbar {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-top: 6px;
}

.token {
  margin-right: 2px;
}

.editor-panels {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 12px;
  margin-top: 10px;
}

.panel {
  border: 1px solid var(--el-border-color);
  border-radius: 6px;
  padding: 10px;
  background: var(--el-bg-color);
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.panel-actions {
  display: flex;
  gap: 6px;
}

.panel-tip {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  margin-bottom: 8px;
}

.param-tags,
.func-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  max-height: 200px;
  overflow-y: auto;
}

.dtype {
  margin-left: 6px;
  font-size: 11px;
  opacity: 0.75;
}

.desc-html {
  padding: 8px;
  font-size: 13px;
  line-height: 1.6;
  color: var(--el-text-color-primary);
}

.desc-html .info {
  color: var(--el-color-primary);
}

.desc-html .example {
  color: var(--el-text-color-regular);
}

.desc-html .param {
  color: var(--el-color-warning);
}

.desc-html .func {
  color: var(--el-color-success);
}

.column-preview {
  margin-top: 8px;
  padding: 8px;
  border-left: 3px solid var(--el-color-primary);
  background-color: var(--el-fill-color);
  border-radius: 4px;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: var(--el-text-color-secondary);
}

.function-examples {
  margin-top: 16px;
  padding: 12px;
  background-color: var(--el-fill-color);
  border-radius: 4px;
  border: 1px solid var(--el-border-color);
}

.function-examples h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: var(--el-text-color-primary);
}

.example-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.example-tags :deep(.el-tag) {
  transition: all 0.2s;
}

.example-tags :deep(.el-tag:hover) {
  transform: translateY(-1px);
  box-shadow: var(--el-box-shadow-light);
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

/* 暗黑弹窗对齐 */
.fx-columns-input :deep(.el-dialog) {
  background-color: var(--el-bg-color-overlay);
}

.fx-columns-input :deep(.el-dialog__title) {
  color: var(--el-text-color-primary);
}

@media (max-width: 900px) {
  .column-content {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }

  .editor-panels {
    grid-template-columns: 1fr;
  }
}

.content-editable {
  min-height: 38px;
  outline: none;
}

.chip {
  display: inline-block;
  padding: 2px 6px;
  border-radius: 12px;
  margin: 0 2px;
  background: var(--el-color-info);
  color: #fff;
}

.chip.func {
  background: var(--el-color-success);
}

.chip.param {
  background: var(--el-color-info);
}
</style>