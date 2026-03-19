<template>
  <view class="page-shell battle-page">
    <view class="question-card battle-hero">
      <text class="battle-label">Investment Bank Raid</text>
      <text class="battle-title">{{ stageTitle }}</text>
      <text class="battle-copy">{{ stageSubtitle }}</text>
      <view class="hp-bar">
        <view class="hp-fill" :style="{ width: `${hpPercent}%` }" />
      </view>
      <text class="hp-copy">精神力 {{ runState.hp }}/100</text>

      <view class="hud-grid">
        <view class="hud-item">
          <text class="hud-value">{{ runState.hp }}</text>
          <text class="hud-label">精神力</text>
        </view>
        <view class="hud-item">
          <text class="hud-value">{{ runState.xp }}</text>
          <text class="hud-label">本局经验</text>
        </view>
        <view class="hud-item">
          <text class="hud-value">{{ runState.gold }}</text>
          <text class="hud-label">本局金币</text>
        </view>
        <view class="hud-item">
          <text class="hud-value">{{ runState.floor }}</text>
          <text class="hud-label">楼层</text>
        </view>
      </view>
    </view>

    <view v-if="loading" class="content-card state-card">
      <text class="state-title">副本入口开启中...</text>
    </view>

    <view v-else-if="question" class="question-card question-panel">
      <view class="meta-row">
        <text class="meta-pill neon">{{ subject }}</text>
        <text class="meta-pill subtle">{{ question.difficulty }}</text>
      </view>

      <view class="translate-row">
        <button
          class="ghost-btn translate-btn"
          :disabled="translating"
          @click="toggleTranslation"
        >
          {{
            translating
              ? "翻译中..."
              : translationVisible
                ? "查看英文原题"
                : "一键翻译成中文"
          }}
        </button>
        <text v-if="translationHint" class="translate-hint">{{ translationHint }}</text>
      </view>

      <text class="enemy-title">本层概念怪</text>
      <text class="question-content">{{ displayQuestionContent }}</text>

      <view class="option-list">
        <view
          v-for="(content, key) in displayOptions"
          :key="key"
          class="option-item"
          :class="{ active: selectedAnswer === key }"
          @click="selectedAnswer = key"
        >
          <text class="option-key">{{ key }}</text>
          <text class="option-text">{{ content }}</text>
        </view>
      </view>

      <button class="primary-btn" :disabled="!selectedAnswer || submitting" @click="submitAnswer">
        {{ submitting ? "结算中..." : "发动技能" }}
      </button>
    </view>

    <view v-if="result" class="content-card result-card">
      <text class="result-badge" :class="result.is_correct ? 'correct' : 'wrong'">
        {{ result.is_correct ? "必杀命中" : "遭受反击" }}
      </text>
      <text class="battle-event">{{ result.battle_event }}</text>
      <text class="result-copy">
        经验 +{{ result.xp_gained }} ｜ 金币 +{{ result.gold_gained }} ｜ 精神力 {{ result.hp_change }}
      </text>
      <text class="mentor-copy">{{ result.mentor_message }}</text>
      <view class="action-row">
        <button class="ghost-btn action-btn" @click="goToExplain">AI 导师复盘</button>
        <button class="primary-btn action-btn" @click="loadQuestion">下一层</button>
      </view>
      <button class="ghost-btn restart-btn" @click="resetRun">本学科重新开局</button>
    </view>

    <view v-if="runState.hp <= 0" class="content-card revive-card">
      <text class="revive-title">精神力归零</text>
      <text class="revive-copy">
        基础版先用本地复活机制模拟激励视频。点击下方即可恢复 60 点精神力，继续闯关。
      </text>
      <button class="primary-btn" @click="reviveRun">接受导师传功</button>
      <button class="ghost-btn restart-btn" @click="resetRun">重新进入副本</button>
    </view>

    <view v-if="!loading && !question && !errorMessage" class="content-card clear-card">
      <text class="revive-title">当前学科已通关</text>
      <text class="revive-copy">这一条修行线已经清空。你可以返回办公室切换学科，或重开本学科继续刷熟练度。</text>
      <view class="action-row">
        <button class="ghost-btn action-btn" @click="goOffice">返回办公室</button>
        <button class="primary-btn action-btn" @click="resetRun">重开本学科</button>
      </view>
    </view>

    <view v-if="errorMessage" class="content-card error-card">
      <text class="error-text">{{ errorMessage }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from "vue";
import { onMounted, watch } from "vue";

import { translateQuestion } from "../../api/ai";
import { fetchNextQuestion, submitQuestion } from "../../api/quiz";
import { getActiveUserId } from "../../utils/user";
import type { Question, QuestionResult, QuestionTranslation } from "../../types/api";

const DEFAULT_HP = 100;

interface RunState {
  hp: number;
  xp: number;
  gold: number;
  floor: number;
}

const loading = ref(false);
const submitting = ref(false);
const question = ref<Question | null>(null);
const translation = ref<QuestionTranslation | null>(null);
const result = ref<QuestionResult | null>(null);
const selectedAnswer = ref("");
const errorMessage = ref("");
const translationHint = ref("");
const translating = ref(false);
const translationVisible = ref(false);
const subject = ref("FSA");
const userId = ref("");
const runState = ref<RunState>({
  hp: DEFAULT_HP,
  xp: 0,
  gold: 0,
  floor: 1,
});

const subjectNames: Record<string, string> = {
  FSA: "财报炼金室",
  "Corporate Issuers": "公司战略舱",
  Equity: "估值交易厅",
  "Fixed Income": "固收防线",
  Economics: "宏观观测站",
  Alternative: "另类资产库",
  Quant: "量化演算室",
  Ethics: "伦理审判庭",
  Derivatives: "衍生品实验场",
  Portfolio: "组合指挥部",
};

const stageTitle = computed(() => `${subjectNames[subject.value] || subject.value} 第 ${runState.value.floor} 层`);
const stageSubtitle = computed(
  () =>
    `你的 ${subject.value} 属性正在生效。答对触发技能爆发，答错会损失精神力并进入 AI 导师复盘。`,
);
const hpPercent = computed(() => Math.max(0, Math.min(100, runState.value.hp)));
const displayQuestionContent = computed(() =>
  translationVisible.value && translation.value
    ? translation.value.translated_content
    : question.value?.content || "",
);
const displayOptions = computed(() =>
  translationVisible.value && translation.value
    ? translation.value.translated_options
    : question.value?.options || {},
);

function storageKey() {
  return `cfa-run-${userId.value}-${subject.value}`;
}

function loadStoredRun() {
  const cached = uni.getStorageSync(storageKey());
  if (cached && typeof cached === "object") {
    runState.value = {
      hp: Number(cached.hp || DEFAULT_HP),
      xp: Number(cached.xp || 0),
      gold: Number(cached.gold || 0),
      floor: Number(cached.floor || 1),
    };
    return;
  }

  runState.value = {
    hp: DEFAULT_HP,
    xp: 0,
    gold: 0,
    floor: 1,
  };
}

function persistRun() {
  uni.setStorageSync(storageKey(), runState.value);
}

async function loadQuestion() {
  loading.value = true;
  errorMessage.value = "";
  translationHint.value = "";
  translation.value = null;
  translationVisible.value = false;
  result.value = null;
  selectedAnswer.value = "";

  try {
    if (!userId.value) {
      throw new Error("Missing active user");
    }
    question.value = await fetchNextQuestion(userId.value, subject.value);
  } catch (error) {
    question.value = null;
    errorMessage.value = userId.value
      ? "当前学科副本已通关，返回办公室选择新的修行方向吧。"
      : "没有检测到登录档案，请先返回办公室登录。";
    console.error(error);
  } finally {
    loading.value = false;
  }
}

async function toggleTranslation() {
  if (!question.value) {
    return;
  }

  if (translationVisible.value) {
    translationVisible.value = false;
    translationHint.value = "已切回英文原题。";
    return;
  }

  if (translation.value) {
    translationVisible.value = true;
    translationHint.value = "当前正在查看中文翻译。";
    return;
  }

  translating.value = true;
  translationHint.value = "";
  try {
    const response = await translateQuestion({
      question_id: question.value.id,
      target_language: "zh-CN",
    });
    translation.value = response;
    translationVisible.value = true;
    translationHint.value = response.translated_content.startsWith("[中文翻译需配置 OpenAI]")
      ? "当前是占位翻译。配置 OPENAI_API_KEY 后可获得正式中文翻译。"
      : "当前正在查看中文翻译。";
  } catch (error) {
    translationHint.value = "翻译失败，请稍后再试。";
    console.error(error);
  } finally {
    translating.value = false;
  }
}

async function submitAnswer() {
  if (!question.value || !selectedAnswer.value || runState.value.hp <= 0) {
    return;
  }

  submitting.value = true;
  errorMessage.value = "";

  try {
    const response = await submitQuestion({
      question_id: question.value.id,
      user_id: userId.value,
      user_answer: selectedAnswer.value,
    });

    result.value = response;
    runState.value = {
      hp: Math.max(0, runState.value.hp + response.hp_change),
      xp: runState.value.xp + response.xp_gained,
      gold: runState.value.gold + response.gold_gained,
      floor: runState.value.floor + 1,
    };
    persistRun();
  } catch (error) {
    errorMessage.value = "结算失败，请稍后重试。";
    console.error(error);
  } finally {
    submitting.value = false;
  }
}

function goToExplain() {
  if (!question.value || !selectedAnswer.value) {
    return;
  }

  uni.navigateTo({
    url: `/pages/explain/index?questionId=${question.value.id}&userAnswer=${selectedAnswer.value}`,
  });
}

function reviveRun() {
  runState.value = {
    ...runState.value,
    hp: 60,
  };
  persistRun();
}

function resetRun() {
  runState.value = {
    hp: DEFAULT_HP,
    xp: 0,
    gold: 0,
    floor: 1,
  };
  persistRun();
  loadQuestion();
}

function goOffice() {
  window.location.hash = "#/";
}

function currentQuery() {
  const hash = window.location.hash || "#/";
  const queryString = hash.includes("?") ? hash.slice(hash.indexOf("?") + 1) : "";
  return new URLSearchParams(queryString);
}

onMounted(() => {
  userId.value = getActiveUserId();
  subject.value = String(currentQuery().get("subject") || "FSA");
  if (!userId.value) {
    errorMessage.value = "没有检测到登录档案，请先返回办公室登录。";
    return;
  }
  loadStoredRun();
  loadQuestion();
});

watch(
  [subject, runState, question, result],
  () => {
    window.__CFA_DEBUG_STATE__ = {
      screen: "battle",
      userId: userId.value,
      subject: subject.value,
      floor: runState.value.floor,
      hp: runState.value.hp,
      xp: runState.value.xp,
      gold: runState.value.gold,
      hasQuestion: Boolean(question.value),
      translated: translationVisible.value,
      hasResult: Boolean(result.value),
    };
  },
  { immediate: true, deep: true },
);
</script>

<style scoped lang="scss">
.battle-hero,
.question-panel,
.result-card,
.state-card,
.error-card,
.revive-card {
  padding: 28px;
}

.battle-hero {
  background:
    linear-gradient(135deg, rgba(4, 17, 42, 0.98), rgba(6, 60, 97, 0.96)),
    linear-gradient(180deg, rgba(255, 190, 11, 0.18), transparent);
  color: #fff7eb;
}

.battle-label {
  display: block;
  font-size: 14px;
  letter-spacing: 2px;
  color: rgba(106, 238, 255, 0.82);
}

.battle-title {
  display: block;
  margin-top: 12px;
  font-size: 34px;
  font-weight: 700;
}

.battle-copy {
  display: block;
  margin-top: 14px;
  font-size: 17px;
  line-height: 1.7;
  color: rgba(251, 247, 239, 0.84);
}

.hp-bar {
  overflow: hidden;
  margin-top: 18px;
  height: 12px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.14);
}

