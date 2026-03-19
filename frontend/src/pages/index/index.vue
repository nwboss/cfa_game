<template>
  <view class="page-shell home-page">
    <view class="hero-card command-card">
      <text class="eyebrow">Wall Street Ascendant</text>
      <text class="title">富甲华尔街：CFA 修行路</text>
      <text class="subtitle">
        在办公室选择学科，闯入投行副本刷题升级。每一道题，都是你的金融帝国地基。
      </text>

      <view v-if="dashboard" class="profile-grid">
        <view class="profile-chip">
          <text class="profile-value">Lv.{{ dashboard.profile.level }}</text>
          <text class="profile-label">{{ dashboard.profile.title }}</text>
        </view>
        <view class="profile-chip">
          <text class="profile-value">{{ dashboard.profile.xp }}</text>
          <text class="profile-label">经验值</text>
        </view>
        <view class="profile-chip">
          <text class="profile-value">{{ dashboard.profile.gold }}</text>
          <text class="profile-label">金币</text>
        </view>
        <view class="profile-chip">
          <text class="profile-value">{{ dashboard.profile.accuracy }}%</text>
          <text class="profile-label">命中率</text>
        </view>
      </view>
    </view>

    <view class="content-card arc-card">
      <text class="section-title">本轮修行主线</text>
      <text class="arc-copy">{{ dashboard?.current_arc || "正在载入主线..." }}</text>
      <text class="arc-copy subtle">基础版先实现办公室选科、副本答题、战斗结算和 AI 导师复盘。</text>
    </view>

    <view class="content-card subject-card">
      <text class="section-title">办公室选科</text>
      <view v-if="loading" class="state-box">
        <text class="state-text">正在同步你的角色档案...</text>
      </view>
      <view v-else class="subject-list">
        <view
          v-for="subject in dashboard?.subjects || []"
          :key="subject.key"
          class="subject-item"
          :class="{ recommended: subject.recommended }"
          @click="goToQuiz(subject.key)"
        >
          <view class="subject-head">
            <text class="subject-name">{{ subject.name }}</text>
            <text v-if="subject.recommended" class="subject-tag">推荐</text>
          </view>
          <text class="subject-stat">{{ subject.stat_name }}</text>
          <text class="subject-copy">{{ subject.description }}</text>
          <text class="subject-meta">
            已答 {{ subject.answered }} 题 ｜ 正确 {{ subject.correct }} 题 ｜ 命中率 {{ subject.accuracy }}%
          </text>
          <button class="primary-btn subject-btn">进入副本</button>
        </view>
      </view>
    </view>

    <view v-if="errorMessage" class="content-card error-card">
      <text class="error-text">{{ errorMessage }}</text>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { onShow } from "@dcloudio/uni-app";

import { fetchGameDashboard } from "../../api/game";
import type { GameDashboard } from "../../types/api";

const DEMO_USER_ID = "miniapp-demo-user";

const loading = ref(false);
const dashboard = ref<GameDashboard | null>(null);
const errorMessage = ref("");

async function loadDashboard() {
  loading.value = true;
  errorMessage.value = "";

  try {
    dashboard.value = await fetchGameDashboard(DEMO_USER_ID);
  } catch (error) {
    errorMessage.value = "角色档案加载失败，请确认后端服务已启动。";
    console.error(error);
  } finally {
    loading.value = false;
  }
}

function goToQuiz(subject: string) {
  uni.navigateTo({
    url: `/pages/quiz/index?subject=${subject}`,
  });
}

onShow(() => {
  loadDashboard();
});
</script>

<style scoped lang="scss">
.command-card {
  padding: 34rpx 30rpx;
  position: relative;
  overflow: hidden;
  background:
    linear-gradient(145deg, rgba(5, 17, 49, 0.98) 0%, rgba(10, 46, 100, 0.96) 55%, rgba(0, 173, 181, 0.28) 100%);
  color: #fffaf0;
}

.command-card::after {
  content: "";
  position: absolute;
  inset: auto -40rpx -70rpx auto;
  width: 280rpx;
  height: 280rpx;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255, 196, 61, 0.38), transparent 65%);
}

.eyebrow {
  display: block;
  font-size: 22rpx;
  letter-spacing: 3rpx;
  text-transform: uppercase;
  color: rgba(164, 229, 255, 0.8);
}

.title {
  display: block;
  margin-top: 16rpx;
  font-size: 54rpx;
  line-height: 1.12;
  font-weight: 700;
}

.subtitle {
  display: block;
  margin-top: 20rpx;
  font-size: 28rpx;
  line-height: 1.75;
  color: rgba(245, 249, 255, 0.88);
}

.profile-grid {
  margin-top: 30rpx;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 18rpx;
}

.profile-chip {
  padding: 20rpx;
  border-radius: 24rpx;
  background: rgba(255, 255, 255, 0.09);
  border: 1px solid rgba(90, 202, 255, 0.14);
  backdrop-filter: blur(8px);
}

.profile-value {
  display: block;
  font-size: 32rpx;
  font-weight: 700;
}

.profile-label {
  display: block;
  margin-top: 8rpx;
  font-size: 22rpx;
  color: rgba(241, 246, 255, 0.78);
}

.arc-card,
.subject-card,
.error-card {
  margin-top: 24rpx;
  padding: 28rpx;
}

.section-title {
  display: block;
  font-size: 34rpx;
  font-weight: 700;
  color: var(--cfa-blue);
}

.arc-copy {
  display: block;
  margin-top: 14rpx;
  font-size: 27rpx;
  line-height: 1.7;
}

.arc-copy.subtle {
  color: rgba(17, 33, 59, 0.68);
}

.subject-list {
  display: grid;
  gap: 18rpx;
  margin-top: 22rpx;
}

.subject-item {
  padding: 24rpx;
  border-radius: 24rpx;
  background:
    linear-gradient(160deg, rgba(255, 255, 255, 0.98), rgba(242, 248, 255, 0.92));
  border: 1px solid rgba(0, 45, 114, 0.1);
}

.subject-item.recommended {
  border-color: rgba(255, 184, 0, 0.5);
  box-shadow: 0 14rpx 32rpx rgba(255, 184, 0, 0.12);
}

.subject-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16rpx;
}

.subject-name {
  font-size: 30rpx;
  font-weight: 700;
}

.subject-tag {
  padding: 8rpx 16rpx;
  border-radius: 999rpx;
  background: rgba(255, 184, 0, 0.12);
  color: #9a6b00;
  font-size: 22rpx;
  font-weight: 700;
}

.subject-stat,
.subject-copy,
.subject-meta,
.state-text,
.error-text {
  display: block;
  margin-top: 10rpx;
  font-size: 25rpx;
  line-height: 1.7;
}

.subject-stat {
  color: #00758d;
  font-weight: 700;
}

.subject-meta {
  color: rgba(17, 33, 59, 0.68);
}

.subject-btn {
  margin-top: 20rpx;
}

.error-text {
  color: #a23d2f;
}
</style>
