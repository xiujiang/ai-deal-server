# AI Deal Server - AI图像生成服务

基于 cursor-agent 的 AI 图像生成 Web 服务，支持通过提示词生成高质量图像。

## 功能特性

- 🎨 支持多种风格和尺寸的图像生成
- 🤖 使用 cursor-agent 进行智能提示词优化
- 🚀 异步任务处理，支持高并发
- 📝 完善的错误处理和日志记录
- 🔒 输入验证和安全控制

## 技术栈

- **后端框架**: FastAPI
- **AI 助手**: cursor-agent
- **图像生成**: OpenAI DALL-E 3
- **Python 版本**: 3.8+

## 项目结构

```
ai-deal-server/
├── app/                    # 主应用目录
│   ├── api/               # API 路由层
│   ├── services/           # 业务逻辑层
│   ├── utils/              # 工具函数
│   ├── config/             # 配置管理
│   ├── static/             # 静态文件
│   └── templates/          # HTML 模板
├── cursor_agent_scripts/   # cursor-agent 执行脚本
├── tests/                  # 测试文件
└── logs/                   # 日志目录
```

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd ai-deal-server
```

### 2. 创建虚拟环境

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，至少需要配置：

```env
OPENAI_API_KEY=your_openai_api_key_here
```

### 5. 安装 cursor-agent

确保已安装 cursor-agent：

```bash
curl https://cursor.com/install -fsS | bash
```

验证安装：

```bash
cursor-agent --version
```

## 运行服务

### 开发模式

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 生产模式

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

服务启动后，访问：

- API 文档: http://localhost:8000/docs
- 前端页面: http://localhost:8000/

## API 使用

### 提交生成任务

```bash
POST /api/generate
Content-Type: application/json

{
  "prompt": "一只可爱的小猫",
  "style": "anime",
  "size": "1024x1024",
  "quality": "standard"
}
```

### 查询任务状态

```bash
GET /api/status/{task_id}
```

### 获取任务结果

```bash
GET /api/result/{task_id}
```

## 配置说明

主要配置项在 `.env` 文件中：

- `OPENAI_API_KEY`: OpenAI API 密钥（必需）
- `CURSOR_AGENT_PATH`: cursor-agent 命令路径（默认: cursor-agent）
- `CURSOR_AGENT_MODEL`: cursor-agent 使用的模型（默认: gpt-4）
- `TASK_TIMEOUT`: 任务超时时间（秒，默认: 300）
- `LOG_LEVEL`: 日志级别（默认: INFO）

## 开发计划

- [x] 项目基础框架
- [ ] 核心服务层实现
- [ ] API 路由实现
- [ ] 前端界面开发
- [ ] cursor-agent 脚本实现
- [ ] 测试和优化

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

