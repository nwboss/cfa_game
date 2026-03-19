# CFA Game

《富甲华尔街：CFA 修行路》是一个把 CFA 刷题体验做成 Roguelite + RPG 的学习游戏。玩家在“办公室”选择学科，进入“投行副本”答题，答对获得经验和金币，答错则扣除精神力并进入 AI 导师复盘。

当前版本已经支持：

- 10 个 CFA 学科接入游戏化题库
- 多用户档案创建与切换
- 办公室选科、连续闯关、战斗结算
- AI 解读与题目一键翻译成中文
- PDF 题库解析导入与题量统计展示

## 技术栈

- 前端：Vue 3 + Vite + uni-app 风格页面
- 后端：FastAPI + SQLAlchemy + SQLite
- AI：OpenAI Responses API
- 题库处理：Node.js + `tesseract.js` + PDF 文本/OCR 解析

## 项目结构

```text
app/                 FastAPI 后端
frontend/            前端页面与 API 调用
docs/                原始 PDF 与解析后题库
scripts/             启动脚本
tests/               测试
RUN.md               简版运行说明
```

## 本地运行

### 1. 安装依赖

后端：

```bash
pip install -r requirements.txt
```

前端：

```bash
cd frontend
npm install
cd ..
```

### 2. 启动项目

一键启动：

```bash
chmod +x scripts/*.sh
./scripts/start_all.sh
```

或分别启动：

```bash
./scripts/start_backend.sh
```

```bash
./scripts/start_frontend.sh
```

默认地址：

- 后端：`http://127.0.0.1:8508`
- 前端：`http://127.0.0.1:8509`

局域网访问时，前端会自动使用当前主机地址拼接后端 API。

## AI 配置

如果要启用真实 AI 解析与中文翻译，请先设置：

```bash
export AI_PROVIDER=openai
export OPENAI_API_KEY=your_key
export OPENAI_MODEL=gpt-5-mini
```

然后启动后端：

```bash
./scripts/start_backend.sh
```

如果没有配置 `OPENAI_API_KEY`，项目会退回 `mock` 模式：

- AI 解读仍可返回基础版内容
- 题目中文翻译会显示占位提示，不会生成正式翻译

## 题库导入

项目支持把 `docs/` 下的 CFA PDF 题目与答案解析成结构化 JSON，并在后端启动时自动导入 SQLite。

解析脚本：

```bash
node frontend/scripts/extract_cfa_bank.mjs
```

解析产物默认输出到：

- `docs/parsed/cfa_question_bank.json`
- `docs/parsed/*_questions.json`

## 当前实现范围

已完成：

- 游戏化首页与副本答题页
- 多学科题库接入
- 多用户登录台
- AI 解读页
- 一键翻译题目与选项

待继续优化：

- Boss 战与道具系统
- 更强的 OCR 命中率优化
- 微信小程序发布链路
- 桌面 / APK 安装包

## 发布建议

当前仓库最适合先部署为：

- 前端静态站点
- 后端云服务器 API

如果要上微信小程序，还需要把前端再收敛回标准 uni-app 小程序发布结构，并接入微信登录与合法域名配置。
