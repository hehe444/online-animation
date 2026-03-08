<script setup lang="ts">
import { reactive } from 'vue'

const emit = defineEmits<{
  submit: [payload: { taskName: string; magnetUrl: string }]
}>()

const form = reactive({
  taskName: '',
  magnetUrl: '',
})

function handleSubmit() {
  emit('submit', {
    taskName: form.taskName.trim(),
    magnetUrl: form.magnetUrl.trim(),
  })
}
</script>

<template>
  <el-card shadow="never" class="panel-card">
    <template #header>
      <div class="panel-header">
        <div>
          <p class="kicker">New Download</p>
          <h2>新建任务</h2>
          <p>输入磁力链接，创建下载任务并进入任务详情页。</p>
        </div>
        <div class="header-badge">Magnet</div>
      </div>
    </template>

    <div class="intro-strip">
      <div class="intro-card">
        <span>命名建议</span>
        <strong>使用动画名 + 集数或季度</strong>
      </div>
      <div class="intro-card">
        <span>支持格式</span>
        <strong>标准 magnet 链接</strong>
      </div>
    </div>

    <el-form class="task-form" @submit.prevent="handleSubmit">
      <el-form-item label="任务名称">
        <el-input v-model="form.taskName" placeholder="例如：海贼王 1100 集" maxlength="255" show-word-limit />
      </el-form-item>
      <el-form-item label="磁力链接">
        <el-input v-model="form.magnetUrl" type="textarea" :rows="3" placeholder="magnet:?xt=urn:btih:..." />
      </el-form-item>
      <el-form-item>
        <el-button type="success" @click="handleSubmit">立即创建任务</el-button>
      </el-form-item>
    </el-form>
  </el-card>
</template>

<style scoped>
.panel-card {
  position: relative;
}

.panel-card::after {
  content: '';
  position: absolute;
  right: -32px;
  bottom: -36px;
  width: 160px;
  height: 160px;
  border-radius: 999px;
  background: radial-gradient(circle, rgba(255, 211, 228, 0.3), rgba(255, 211, 228, 0));
  pointer-events: none;
}

.panel-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
}

.kicker {
  margin: 0 0 8px;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.18em;
  color: var(--anime-primary-deep);
}

.panel-header h2 {
  margin: 0 0 6px;
  color: var(--anime-title);
}

.panel-header p {
  margin: 0;
  color: var(--anime-text-soft);
}

.header-badge {
  padding: 10px 16px;
  border-radius: 999px;
  color: #fff7fb;
  background: linear-gradient(135deg, rgba(216, 124, 155, 0.94), rgba(143, 134, 216, 0.92));
  box-shadow: 0 12px 26px rgba(165, 95, 129, 0.24);
  white-space: nowrap;
}

.intro-strip {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  margin-bottom: 18px;
}

.intro-card {
  padding: 16px 18px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.6);
  border: 1px solid rgba(206, 171, 187, 0.26);
}

.intro-card span,
.intro-card strong {
  display: block;
}

.intro-card span {
  margin-bottom: 8px;
  color: var(--anime-text-soft);
}

.task-form {
  position: relative;
  z-index: 1;
}

@media (max-width: 768px) {
  .panel-header {
    flex-direction: column;
  }

  .intro-strip {
    grid-template-columns: 1fr;
  }
}
</style>