<template>
  <div class="card">

    <!-- 标题 -->
    <h2>上传文件</h2>

    <!-- 上传框 -->
    <div class="upload" @click="trigger">
      <p v-if="!fileName">点击选择 PDF/JPG/PNG</p>
      <p v-else>已选择：{{ fileName }}</p>
      <input ref="input" type="file" @change="select" accept=".pdf,.png,.jpg,.jpeg" />
    </div>

    <!-- 按钮 -->
    <button class="btn" :disabled="loading || !file" @click="send">
      {{ loading ? '识别中...' : '开始识别' }}
    </button>

    <!-- 错误提示 -->
    <div v-if="error" class="err">{{ error }}</div>

    <!-- 返回结果显示区 -->
    <div v-if="result" class="result-box">
      <h3>识别结果</h3>

      <a :href="result.download_url" target="_blank" class="download-link">
        下载处理后的 TXT 文件
      </a>

      <div class="result-columns">
        <!-- OCR 原文 -->
        <div class="result-section">
          <h4>OCR 原文</h4>
          <pre>{{ result.raw_text }}</pre>
        </div>

        <!-- LLM 修复文本 -->
        <div class="result-section">
          <h4>LLM 修复后文本</h4>
          <pre>{{ result.cleaned_text }}</pre>
        </div>
      </div>
    </div>

  </div>
</template>



<script setup>
import { ref } from 'vue'
import axios from 'axios'

const file = ref(null)
const input = ref(null)
const fileName = ref('')

const loading = ref(false)
const error = ref('')
const result = ref(null)

// 点击区域触发选择文件
const trigger = () => input.value.click()

// 选择文件
const select = e => {
  file.value = e.target.files[0]
  fileName.value = file.value ? file.value.name : ''
}

// 上传 + 请求后端
const send = async () => {
  if (!file.value) return

  loading.value = true
  error.value = ''
  result.value = null

  try {
    const fd = new FormData()
    fd.append('file', file.value)

    const res = await axios.post('/api/upload', fd)

    if (res.data.success) {
      result.value = res.data
    } else {
      error.value = res.data.message
    }

  } catch (e) {
    error.value = '请求失败，请检查后端是否启动'
  }

  loading.value = false
}
</script>



<style scoped>
.card {
  background: #ffffff;
  padding: 26px;
  border-radius: 18px;
  box-shadow: 0px 12px 30px rgba(0,0,0,0.08);
  width: 100%;
  animation: fadeIn 0.3s ease-in-out;
}

h2 {
  margin-bottom: 18px;
  font-size: 22px;
}

.upload {
  border: 2px dashed #94a3b8;
  padding: 36px;
  text-align: center;
  border-radius: 14px;
  margin-bottom: 20px;
  cursor: pointer;
  color: #475569;
  transition: 0.2s;
}

.upload:hover {
  background: #f8fafc;
}

.upload input {
  display: none;
}

.btn {
  background: #2563eb;
  color: white;
  border: none;
  padding: 12px 26px;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  margin-bottom: 20px;
  transition: 0.2s;
}

.btn:hover {
  background: #1d4ed8;
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.err {
  color: #dc2626;
  margin-bottom: 16px;
}

/* 结果展示模块 */
.result-box {
  margin-top: 26px;
  background: white;
  padding: 20px;
  border-radius: 14px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, .08);
  animation: fadeIn 0.4s ease;
}

.download-link {
  color: #2563eb;
  font-size: 15px;
  text-decoration: none;
}

.download-link:hover {
  text-decoration: underline;
}

.result-columns {
  display: flex;
  gap: 20px;
  margin-top: 20px;
}

.result-section {
  flex: 1;
}

pre {
  background: #f1f5f9;
  padding: 14px;
  border-radius: 10px;
  max-height: 300px;
  overflow: auto;
  font-size: 14px;
  white-space: pre-wrap;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
