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
          <text class="profile-value">{{ dashboard.profile.display_name }}</text>
          <text class="profile-label">{{ dashboard.profile.title }}</text>
        </view>
        <view class="profile-chip">
          <text class="profile-value">Lv.{{ dashboard.profile.level }}</text>
          <text class="profile-label">角色等级</text>
        </view>
        <view class="profile-chip">
          <text class="profile-value">{{ dashboard.profile.xp }}</text>
          <text class="profile-label">经验值</text>
        </view>
        <view class="profile-chip">
          <text class="profile-value">{{ dashboard.profile.gold }}</text>
          <text class="profile-label">金币</text>
        </view>
      </view>
    </view>

    <view class="content-card account-card">
      <text class="section-title">交易员登录台</text>
      <text class="arc-copy">
        当前档案：{{ currentUser?.display_name || "未登录" }}
        <text v-if="dashboard">｜ 命中率 {{ dashboard.profile.accuracy }}%</text>
      </text>

      <view class="account-actions">
        <input
          v-model="newDisplayName"
          class="name-input"
          maxlength="24"
          placeholder="输入昵称，创建新交易员"
        />
        <button class="primary-btn account-btn" :disabled="loginLoading" @click="createUser">
          {{ loginLoading ? "登录中..." : "创建并登录" }}
        </button>
      </view>

      <view v-if="users.length" class="user-list">
        <view
          v-for="user in users"
          :key="user.user_id"
          class="user-item"
          :class="{ active: user.user_id === currentUser?.user_id }"
        >
          <view class="user-copy">
            <text class="user-name">{{ user.display_name }}</text>
            <text class="user-meta">{{ user.user_id }}</text>
          </view>
          <button
            class="ghost-btn switch-btn"
            :disabled="user.user_id === currentUser?.user_id || loginLoading"
            @click="switchUser(user.user_id)"
          >
            {{ user.user_id === currentUser?.user_id ? "当前档案" : "切换" }}
          </button>
        </view>
      </view>
    </view>

    <view class="content-card arc-card">
      <text class="section-title">本轮修行主线</text>
      <text class="arc-copy">{{ dashboard?.current_arc || "正在载入主线..." }}</text>
      <text class="arc-copy subtle">十大科目都已经接入办公室选科，可以按薄弱科目逐条推进。</text>
      <button
        v-if="recommendedSubject"
        class="ghost-btn quick-start-btn"
        @click="goToQuiz(recommendedSubject.key)"
      >
        从推荐学科 {{ recommendedSubject.name }} 开始
      </button>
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
          <view class="progress-strip">
            <view class="progress-fill" :style="{ width: `${Math.min(subject.accuracy, 100)}%` }" />
          </view>
          <text class="subject-meta">
            题库 {{ subject.total_questions }} 题 ｜ 已答 {{ subject.answered }} 题 ｜ 正确 {{ subject.correct }} 题 ｜ 命中率 {{ subject.accuracy }}%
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
import { computed } from "vue";
import { onMounted, ref } from "vue";

import { fetchGameDashboard } from "../../api/game";
import { fetchUsers, loginUser } from "../../api/user";
import type { GameDashboard, UserProfile } from "../../types/api";
import { getActiveUserId, setActiveUserId, syncActiveUser } from "../../utils/user";

const loading = ref(false);
const loginLoading = ref(false);
const dashboard = ref<GameDashboard | null>(null);
const errorMessage = ref("");
const users = ref<UserProfile[]>([]);
const currentUser = ref<UserProfile | null>(null);
const newDisplayName = ref("");
const recommendedSubject = computed(
  () => dashboard.value?.subjects.find((item) => item.recommended) || null,
);

async function loadDashboard() {
  if (!currentUser.value) {
    dashboard.value = null;
    return;
  }

  loading.value = true;
  errorMessage.value = "";

  try {
    dashboard.value = await fetchGameDashboard(currentUser.value.user_id);
  } catch (error) {
    errorMessage.value = "角色档案加载失败，请确认后端服务已启动。";
    console.error(error);
  } finally {
    loading.value = false;
  }
}

function goToQuiz(subject: string) {
  if (!currentUser.value) {
    errorMessage.value = "请先创建或切换一个交易员档案。";
    return;
  }
  uni.navigateTo({
    url: `/pages/quiz/index?subject=${subject}`,
  });
}

async function refreshUsers() {
  users.value = await fetchUsers();
  currentUser.value = syncActiveUser(users.value);
}

async function createUser() {
  loginLoading.value = true;
  errorMessage.value = "";
  try {
    const profile = await loginUser({
      display_name: newDisplayName.value.trim() || "新交易员",
    });
    setActiveUserId(profile.user_id);
    newDisplayName.value = "";
    await refreshUsers();
    await loadDashboard();
  } catch (error) {
    errorMessage.value = "创建档案失败，请稍后重试。";
    console.error(error);
  } finally {
    loginLoading.value = false;
  }
}

async function switchUser(userId: string) {
  loginLoading.value = true;
  errorMessage.value = "";
  try {
    const profile = await loginUser({ user_id: userId });
    setActiveUserId(profile.user_id);
    await refreshUsers();
    await loadDashboard();
  } catch (error) {
    errorMessage.value = "切换档案失败，请稍后重试。";
    console.error(error);
  } finally {
    loginLoading.value = false;
  }
}

