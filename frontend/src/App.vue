<script>
export default {
  onLaunch() {
    console.log("CFA AI Learner launched");
  },
};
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

page {
  background:
    radial-gradient(circle at top right, rgba(255, 190, 11, 0.16), transparent 26%),
    radial-gradient(circle at left top, rgba(0, 196, 255, 0.14), transparent 32%),
    linear-gradient(180deg, #f8fbff 0%, #edf2f9 100%);
  color: var(--cfa-ink);
  font-family: "Trebuchet MS", "Noto Serif SC", serif;
}

view,
text,
button {
  box-sizing: border-box;
}

.page-shell {
  min-height: 100vh;
  padding: 32rpx 28rpx 40rpx;
}

.hero-card,
.content-card,
.explain-card,
.question-card {
  background: var(--cfa-card);
  border: 1px solid var(--cfa-border);
  border-radius: 28rpx;
  box-shadow: 0 16rpx 44rpx rgba(4, 17, 42, 0.08);
}

.primary-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 88rpx;
  border-radius: 999rpx;
  background: linear-gradient(135deg, var(--cfa-gold) 0%, #f08a00 100%);
  color: #fffdf6;
  font-size: 30rpx;
  font-weight: 600;
  border: none;
}

.ghost-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 84rpx;
  border-radius: 999rpx;
  background: transparent;
  color: var(--cfa-blue);
  font-size: 28rpx;
  border: 1px solid rgba(11, 42, 91, 0.18);
}
</style>
