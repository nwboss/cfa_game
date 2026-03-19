<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="brand-block" @click="goHome">
        <span class="brand-kicker">Wall Street Ascendant</span>
        <strong class="brand-title">CFA 修行路</strong>
      </div>
      <nav class="topbar-actions">
        <button v-if="currentHash !== '#/'" class="ghost-btn topbar-btn" @click="goBackHome">返回办公室</button>
      </nav>
    </header>
    <component :is="currentView" />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from "vue";

import ExplainPage from "./pages/explain/index.vue";
import HomePage from "./pages/index/index.vue";
import QuizPage from "./pages/quiz/index.vue";

const currentHash = ref(window.location.hash || "#/");

function syncHash() {
  currentHash.value = window.location.hash || "#/";
}

function goHome() {
  window.location.hash = "#/";
}

function goBackHome() {
  goHome();
}

const currentView = computed(() => {
  if (currentHash.value.startsWith("#/quiz")) {
    return QuizPage;
  }
  if (currentHash.value.startsWith("#/explain")) {
    return ExplainPage;
  }
  return HomePage;
});

onMounted(() => {
  window.addEventListener("hashchange", syncHash);
});

onUnmounted(() => {
  window.removeEventListener("hashchange", syncHash);
});
</script>

<style lang="scss">
:root {
  --cfa-gold: #ffbe0b;
  --cfa-gold-soft: #ffe3a3;
  --cfa-blue: #0b2a5b;
  --cfa-blue-deep: #04112a;
  --cfa-ink: #0f1f3a;
  --cfa-paper: #f4f6fa;
  --cfa-card: rgba(255, 255, 255, 0.94);
  --cfa-border: rgba(11, 42, 91, 0.12);
}

html,
body,
#app {
  min-height: 100%;
}

body {
  margin: 0;
  background:
    radial-gradient(circle at top right, rgba(255, 190, 11, 0.16), transparent 26%),
    radial-gradient(circle at left top, rgba(0, 196, 255, 0.14), transparent 32%),
    linear-gradient(180deg, #f8fbff 0%, #edf2f9 100%);
  color: var(--cfa-ink);
  font-family: "Trebuchet MS", "Noto Serif SC", serif;
}

* {
  box-sizing: border-box;
}

view,
text {
  display: block;
}

button {
  font-family: inherit;
}

.page-shell {
  min-height: 100vh;
  padding: 20px 20px 32px;
  max-width: 960px;
  margin: 0 auto;
}

.app-shell {
  min-height: 100vh;
}

.topbar {
  position: relative;
  z-index: 20;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
  max-width: 960px;
  margin: 0 auto;
  padding: 18px 20px 0;
}

.brand-block {
  display: flex;
  flex-direction: column;
  cursor: pointer;
}

.brand-kicker {
  font-size: 11px;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: rgba(11, 42, 91, 0.55);
}

.brand-title {
  margin-top: 4px;
  font-size: 20px;
  color: var(--cfa-blue-deep);
}

.topbar-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.topbar-btn {
  min-height: 40px;
  padding: 0 16px;
}

.hero-card,
.content-card,
.explain-card,
.question-card {
  background: var(--cfa-card);
  border: 1px solid var(--cfa-border);
  border-radius: 20px;
  box-shadow: 0 16px 44px rgba(4, 17, 42, 0.08);
}

.primary-btn,
.ghost-btn {
  appearance: none;
  cursor: pointer;
}

.primary-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 52px;
  border-radius: 999px;
  background: linear-gradient(135deg, var(--cfa-gold) 0%, #f08a00 100%);
  color: #fffdf6;
  font-size: 18px;
  font-weight: 600;
  border: none;
}

.ghost-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 48px;
  border-radius: 999px;
  background: transparent;
  color: var(--cfa-blue);
  font-size: 16px;
  border: 1px solid rgba(11, 42, 91, 0.18);
}

@media (max-width: 720px) {
  .topbar {
    align-items: flex-start;
    flex-direction: column;
  }

  .topbar-actions {
    width: 100%;
  }

  .topbar-btn {
    width: 100%;
  }
}
</style>
