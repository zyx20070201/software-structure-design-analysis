# Synapse-Link 可运行包说明

这是 Synapse-Link 的比赛可运行包，由阿里云线上服务器项目快照整理而来。

## 一、推荐直接访问线上演示

阿里云服务器会保持开启，评委可以直接访问线上版本：

- 线上地址：`http://118.178.121.167:8080/`
- 演示用户：`demo`
- 演示密码：`Zyx070201`

线上版本已切换并验证讯飞星火 LLM 可正常使用。

## 二、本地运行方式

评委也可以把本目录复制到常规 Node.js 环境中运行。

环境要求：

- Node.js 18 或更高版本
- npm
- 可访问外网，用于首次安装 npm 依赖和调用 LLM API

一键启动：

```bash
cd Synapse-Link-runnable-package
chmod +x start.sh
./start.sh
```

Windows 环境也可以双击或在 PowerShell/CMD 中运行：

```powershell
cd Synapse-Link-runnable-package
.\start.bat
```

启动后访问：

```text
http://localhost:8080
```

登录账号：

```text
用户名：demo
密码：Zyx070201
```

`start.sh` / `start.bat` 会自动完成：

- 检查 Node.js / npm；
- 如缺少后端依赖则执行 `npm install`；
- 执行 `npx prisma generate`；
- 启动后端服务 `http://127.0.0.1:3001`；
- 启动前端静态网关 `http://localhost:8080`；
- 将 `/api/*` 和 `/health` 自动代理到后端。

## 三、核心运行入口

- 后端入口：`backend/src/index.ts`
- 后端启动命令：`cd backend && npm install && npx prisma generate && npm start`
- 前端静态产物：`frontend/dist`
- 前端网关入口：`scripts/production-gateway.mjs`
- 本地访问端口：`8080`
- 后端默认端口：`3001`

## 四、环境配置说明

真实线上环境配置已保留在：

- `backend/.env`
- `backend/.env.local`

当前 LLM 配置采用 OpenAI 兼容接口接入讯飞星火 Ultra-32K：

```env
OPENAI_BASE_URL=https://spark-api-open.xf-yun.com/v1
OPENAI_API_MODE=chat_completions
OPENAI_MODEL=4.0Ultra
AI_PLANNER_MODEL=4.0Ultra
AI_TERMINAL_MODEL=4.0Ultra
```

`OPENAI_API_KEY` 等真实 API Key 已按比赛要求保留在 `backend/.env` / `backend/.env.local` 中，未脱敏。请勿上传到公开 GitHub 仓库或公开网盘。

## 五、数据和模型相关文件

本包包含：

- `backend/prisma/dev.db`：SQLite 数据库快照，包含演示账号和业务数据。
- `backend/uploads/`：上传资料、预览文件和运行数据。
- `backend/uploads.zip`：上传数据备份压缩包。
- `docs/`：项目文档、截图、说明材料。
- `outputs/`：LLM 演示与数据生成输出。
- `presenton_data/`：演示 PPT 相关数据。
- `services/faster-whisper-asr/`：语音识别辅助服务源码和启动脚本。
- `docker-compose.judge0.yml`、`judge0.conf`：Judge0 代码执行服务相关配置。
- `deploy/`：服务器部署脚本。

## 六、可选 GPU / AutoDL 增强服务说明

项目中少数增强功能曾通过 AutoDL GPU 服务或 SSH tunnel 提供，例如向量检索、Embedding、Reranker、视频分析、课程知识图谱生成等。这些能力属于可选增强项，不是系统主流程的必需条件。

主评审建议优先使用阿里云线上演示或本地可运行包：

- 阿里云线上地址：`http://118.178.121.167:8080/`
- 演示用户：`demo`
- 演示密码：`Zyx070201`

如果评委需要复现 GPU 增强服务，可使用项目方提供的 AutoDL 临时子账号登录并启动对应实例。该账号仅用于本次比赛评审，余额较小，不承载个人主账号资产。

AutoDL 临时子账号：

```text
账号：demo@d508b3cc498bb505
密码：Zyx070201
```

若 AutoDL 平台触发短信验证码、实例未开启或余额不足，不影响核心系统演示。

相关本地转发端口配置保留在 `backend/.env` 中：

- Qdrant: `127.0.0.1:16333`
- Embedding: `127.0.0.1:18000`
- Reranker: `127.0.0.1:18001`
- Video Analysis: `127.0.0.1:18100`
- AI Course KG: `127.0.0.1:18101`
- faster-whisper ASR: `127.0.0.1:18765`

AutoDL 账号信息请以比赛提交备注或单独说明提供，避免把平台登录密码散落在公开材料中。

## 七、没有内置的大体积运行时目录

为避免提交包过大，本包未内置以下运行时依赖目录：

- `backend/node_modules/`
- `frontend/node_modules/`
- `services/faster-whisper-asr/.venv/`
- 历史 `backups/`

这些目录可以在评审环境中通过依赖安装恢复，不影响源码完整性。

## 八、重新构建前端

本包已包含 `frontend/dist`，通常不需要重新构建。若需要重新构建：

```bash
cd frontend
npm install
npm run build
```

然后回到项目根目录执行：

```bash
node scripts/production-gateway.mjs
```

## 九、备注

本项目是 Web + 多智能体 AI 应用，不是单个 `.exe` 文件。对于比赛提交口径，本目录可作为“可执行/可运行包”：包含运行入口、真实环境配置、数据库、前端构建产物、部署配置和一键启动脚本。
