<template>
  <div class="page">
    <header class="header">
      <h1>智学·LLM OCR 学习助手</h1>
     
    </header>
    <main>
      <OcrUploader/>
    </main>
  </div>
</template>

<script setup>
import OcrUploader from './components/OcrUploader.vue'
</script>

<style>
.page{background:#f2f5fa;min-height:100vh;font-family:'Segoe UI',sans-serif;}
.header{text-align:center;padding:30px;}
.header h1{margin:0;font-size:30px;color:#1e40af;}
.header p{color:#475569;margin-top:10px;}
main{max-width:900px;margin:auto;padding:20px;}
</style>
