<template>
  <view class="page-shell battle-page">
    <view class="question-card battle-hero">
      <text class="battle-label">Investment Bank Raid</text>
      <text class="battle-title">{{ stageTitle }}</text>
      <text class="battle-copy">{{ stageSubtitle }}</text>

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

      <text class="enemy-title">本层概念怪</text>
      <text class="question-content">{{ question.content }}</text>

      <view class="option-list">
        <view
          v-for="(content, key) in question.options"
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
    </view>

    <view v-if="runState.hp <= 0" class="content-card revive-card">
      <text class="revive-title">精神力归零</text>
      <text class="revive-copy">
        基础版先用本地复活机制模拟激励视频。点击下方即可恢复 60 点精神力，继续闯关。
      </text>
      <button class="primary-btn" @click="reviveRun">接受导师传功</button>
    </view>

    <view v-if="errorMessage" class="content-card error-card">
      <text class="error-text">{{ errorMessage }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed, ref } from "vue";
import { onLoad } from "@dcloudio/uni-app";

import { fetchNextQuestion, submitQuestion } from "../../api/quiz";
import type { Question, QuestionResult } from "../../types/api";

const DEMO_USER_ID = "miniapp-demo-user";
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
const result = ref<QuestionResult | null>(null);
const selectedAnswer = ref("");
const errorMessage = ref("");
const subject = ref("FSA");
const runState = ref<RunState>({
  hp: DEFAULT_HP,
  xp: 0,
  gold: 0,
  floor: 1,
});

const subjectNames: Record<string, string> = {
  FSA: "财报炼金室",
  Equity: "估值交易厅",
  Ethics: "伦理审判庭",
  Derivatives: "衍生品实验场",
};

const stageTitle = computed(() => `${subjectNames[subject.value] || subject.value} 第 ${runState.value.floor} 层`);
const stageSubtitle = computed(
  () =>
    `你的 ${subject.value} 属性正在生效。答对触发技能爆发，答错会损失精神力并进入 AI 导师复盘。`,
);

function storageKey() {
  return `cfa-run-${DEMO_USER_ID}-${subject.value}`;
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
  result.value = null;
  selectedAnswer.value = "";

  try {
    question.value = await fetchNextQuestion(DEMO_USER_ID, subject.value);
  } catch (error) {
    question.value = null;
    errorMessage.value = "当前学科副本已通关，返回办公室选择新的修行方向吧。";
    console.error(error);
  } finally {
    loading.value = false;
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
      user_id: DEMO_USER_ID,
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

onLoad((options) => {
  subject.value = String(options?.subject || "FSA");
  loadStoredRun();
  loadQuestion();
});
</script>

<style scoped lang="scss">
.battle-hero,
.question-panel,
.result-card,
.state-card,
.error-card,
.revive-card {
  padding: 28rpx;
}

.battle-hero {
  background:
    linear-gradient(135deg, rgba(4, 17, 42, 0.98), rgba(6, 60, 97, 0.96)),
    linear-gradient(180deg, rgba(255, 190, 11, 0.18), transparent);
  color: #fff7eb;
}

.battle-label {
  display: block;
  font-size: 22rpx;
  letter-spacing: 2rpx;
  color: rgba(106, 238, 255, 0.82);
}

.battle-title {
  display: block;
  margin-top: 12rpx;
  font-size: 48rpx;
  font-weight: 700;
}

.battle-copy {
  display: block;
  margin-top: 14rpx;
  font-size: 26rpx;
  line-height: 1.7;
  color: rgba(251, 247, 239, 0.84);
}

.hud-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14rpx;
  margin-top: 28rpx;
}

.hud-item {
  padding: 18rpx 12rpx;
  border-radius: 22rpx;
  text-align: center;
  background: rgba(255, 255, 255, 0.08);
}

.hud-value {
  display: block;
  font-size: 30rpx;
  font-weight: 700;
}

.hud-label {
  display: block;
  margin-top: 8rpx;
  font-size: 20rpx;
  color: rgba(247, 248, 252, 0.74);
}

.question-panel,
.result-card,
.state-card,
.error-card,
.revive-card {
  margin-top: 22rpx;
}

.meta-row {
  display: flex;
  gap: 14rpx;
}

.meta-pill {
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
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
  margin-top: 22rpx;
  font-size: 24rpx;
  letter-spacing: 2rpx;
  color: rgba(17, 33, 59, 0.54);
  text-transform: uppercase;
}

.question-content {
  display: block;
  margin-top: 14rpx;
  font-size: 34rpx;
  line-height: 1.65;
  color: var(--cfa-ink);
}

.option-list {
  margin: 30rpx 0;
  display: grid;
  gap: 18rpx;
}

.option-item {
  display: flex;
  gap: 18rpx;
  align-items: flex-start;
  padding: 22rpx 20rpx;
  border-radius: 22rpx;
  border: 1px solid rgba(0, 45, 114, 0.1);
  background: rgba(255, 255, 255, 0.78);
}

.option-item.active {
  border-color: rgba(0, 196, 255, 0.68);
  background: rgba(0, 196, 255, 0.08);
  box-shadow: 0 12rpx 28rpx rgba(0, 134, 179, 0.12);
}

.option-key {
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: linear-gradient(145deg, #11213b, #00697c);
  color: #fff;
  text-align: center;
  line-height: 44rpx;
  font-size: 24rpx;
  font-weight: 700;
}

.option-text {
  flex: 1;
  font-size: 28rpx;
  line-height: 1.65;
}

.result-badge {
  display: inline-flex;
  padding: 10rpx 18rpx;
  border-radius: 999rpx;
  font-size: 22rpx;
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
  margin-top: 16rpx;
  font-size: 28rpx;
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
  gap: 16rpx;
  margin-top: 22rpx;
}

.action-btn {
  width: 100%;
}

.revive-title {
  font-size: 34rpx;
  font-weight: 700;
  color: #9a3c31;
}

.error-text {
  color: #a23d2f;
}
</style>
