<template>
  <view class="page-shell">
    <view class="explain-card intro-card">
      <text class="intro-label">AI Genius Explain</text>
      <text class="intro-title">把错题变成可迁移的理解</text>
      <text class="intro-copy">
        当前先用文本版展示解析内容，后续可接 `mp-html` 或 `towxml` 做 Markdown + LaTeX 渲染。
      </text>
    </view>

    <view v-if="loading" class="content-card loading-card">
      <text class="loading-text">AI 正在生成解析...</text>
    </view>

    <view v-else class="explain-card markdown-card">
      <text class="markdown-title">Markdown 输出</text>
      <text class="markdown-body selectable">{{ explanation }}</text>
    </view>

    <view v-if="errorMessage" class="content-card error-card">
      <text class="error-text">{{ errorMessage }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";

import { fetchAIExplanation } from "../../api/ai";

const loading = ref(false);
const explanation = ref("");
const errorMessage = ref("");

async function loadExplanation() {
  const pages = getCurrentPages();
  const currentPage = pages[pages.length - 1];
  const questionId = Number(currentPage.options?.questionId || 0);
  const userAnswer = String(currentPage.options?.userAnswer || "");

  if (!questionId || !userAnswer) {
    errorMessage.value = "缺少题目信息，无法生成解析。";
    return;
  }

  loading.value = true;
  errorMessage.value = "";

  try {
    const response = await fetchAIExplanation({
      question_id: questionId,
      user_answer: userAnswer,
      context: "Mini program user requests a deeper explanation.",
    });
    explanation.value = response.explanation;
  } catch (error) {
    errorMessage.value = "AI 解析生成失败，请检查接口配置。";
    console.error(error);
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  loadExplanation();
});
</script>

<style scoped lang="scss">
.intro-card,
.markdown-card,
.loading-card,
.error-card {
  padding: 28rpx;
}

.intro-card {
  background: linear-gradient(160deg, rgba(197, 160, 89, 0.2), rgba(255, 255, 255, 0.94));
}

.intro-label {
  display: block;
  font-size: 22rpx;
  letter-spacing: 2rpx;
  color: rgba(0, 45, 114, 0.72);
}

.intro-title {
  display: block;
  margin-top: 12rpx;
  font-size: 46rpx;
  font-weight: 700;
  color: var(--cfa-blue);
}

.intro-copy {
  display: block;
  margin-top: 14rpx;
  font-size: 26rpx;
  line-height: 1.75;
}

.markdown-card,
.loading-card,
.error-card {
  margin-top: 22rpx;
}

.markdown-title {
  display: block;
  font-size: 30rpx;
  font-weight: 700;
  color: var(--cfa-blue);
}

.markdown-body {
  display: block;
  margin-top: 20rpx;
  white-space: pre-wrap;
  font-family: "Courier New", "JetBrains Mono", monospace;
  font-size: 25rpx;
  line-height: 1.8;
  color: #21324e;
}

.loading-text,
.error-text {
  display: block;
  font-size: 28rpx;
  line-height: 1.7;
}

.error-text {
  color: #a23d2f;
}
</style>
