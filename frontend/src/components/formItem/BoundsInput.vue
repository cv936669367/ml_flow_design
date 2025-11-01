<template>
  <div class="bounds-input">
    <!-- 只读显示区域 -->
    <div class="bounds-display">
      <el-input type="textarea" :rows="10" v-model="displayText" readonly placeholder="暂无变量边界配置" />
      <el-button type="primary" size="small" @click="openEditDialog" style="margin-top: 8px;width:100%">
        编辑
      </el-button>
    </div>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="dialogVisible" title="编辑变量边界" width="600px" :before-close="handleClose">
      <!-- 弹窗头部操作按钮 -->
      <div class="dialog-header">
        <div class="dialog-header-row">
          <el-button type="success" @click="getX0Variables">
            获取x0变量
          </el-button>
          <el-button type="primary" @click="addBound">
            新增
          </el-button>
          <el-button type="danger" @click="clearAllBounds">
            删除
          </el-button>
        </div>
        <div class="dialog-header-row">
          <el-button type="info" @click="copyConfigToClipboard">
            复制配置(JSON)
          </el-button>
          <el-button type="warning" @click="showImportDialog">
            导入配置(JSON)
          </el-button>
        </div>
      </div>

      <!-- 变量列表 -->
      <div class="bounds-list" v-if="editingBounds.length > 0">
        <div v-for="(bound, index) in editingBounds" :key="index" class="bound-item">
          <div class="bound-header">
            <span class="bound-index">#{{ index + 1 }}</span>
            <!-- 变量名改为可编辑输入框 -->
            <el-input v-model="bound.column" size="small" placeholder="变量名" class="bound-column-input" />
            <!-- 删除按钮放在 header 右侧，使用相对定位与小尺寸 -->
            <el-button type="danger" size="small" circle @click="removeBound(index)" class="remove-btn">×</el-button>
          </div>

          <div class="bound-inputs">
            <div class="input-group">
              <label>下限:</label>
              <el-input-number v-model="bound.lower" :precision="6" :step="0.1" size="small" style="width: 120px"
                placeholder="无限制" :clearable="true" />
            </div>
            <div class="input-group">
              <label>上限:</label>
              <el-input-number v-model="bound.upper" :precision="6" :step="0.1" size="small" style="width: 120px"
                placeholder="无限制" :clearable="true" />
            </div>
          </div>
        </div>
      </div>

      <div v-else class="empty-state">
        <p>暂无变量，请点击"获取x0变量"添加变量</p>
      </div>

      <!-- 弹窗底部按钮 -->
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="handleClose">取消</el-button>
          <el-button type="primary" @click="saveBounds">保存</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 导入JSON配置弹窗 -->
    <el-dialog v-model="importDialogVisible" title="导入配置(JSON)" width="500px">
      <div class="import-dialog-content">
        <el-input
          v-model="importJsonText"
          type="textarea"
          :rows="10"
          placeholder="请粘贴JSON配置..."
          style="margin-bottom: 16px;"
        />
        <div class="import-tips">
          <p><strong>JSON格式示例：</strong></p>
          <pre class="json-example">[
  {
    "column": "temperature",
    "lower": 0,
    "upper": 100
  },
  {
    "column": "pressure", 
    "lower": 1,
    "upper": 10
  }
]</pre>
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
import { ref, computed, watch } from 'vue'
import { nodeUtilsApi } from "@/api/nodeUtilsApi";
import { useFlowStore } from "@/stores/flowStore";
import { ElMessage, ElMessageBox } from "element-plus";