.hp-fill {
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #ff6b6b, #ffbe0b 48%, #00d1b2);
  transition: width 180ms ease;
}

.hp-copy {
  display: block;
  margin-top: 10px;
  font-size: 14px;
  color: rgba(247, 248, 252, 0.8);
}

.hud-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-top: 28px;
}

.hud-item {
  padding: 18px 12px;
  border-radius: 22px;
  text-align: center;
  background: rgba(255, 255, 255, 0.08);
}

.hud-value {
  display: block;
  font-size: 22px;
  font-weight: 700;
}

.hud-label {
  display: block;
  margin-top: 8px;
  font-size: 13px;
  color: rgba(247, 248, 252, 0.74);
}

.question-panel,
.result-card,
.state-card,
.error-card,
.revive-card,
.clear-card {
  margin-top: 22px;
}

.meta-row {
  display: flex;
  gap: 14px;
}

.translate-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-top: 18px;
}

.translate-btn {
  padding: 0 18px;
}

.translate-hint {
  font-size: 14px;
  color: rgba(17, 33, 59, 0.64);
}

.meta-pill {
  padding: 10px 18px;
  border-radius: 999px;
  font-size: 14px;
  font-weight: 700;
}

.meta-pill.neon {
  background: rgba(0, 196, 255, 0.14);
  color: #00758d;
}

