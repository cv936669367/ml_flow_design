<template>
  <div class="objective-fn-input">
    <!-- 只读显示区域 -->
    <el-input type="textarea" :rows="6" v-model="displayText" readonly placeholder="暂无目标函数表达式" />
    <el-button type="primary" size="small" @click="openEditDialog" style="margin-top: 8px; width: 100%">编辑</el-button>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="dialogVisible" title="编辑目标函数" width="700px" :before-close="handleClose">
      <div class="dialog-body">
        <div class="toolbar">
          <span class="hint">支持 Python 风格表达式,如 x0**2 + x1**2,并支持np、min、max、where、abs、sqrt、exp、log、pi、e等函数</span>
        </div>
        <el-input v-model="editingValue" type="textarea" :rows="8" placeholder="输入目标函数表达式，例如: x0**2 + x1**2 + x2**2" />
        <div class="examples" v-if="showEx">
          <el-tag v-for="example in examples" :key="example" size="small" style="cursor: pointer"
            @click="selectExample(example)">{{ example }}</el-tag>
        </div>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="handleClose">取消</el-button>
          <el-button type="primary" @click="saveFn">保存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, watch, computed } from 'vue'

export default {
  name: 'ObjectiveFunctionInput',
  props: {
    modelValue: {
      type: String,
      default: ''
    },
    showExamples: {
      type: Boolean,
      default: true
    }
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const value = ref('')
    const dialogVisible = ref(false)
    const editingValue = ref('')

    const displayText = computed(() => value.value || '')

    watch(() => props.modelValue, (newVal) => {
      value.value = newVal || ''
    }, { immediate: true })

    const openEditDialog = () => {
      editingValue.value = value.value || ''
      dialogVisible.value = true
    }

    const saveFn = () => {
      value.value = editingValue.value
      emit('update:modelValue', value.value)
      dialogVisible.value = false
    }

    const handleClose = () => {
      dialogVisible.value = false
    }

    const examples = [
      'x0**2 + x1**2 + x2**2',
      '(x0 - 1)**2 + (x1 - 2.5)**2',
      'y1 / y0'
    ]

    const selectExample = (ex) => {
      editingValue.value = ex
    }

    const showEx = computed(() => props.showExamples)

    return {
      dialogVisible,
      editingValue,
      displayText,
      openEditDialog,
      saveFn,
      handleClose,
      examples,
      selectExample,
      showEx
    }
  }
}
</script>

<style scoped>
.objective-fn-input {
  width: 100%;
}

.dialog-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.toolbar .hint {
  font-size: 12px;
  color: var(--el-text-color-secondary);
}

.examples {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.examples :deep(.el-tag) {
  transition: all 0.2s;
}

.examples :deep(.el-tag:hover) {
  transform: translateY(-1px);
  box-shadow: var(--el-box-shadow-light);
}

/* 暗黑主题弹窗样式对齐 */
.objective-fn-input :deep(.el-dialog) {
  background-color: var(--el-bg-color-overlay);
}

.objective-fn-input :deep(.el-dialog__title) {
  color: var(--el-text-color-primary);
}
</style>