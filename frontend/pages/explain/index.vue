<template>
  <view class="page-shell">
    <view class="explain-card intro-card">
      <text class="intro-label">AI Genius Explain</text>
      <text class="intro-title">这题为什么这么选</text>
    </view>

    <view v-if="loading" class="content-card loading-card">
      <text class="loading-text">AI 正在生成解析...</text>
    </view>

    <view v-else class="explain-card markdown-card">
      <view v-if="explanationPayload" class="answer-summary">
        <view class="answer-pill mine">
          <text class="answer-label">你的答案</text>
          <text class="answer-value">{{ explanationPayload.user_answer }}</text>
        </view>
        <view class="answer-pill correct">
          <text class="answer-label">正确答案</text>
          <text class="answer-value">{{ explanationPayload.correct_answer }}</text>
        </view>
      </view>

      <view
        v-if="explanationPayload"
        class="question-brief"
      >
        <text class="question-brief-label">{{ explanationPayload.subject }}</text>
        <text class="question-brief-content">{{ explanationPayload.question_content }}</text>
      </view>

      <view v-for="section in parsedSections" :key="section.title" class="explain-section">
        <text class="section-head">{{ section.title }}</text>
        <text class="markdown-body selectable">{{ section.body }}</text>
      </view>

      <view class="explain-actions">
        <button class="ghost-btn action-btn" @click="goBack">返回副本</button>
        <button class="primary-btn action-btn" @click="goOffice">返回办公室</button>
      </view>
    </view>

    <view v-if="errorMessage" class="content-card error-card">
      <text class="error-text">{{ errorMessage }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";

import { fetchAIExplanation } from "../../api/ai";
import type { AIExplainResponse } from "../../types/api";

const loading = ref(false);
const explanation = ref("");
const explanationPayload = ref<AIExplainResponse | null>(null);
const errorMessage = ref("");

function cleanMarkdown(text: string) {
  return text
    .replace(/```latex([\s\S]*?)```/g, "")
    .replace(/```([\s\S]*?)```/g, "")
    .replace(/\*\*(.*?)\*\*/g, "$1")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/^\s*[-*]\s+/gm, "• ")
    .replace(/^\s*\d+\.\s+/gm, "• ")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

const parsedSections = computed(() => {
  const parts = explanation.value
    .split(/^##\s+/m)
    .map((part) => part.trim())
    .filter(Boolean);

  if (!parts.length) {
    return explanation.value
      ? [
          {
            title: "为什么这题选这个",
            body: cleanMarkdown(explanation.value),
          },
        ]
      : [];
  }

  return parts
    .map((part) => {
      const [title, ...rest] = part.split("\n");
      return {
        title: title.trim(),
        body: cleanMarkdown(rest.join("\n")),
      };
    })
    .filter(
      (section) =>
        section.body &&
        ["这题核心考什么", "为什么选 A", "为什么选 B", "为什么选 C", "其他选项为什么不对", "一句话记忆"].some((title) =>
          section.title === title || section.title.startsWith("为什么选 "),
        ),
    );
});

async function loadExplanation() {
  const hash = window.location.hash || "";
  const queryString = hash.includes("?") ? hash.slice(hash.indexOf("?") + 1) : "";
  const query = new URLSearchParams(queryString);
  const questionId = Number(query.get("questionId") || 0);
  const userAnswer = String(query.get("userAnswer") || "");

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
    explanationPayload.value = response;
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
  window.__CFA_DEBUG_STATE__ = {
    screen: "explain",
  };
});

function goBack() {
  window.history.back();
}

function goOffice() {
  window.location.hash = "#/";
}
</script>

<style scoped lang="scss">
.intro-card,
.markdown-card,
.loading-card,
.error-card {
  padding: 28px;
}

.intro-card {
  background: linear-gradient(160deg, rgba(197, 160, 89, 0.2), rgba(255, 255, 255, 0.94));
}

.intro-label {
  display: block;
  font-size: 14px;
  letter-spacing: 2px;
  color: rgba(0, 45, 114, 0.72);
}

.intro-title {
  display: block;
  margin-top: 12px;
  font-size: 32px;
  font-weight: 700;
  color: var(--cfa-blue);
}

.markdown-card,
.loading-card,
.error-card {
  margin-top: 22px;
}

.answer-summary {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 14px;
}

.answer-pill {
  padding: 16px 18px;
  border-radius: 18px;
  border: 1px solid rgba(11, 42, 91, 0.08);
}

.answer-pill.mine {
  background: rgba(11, 42, 91, 0.04);
}

.answer-pill.correct {
  background: rgba(34, 197, 94, 0.12);
  border-color: rgba(34, 197, 94, 0.2);
}

.answer-label,
.answer-value,
.question-brief-label,
.question-brief-content {
  display: block;
}

.answer-label,
.question-brief-label {
  font-size: 14px;
  color: rgba(11, 42, 91, 0.66);
}

.answer-value {
  margin-top: 8px;
  font-size: 28px;
  font-weight: 700;
  color: var(--cfa-blue);
}

.question-brief {
  margin-top: 18px;
  padding: 18px;
  border-radius: 18px;
  background: rgba(255, 190, 11, 0.08);
  border: 1px solid rgba(255, 190, 11, 0.18);
}

.question-brief-content {
  margin-top: 10px;
  font-size: 16px;
  line-height: 1.75;
  color: #21324e;
}

.explain-section {
  margin-top: 18px;
  padding: 18px;
  border-radius: 18px;
  background: rgba(11, 42, 91, 0.04);
  border: 1px solid rgba(11, 42, 91, 0.08);
}

.section-head {
  display: block;
  font-size: 16px;
  font-weight: 700;
  color: var(--cfa-blue);
}

.markdown-body {
  display: block;
  margin-top: 14px;
  white-space: pre-wrap;
  font-size: 16px;
  line-height: 1.8;
  color: #21324e;
}

.loading-text,
.error-text {
  display: block;
  font-size: 17px;
  line-height: 1.7;
}

.explain-actions {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  margin-top: 22px;
}

.action-btn {
  width: 100%;
}

.error-text {
  color: #a23d2f;
}
</style>
