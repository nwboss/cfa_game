# 运行说明

## 一键启动

在项目根目录执行：

```bash
chmod +x scripts/*.sh
./scripts/start_all.sh
```

或使用：

```bash
make dev
```

## 单独启动后端

```bash
./scripts/start_backend.sh
```

默认端口是 `8508`，可通过环境变量覆盖：

```bash
PORT=8600 ./scripts/start_backend.sh
```

## 单独启动前端

```bash
cd frontend
npm install
cd ..
./scripts/start_frontend.sh
```

## OpenAI 配置

如需启用真实 OpenAI：

```bash
export AI_PROVIDER=openai
export OPENAI_API_KEY=your_key
export OPENAI_MODEL=gpt-5-mini
./scripts/start_backend.sh
```