async function bootstrap() {
  try {
    await refreshUsers();
    if (!currentUser.value) {
      const storedUserId = getActiveUserId();
      const profile = await loginUser(
        storedUserId
          ? { user_id: storedUserId, display_name: "回归交易员" }
          : { display_name: "新交易员" },
      );
      setActiveUserId(profile.user_id);
      await refreshUsers();
    }
    await loadDashboard();
  } catch (error) {
    errorMessage.value = "登录台初始化失败，请确认后端服务已启动。";
    console.error(error);
  }
}

onMounted(() => {
  bootstrap();
});

window.__CFA_DEBUG_STATE__ = {
  screen: "office",
  selectedArc: "dashboard",
};
</script>

<style scoped lang="scss">
.command-card {
  padding: 34px 30px;
  position: relative;
  overflow: hidden;
  background:
    linear-gradient(145deg, rgba(5, 17, 49, 0.98) 0%, rgba(10, 46, 100, 0.96) 55%, rgba(0, 173, 181, 0.28) 100%);
  color: #fffaf0;
}

.command-card::after {
  content: "";
  position: absolute;
  inset: auto -40px -70px auto;
  width: 280px;
  height: 280px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(255, 196, 61, 0.38), transparent 65%);
}

.eyebrow {
  display: block;
  font-size: 14px;
  letter-spacing: 3px;
  text-transform: uppercase;
  color: rgba(164, 229, 255, 0.8);
}

.title {
  display: block;
  margin-top: 16px;
  font-size: 36px;
  line-height: 1.12;
  font-weight: 700;
}

.subtitle {
  display: block;
  margin-top: 20px;
  font-size: 18px;
  line-height: 1.75;
  color: rgba(245, 249, 255, 0.88);
}

.profile-grid {
  margin-top: 30px;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 18px;
}

.profile-chip {
  padding: 20px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.09);
  border: 1px solid rgba(90, 202, 255, 0.14);
  backdrop-filter: blur(8px);
}

.profile-value {
  display: block;
  font-size: 24px;
  font-weight: 700;
}

.profile-label {
  display: block;
  margin-top: 8px;
  font-size: 14px;
  color: rgba(241, 246, 255, 0.78);
}

.arc-card,
.account-card,
.subject-card,
.error-card {
  margin-top: 24px;
  padding: 28px;
}

.section-title {
  display: block;
  font-size: 24px;
  font-weight: 700;
  color: var(--cfa-blue);
}

.arc-copy {
  display: block;
  margin-top: 14px;
  font-size: 17px;
  line-height: 1.7;
}

.arc-copy.subtle {
  color: rgba(17, 33, 59, 0.68);
}

.quick-start-btn {
  margin-top: 18px;
  padding: 0 20px;
  width: fit-content;
}

.account-actions {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 14px;
  margin-top: 18px;
}

.name-input {
  width: 100%;
  min-height: 48px;
  padding: 0 16px;
  border-radius: 16px;
  border: 1px solid rgba(0, 45, 114, 0.12);
  background: rgba(245, 248, 255, 0.95);
  font-size: 16px;
}

.account-btn {
  min-width: 140px;
}

.user-list {
  display: grid;
  gap: 14px;
  margin-top: 18px;
}

.user-item {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto;
  gap: 14px;
  align-items: center;
  padding: 18px;
  border-radius: 20px;
  background: rgba(11, 42, 91, 0.04);
  border: 1px solid rgba(11, 42, 91, 0.08);
}

.user-item.active {
  border-color: rgba(255, 184, 0, 0.5);
  box-shadow: 0 10px 26px rgba(255, 184, 0, 0.1);
}

.user-name,
.user-meta {
  display: block;
}

.user-name {
  font-size: 18px;
  font-weight: 700;
}

.user-meta {
  margin-top: 6px;
  font-size: 13px;
  color: rgba(17, 33, 59, 0.56);
  word-break: break-all;
}

.switch-btn {
  padding: 0 18px;
}

.subject-list {
  display: grid;
  gap: 18px;
  margin-top: 22px;
}

.subject-item {
  padding: 24px;
  border-radius: 24px;
  background:
    linear-gradient(160deg, rgba(255, 255, 255, 0.98), rgba(242, 248, 255, 0.92));
  border: 1px solid rgba(0, 45, 114, 0.1);
}

.subject-item.recommended {
  border-color: rgba(255, 184, 0, 0.5);
  box-shadow: 0 14px 32px rgba(255, 184, 0, 0.12);
}

.subject-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.subject-name {
  font-size: 20px;
  font-weight: 700;
}

.subject-tag {
  padding: 8px 16px;
  border-radius: 999px;
  background: rgba(255, 184, 0, 0.12);
  color: #9a6b00;
  font-size: 14px;
  font-weight: 700;
}

.subject-stat,
.subject-copy,
.subject-meta,
.state-text,
.error-text {
  display: block;
  margin-top: 10px;
  font-size: 16px;
  line-height: 1.7;
}

.subject-stat {
  color: #00758d;
  font-weight: 700;
}

.subject-meta {
  color: rgba(17, 33, 59, 0.68);
}

.progress-strip {
  position: relative;
  overflow: hidden;
  margin-top: 14px;
  height: 10px;
  border-radius: 999px;
  background: rgba(11, 42, 91, 0.08);
}

.progress-fill {
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, #00b4d8, #ffbe0b);
}

.subject-btn {
  margin-top: 20px;
}

.error-text {
  color: #a23d2f;
}

@media (max-width: 720px) {
  .profile-grid {
    grid-template-columns: 1fr;
  }

  .quick-start-btn {
    width: 100%;
  }
}
</style>