export default {
  name: 'BoundsInput',
  props: {
    modelValue: {
      type: Array,
      default: () => []
    },
    nodeParams: {
      type: Object,
      default: () => ({})
    },
  },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const bounds = ref([])
    const editingBounds = ref([])
    const dialogVisible = ref(false)
    const importDialogVisible = ref(false)
    const importJsonText = ref('')
    // 状态管理
    const flowStore = useFlowStore();

    // 计算显示文本
    const displayText = computed(() => {
      if (!bounds.value || bounds.value.length === 0) {
        return ''
      }
      return bounds.value.map((c, i) => {
        const columnName = (c.column || '').trim()
        const lb = c.lower !== undefined && c.lower !== null ? c.lower : '-∞'
        const ub = c.upper !== undefined && c.upper !== null ? c.upper : '+∞'
        return `#${i + 1} ${columnName}: [${lb}, ${ub}]`
      }).join('\n')
    })

    // 监听外部值变化
    watch(() => props.modelValue, (newValue) => {
      if (newValue && Array.isArray(newValue)) {
        bounds.value = [...newValue]
      } else {
        bounds.value = []
      }
    }, { immediate: true })

    // 打开编辑弹窗
    const openEditDialog = () => {
      editingBounds.value = bounds.value.map(bound => ({ ...bound }))
      dialogVisible.value = true
    }

    // 获取x0变量（模拟数据，实际应该从父组件或API获取）
    const getX0Variables = async () => {
      if (!flowStore.selectedNode || !props.nodeParams.input_param_name) {
        ElMessage.warning("缺少必要参数");
        return;
      }

      try {
        // 调用API获取选项
        const response = await nodeUtilsApi.get_temp_input_options({
          flow_instance_id: flowStore.currentInstanceId,
          node_id: flowStore.selectedNode.id,
          input_param_name: props.nodeParams.input_param_name,
          flow_execution_id: flowStore.currentExecutionId
        });

        if (response.data && response.data.options) {
          editingBounds.value = response.data.options.map(opt => ({ column: opt.value, lower: null, upper: null }))
          ElMessage.success(response.message);
        } else {
          ElMessage.warning("未获取到选项数据");
        }
      } catch (error) {
        console.error("刷新选项失败:", error);
      } finally {
        // 清除loading状态
        // refreshLoading.value[props.nodeParams.name] = false;
      }

    }

    // 新增一行变量边界
    const addBound = () => {
      editingBounds.value.push({ column: '', lower: null, upper: null })
    }

    // 删除所有边界
    const clearAllBounds = () => {
      editingBounds.value = []
    }

    // 删除单个边界
    const removeBound = (index) => {
      editingBounds.value.splice(index, 1)
    }

    // 保存边界
    const saveBounds = () => {
      bounds.value = [...editingBounds.value]
      emit('update:modelValue', bounds.value)
      dialogVisible.value = false
    }

    // 关闭弹窗
    const handleClose = () => {
      dialogVisible.value = false
    }

    // 复制配置到剪贴板
    const copyConfigToClipboard = async () => {
      try {
        const configJson = JSON.stringify(editingBounds.value, null, 2)
        await navigator.clipboard.writeText(configJson)
        ElMessage.success('配置已复制到剪贴板')
      } catch (error) {
        console.error('复制失败:', error)
        ElMessage.error('复制失败，请手动复制')
        
        // 降级方案：显示配置内容供用户手动复制
        ElMessageBox.alert(
          JSON.stringify(editingBounds.value, null, 2),
          '配置JSON（请手动复制）',
          {
            confirmButtonText: '确定',
            type: 'info'
          }
        )
      }
    }

    // 显示导入弹窗
    const showImportDialog = () => {
      importJsonText.value = ''
      importDialogVisible.value = true
    }

    // 从JSON导入配置
    const importConfigFromJson = () => {
      try {
        if (!importJsonText.value.trim()) {
          ElMessage.warning('请输入JSON配置')
          return
        }

        const parsedConfig = JSON.parse(importJsonText.value)
        
        // 验证数据格式
        if (!Array.isArray(parsedConfig)) {
          ElMessage.error('JSON格式错误：配置必须是数组格式')
          return
        }

        // 验证每个配置项的格式
        const validConfig = parsedConfig.map((item, index) => {
          if (typeof item !== 'object' || item === null) {
            throw new Error(`第${index + 1}项不是有效的对象`)
          }
          
          return {
            column: item.column || '',
            lower: item.lower !== undefined && item.lower !== null ? Number(item.lower) : null,
            upper: item.upper !== undefined && item.upper !== null ? Number(item.upper) : null
          }
        })

        editingBounds.value = validConfig
        importDialogVisible.value = false
        ElMessage.success(`成功导入${validConfig.length}个配置项`)
        
      } catch (error) {
        console.error('导入失败:', error)
        ElMessage.error(`导入失败：${error.message}`)
      }
    }

    return {
      bounds,
      editingBounds,
      dialogVisible,
      importDialogVisible,
      importJsonText,
      displayText,
      openEditDialog,
      getX0Variables,
      addBound,
      clearAllBounds,
      removeBound,
      saveBounds,
      handleClose,
      copyConfigToClipboard,
      showImportDialog,
      importConfigFromJson
    }
  }
}
</script>

<style scoped>
.bounds-input {
  width: 100%;
}

.bounds-display {
  width: 100%;
}

.dialog-header {
  margin-bottom: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.dialog-header-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.bounds-list {
  max-height: 400px;
  overflow-y: auto;
}

.bound-item {
  border: 1px solid var(--el-border-color);
  border-radius: 6px;
  padding: 16px;
  margin-bottom: 12px;
  background-color: var(--el-bg-color-overlay);
  box-shadow: var(--el-box-shadow-light);
  position: relative; /* 便于右上角绝对定位 */
}

.bound-header {
  display: flex;
  align-items: flex-start; /* 顶部对齐，使按钮位于右上角 */
  margin-bottom: 12px;
  position: relative;
  gap: 8px;
}

.bound-column-input {
  flex: 1;
}

/* 删除按钮相对定位且更小 */
.remove-btn {
  /* 相对定位跟随 header 布局，不再覆盖输入框 */
  position: relative;
  width: 22px;
  height: 22px;
  font-size: 14px;
  line-height: 1;
  padding: 0;
  margin-left: 8px;
}

.bound-inputs {
  display: flex;
  gap: 20px;
  align-items: center;
}

.input-group {
  display: flex;
  align-items: center;
  gap: 8px;
}

.input-group label {
  font-size: 14px;
  color: var(--el-text-color-secondary);
  min-width: 40px;
}

.empty-state {
  text-align: center;
  padding: 40px 20px;
  color: var(--el-text-color-secondary);
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

/* 适配暗黑主题的弹窗背景与标题色 */
.bounds-input :deep(.el-dialog) {
  background-color: var(--el-bg-color-overlay);
}

.bounds-input :deep(.el-dialog__title) {
  color: var(--el-text-color-primary);
}

/* InputNumber 在暗黑下的内边距与对比度小调整（可选） */
.bounds-input :deep(.el-input-number) {
  --el-input-bg-color: var(--el-fill-color);
}

/* 导入弹窗样式 */
.import-dialog-content {
  padding: 0;
}

.import-tips {
  margin-top: 16px;
  padding: 12px;
  background-color: var(--el-fill-color-lighter);
  border-radius: 6px;
  border: 1px solid var(--el-border-color-light);
}

.import-tips p {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: var(--el-text-color-primary);
}

.json-example {
  background-color: var(--el-fill-color-dark);
  border: 1px solid var(--el-border-color);
  border-radius: 4px;
  padding: 12px;
  margin: 0;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 12px;
  line-height: 1.4;
  color: var(--el-text-color-primary);
  overflow-x: auto;
  white-space: pre;
}
</style>