<template>
  <div class="constraints-input">
    <!-- 只读展示摘要 + 编辑按钮 -->
    <el-input type="textarea" :rows="10" v-model="displayText" readonly placeholder="暂无约束配置" />
    <el-button type="primary" size="small" @click="openEditDialog" style="margin-top: 8px; width: 100%">编辑</el-button>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="dialogVisible" title="编辑约束条件" width="800px" :before-close="handleClose">
      <div class="dialog-header">
        <div class="dialog-header-row">
          <el-button type="success" @click="addConstraint">添加约束</el-button>
          <el-button type="danger" @click="clearAllConstraints">清空全部</el-button>
        </div>
        <div class="dialog-header-row">
          <el-button type="info" @click="copyConfigToClipboard">复制配置(JSON)</el-button>
          <el-button type="warning" @click="showImportDialog">导入配置(JSON)</el-button>
        </div>
      </div>

      <div class="constraints-list" v-if="editingConstraints.length > 0">
        <div v-for="(constraint, index) in editingConstraints" :key="index" class="constraint-item">
          <div class="constraint-header">
            <span class="constraint-index">#{{ index + 1 }}</span>
            <el-button type="danger" size="small" circle @click="removeConstraint(index)"
              class="remove-btn">×</el-button>
          </div>

          <div class="constraint-content">
            <div class="function-input">
              <label>约束函数:</label>
              <el-input v-model="constraint.func" placeholder="例如: x[0] + x[1] - 5" size="small" :rows="2"
                type="textarea" />
              <div class="function-hint">使用 x[i] 表示第 i 个变量，支持基本数学运算</div>
            </div>

            <div class="bound-inputs">
              <div class="bound-input">
                <label>下界 (lb):</label>
                <el-input-number v-model="constraint.lb" :precision="6" :step="0.1" size="small" style="width: 120px"
                  placeholder="-∞" :clearable="true" />
                <div class="bound-hint">留空表示 -∞</div>
              </div>

              <div class="bound-input">
                <label>上界 (ub):</label>
                <el-input-number v-model="constraint.ub" :precision="6" :step="0.1" size="small" style="width: 120px"
                  placeholder="+∞" :clearable="true" />
                <div class="bound-hint">留空表示 +∞</div>
              </div>
            </div>
          </div>

          <div class="constraint-preview">
            <el-tag size="small" type="info">{{ getConstraintPreview(constraint) }}</el-tag>
          </div>
        </div>
      </div>

      <div v-else class="empty-state">
        <p>暂无约束，请点击“添加约束”进行编辑</p>
      </div>

      <!-- 示例 -->
      <div class="function-examples" v-if="showEx">
        <h4>常用约束示例:</h4>
        <div class="example-tags">
          <el-tag v-for="example in constraintExamples" :key="example.func" size="small" style="cursor: pointer"
            @click="applyExample(example)">{{ example.label }}</el-tag>
        </div>
      </div>

      <template #footer>
        <span class="dialog-footer">
          <el-button @click="handleClose">取消</el-button>
          <el-button type="primary" @click="saveConstraints">保存</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 导入JSON配置弹窗 -->
    <el-dialog v-model="importDialogVisible" title="导入约束配置(JSON)" width="600px">
      <div class="import-dialog-content">
        <div class="import-tips">
          <p>请粘贴约束配置的JSON数据：</p>
        </div>
        <el-input v-model="importJsonText" type="textarea" :rows="8" placeholder="请粘贴JSON配置数据..."
          style="margin-bottom: 16px;" />
        <div class="json-example">
          <h4>JSON格式示例：</h4>
          <pre>[
        {
        "func": "x0 + x1 - 5",
        "lb": 0,
        "ub": null
        },
        {
        "func": "x0**2 + x1**2 - 25",
        "lb": null,
        "ub": 0
        }
        ]
      </pre>
        </div>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="importDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="importConfigFromJson">导入</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, watch, computed } from 'vue'
import { ElMessage } from 'element-plus'