.meta-pill.subtle {
  background: rgba(0, 45, 114, 0.08);
  color: var(--cfa-blue);
}

.enemy-title {
  display: block;
  margin-top: 22px;
  font-size: 14px;
  letter-spacing: 2px;
  color: rgba(17, 33, 59, 0.54);
  text-transform: uppercase;
}

.question-content {
  display: block;
  margin-top: 14px;
  font-size: 24px;
  line-height: 1.65;
  color: var(--cfa-ink);
}

.option-list {
  margin: 30px 0;
  display: grid;
  gap: 18px;
}

.option-item {
  display: flex;
  gap: 18px;
  align-items: flex-start;
  padding: 22px 20px;
  border-radius: 22px;
  border: 1px solid rgba(0, 45, 114, 0.1);
  background: rgba(255, 255, 255, 0.78);
}

.option-item.active {
  border-color: rgba(0, 196, 255, 0.68);
  background: rgba(0, 196, 255, 0.08);
  box-shadow: 0 12px 28px rgba(0, 134, 179, 0.12);
}

.option-key {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: linear-gradient(145deg, #11213b, #00697c);
  color: #fff;
  text-align: center;
  line-height: 44px;
  font-size: 16px;
  font-weight: 700;
}

.option-text {
  flex: 1;
  font-size: 17px;
  line-height: 1.65;
}

.result-badge {
  display: inline-flex;
  padding: 10px 18px;
  border-radius: 999px;
  font-size: 14px;
  font-weight: 700;
}

.result-badge.correct {
  background: rgba(23, 184, 144, 0.12);
  color: #0b7d61;
}

.result-badge.wrong {
  background: rgba(212, 81, 68, 0.12);
  color: #a53f33;
}

.battle-event,
.result-copy,
.mentor-copy,
.state-title,
.error-text,
.revive-title,
.revive-copy {
  display: block;
  margin-top: 16px;
  font-size: 17px;
  line-height: 1.7;
}

.battle-event {
  font-weight: 700;
}

.mentor-copy {
  color: rgba(17, 33, 59, 0.74);
}

.action-row {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  margin-top: 22px;
}

.restart-btn {
  margin-top: 16px;
  width: 100%;
}

.action-btn {
  width: 100%;
}

.revive-title {
  font-size: 24px;
  font-weight: 700;
  color: #9a3c31;
}

.error-text {
  color: #a23d2f;
}

@media (max-width: 720px) {
  .hud-grid,
  .action-row {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
