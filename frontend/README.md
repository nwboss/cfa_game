# CFA AI Learner Frontend

## 结构

- `src/pages/index/index.vue`: 首页
- `src/pages/quiz/index.vue`: 每日一练页
- `src/pages/explain/index.vue`: AI 解析页
- `src/api/*`: 接口调用封装
- `src/utils/request.ts`: `uni.request` 基础封装

## 当前能力

- 首页进入刷题流程
- 获取题目
- 提交答案
- 查看 AI 解析

## 后续建议

- 接入 `mp-html` 或 `towxml` 渲染 Markdown / LaTeX
- 将 `BASE_URL` 提到环境配置
- 接入微信登录换取真实 `openid`