export default {
  name: 'ConstraintsInput',
  props: {
    modelValue: {
      type: Array,
      default: () => []
    },
    showExamples: {
      type: Boolean,
      default: true
    }
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const constraints = ref([])
    const dialogVisible = ref(false)
    const editingConstraints = ref([])
    const importDialogVisible = ref(false)
    const importJsonText = ref('')

    const displayText = computed(() => {
      if (!constraints.value || constraints.value.length === 0) return ''
      return constraints.value.map((c, i) => {
        const lb = c.lb !== undefined && c.lb !== null ? c.lb : '-∞'
        const ub = c.ub !== undefined && c.ub !== null ? c.ub : '+∞'
        const func = (c.func || '').trim() || '(未设置)'
        return `#${i + 1} ${func}: [${lb}, ${ub}]`
      }).join('\n')
    })

    watch(() => props.modelValue, (newValue) => {
      if (Array.isArray(newValue)) {
        constraints.value = newValue.map(c => ({
          func: c?.func || '',
          lb: c?.lb !== undefined && c?.lb !== null ? c.lb : undefined,
          ub: c?.ub !== undefined && c?.ub !== null ? c.ub : undefined
        }))
      } else {
        constraints.value = []
      }
    }, { immediate: true })

    const openEditDialog = () => {
      editingConstraints.value = constraints.value.map(c => ({ ...c }))
      dialogVisible.value = true
    }

    const addConstraint = () => {
      editingConstraints.value.push({ func: '', lb: undefined, ub: undefined })
    }

    const removeConstraint = (index) => {
      editingConstraints.value.splice(index, 1)
      ElMessage.success('已删除约束条件')
    }

    const clearAllConstraints = () => {
      editingConstraints.value = []
      ElMessage.success('已清空所有约束条件')
    }

    const getConstraintPreview = (c) => {
      const func = (c.func || '').trim()
      const lb = c.lb
      const ub = c.ub
      if (!func) return '请输入约束函数'
      if (lb !== undefined && ub !== undefined) return `${lb} ≤ ${func} ≤ ${ub}`
      if (lb !== undefined) return `${func} ≥ ${lb}`
      if (ub !== undefined) return `${func} ≤ ${ub}`
      return `${func} (无约束)`
    }

    const saveConstraints = () => {
      // 过滤空函数
      const valid = editingConstraints.value.filter(c => (c.func || '').trim())
      constraints.value = valid.map(c => ({ func: c.func.trim(), lb: c.lb, ub: c.ub }))
      emit('update:modelValue', constraints.value)
      dialogVisible.value = false
    }

    const handleClose = () => { dialogVisible.value = false }

    const constraintExamples = [
      { func: 'x0 + x1 - 5', lb: 0, ub: null, label: 'x0 + x1 ≥ 5' },
      { func: 'x0**2 + x1**2 - 25', lb: null, ub: 0, label: 'x0² + x1² ≤ 25' },
      { func: 'x0 - 1', lb: 0, ub: null, label: 'x0 ≥ 1' },
      { func: 'x1 - 2', lb: null, ub: 0, label: 'x1 ≤ 2' },
      { func: 'x0 + x1 + x2 - 10', lb: 0, ub: 0, label: 'x0 + x1 + x2 = 10' }
    ]
    const applyExample = (ex) => {
      editingConstraints.value.push({ func: ex.func, lb: ex.lb, ub: ex.ub })
      ElMessage.success('已添加约束示例')
    }

    // 复制配置到剪贴板
    const copyConfigToClipboard = async () => {
      try {
        const jsonData = JSON.stringify(editingConstraints.value, null, 2)
        await navigator.clipboard.writeText(jsonData)
        ElMessage.success('配置已复制到剪贴板')
      } catch (err) {
        // 降级处理：创建临时文本区域
        const textArea = document.createElement('textarea')
        textArea.value = JSON.stringify(editingConstraints.value, null, 2)
        document.body.appendChild(textArea)
        textArea.select()
        try {
          document.execCommand('copy')
          ElMessage.success('配置已复制到剪贴板')
        } catch (fallbackErr) {
          ElMessage.error('复制失败，请手动复制')
        }
        document.body.removeChild(textArea)
      }
    }

    // 显示导入对话框
    const showImportDialog = () => {
      importJsonText.value = ''
      importDialogVisible.value = true
    }

    // 从JSON导入配置
    const importConfigFromJson = () => {
      try {
        const jsonData = JSON.parse(importJsonText.value.trim())

        if (!Array.isArray(jsonData)) {
          ElMessage.error('JSON格式错误：数据应该是数组格式')
          return
        }

        // 验证数据格式
        const validConstraints = []
        for (let i = 0; i < jsonData.length; i++) {
          const item = jsonData[i]
          if (typeof item !== 'object' || item === null) {
            ElMessage.error(`第${i + 1}项数据格式错误：应该是对象`)
            return
          }

          if (!Object.prototype.hasOwnProperty.call(item, 'func') || typeof item.func !== 'string') {
            ElMessage.error(`第${i + 1}项缺少func字段或格式错误`)
            return
          }

          validConstraints.push({
            func: item.func,
            lb: item.lb !== undefined && item.lb !== null ? Number(item.lb) : undefined,
            ub: item.ub !== undefined && item.ub !== null ? Number(item.ub) : undefined
          })
        }

        editingConstraints.value = validConstraints
        importDialogVisible.value = false
        ElMessage.success(`成功导入${validConstraints.length}个约束条件`)
      } catch (error) {
        ElMessage.error('JSON格式错误：' + error.message)
      }
    }

    const showEx = computed(() => props.showExamples)

    return {
      constraints,
      dialogVisible,
      editingConstraints,
      importDialogVisible,
      importJsonText,
      displayText,
      openEditDialog,
      addConstraint,
      removeConstraint,
      clearAllConstraints,
      getConstraintPreview,
      saveConstraints,
      handleClose,
      constraintExamples,
      applyExample,
      copyConfigToClipboard,
      showImportDialog,
      importConfigFromJson,
      showEx
    }
  }
}
</script>

<style scoped>
.constraints-input {
  width: 100%;
}

.dialog-header {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
}

.dialog-header-row {
  display: flex;
  gap: 10px;
}

.constraints-list {
  max-height: 520px;
  overflow-y: auto;
}

.constraint-item {
  border: 1px solid var(--el-border-color);
  border-radius: 6px;
  padding: 16px;
  margin-bottom: 12px;
  background-color: var(--el-bg-color-overlay);
  box-shadow: var(--el-box-shadow-light);
}

.constraint-header {
  display: flex;
  align-items: center;
  position: relative;
  margin-bottom: 12px;
}

.constraint-index {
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

.constraint-content {
  display: flex;
  gap: 20px;
  align-items: flex-start;
}

.function-input {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.function-input label {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  font-weight: 500;
}

.function-hint {
  font-size: 11px;
  color: var(--el-text-color-secondary);
}

.bound-inputs {
  display: flex;
  gap: 16px;
}

.bound-input {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.bound-input label {
  font-size: 12px;
  color: var(--el-text-color-secondary);
  font-weight: 500;
}

.bound-hint {
  font-size: 11px;
  color: var(--el-text-color-secondary);
}

.constraint-preview {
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
.constraints-input :deep(.el-dialog) {
  background-color: var(--el-bg-color-overlay);
}

.constraints-input :deep(.el-dialog__title) {
  color: var(--el-text-color-primary);
}

/* 导入对话框样式 */
.import-dialog-content {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.import-tips {
  color: var(--el-text-color-regular);
  font-size: 14px;
}

.json-example {
  background-color: var(--el-fill-color);
  border: 1px solid var(--el-border-color);
  border-radius: 4px;
  padding: 12px;
}

.json-example h4 {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: var(--el-text-color-primary);
}

.json-example pre {
  margin: 0;
  font-family: 'Courier New', monospace;
  font-size: 12px;
  color: var(--el-text-color-regular);
  white-space: pre-wrap;
  word-wrap: break-word;
}

@media (max-width: 768px) {
  .constraint-content {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }

  .bound-inputs {
    flex-direction: column;
    gap: 8px;
  }
}
</style>