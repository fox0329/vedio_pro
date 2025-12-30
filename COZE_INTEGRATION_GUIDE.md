# Coze平台集成指南

本指南将帮助你将视频音频移除API部署到云平台并集成到Coze。

## 部署选项

### 方案1: Render.com (推荐 - 免费)

Render提供免费的web服务，非常适合API部署。

#### 步骤:

1. **准备代码**
```bash
# 初始化git仓库
git init
git add .
git commit -m "Initial commit"

# 推送到GitHub
git remote add origin https://github.com/你的用户名/video-audio-remover.git
git push -u origin main
```

2. **部署到Render**
   - 访问 https://render.com
   - 注册/登录账号
   -点击 "New +" → "Web Service"
   - 连接你的GitHub仓库
   - 配置:
     - **Name**: video-audio-remover
     - **Runtime**: Python 3
     - **Build Command**: `pip install -r requirements-prod.txt`
     - **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
     - **Instance Type**: Free (免费套餐)
   - 点击 "Deploy"

3. **获取API地址**
   - 部署完成后，Render会提供一个URL，例如:
   - `https://video-audio-remover.onrender.com`

### 方案2: Railway.app

Railway是另一个优秀的部署平台。

#### 步骤:

1. 访问 https://railway.app
2. 点击 "New Project" → "Deploy from GitHub repo"
3. 选择你的仓库
4. Railway会自动检测Python项目
5. 添加环境变量 `PORT=8000`
6. 部署完成后获取URL

### 方案3: Fly.io

Fly.io提供全球部署。

#### 步骤:

1. 安装Fly CLI:
```bash
curl -L https://fly.io/install.sh | sh
```

2. 登录并部署:
```bash
fly login
fly launch
fly deploy
```

### 方案4: 使用内网穿透 (本地测试)

如果只想在本地测试，可以使用ngrok或Cloudflare Tunnel。

#### 使用ngrok:

1. 下载并安装ngrok: https://ngrok.com
2. 运行API:
```bash
python main.py
```

3. 在另一个终端运行ngrok:
```bash
ngrok http 8001
```

4. ngrok会提供一个公网URL，例如: `https://abc123.ngrok.io`

## Coze平台集成

### 方法1: 使用HTTP请求插件

1. **在Coze创建Bot**
   - 访问 https://www.coze.com
   - 创建新的Bot
   - 添加 "HTTP Request" 插件

2. **配置API调用**

在Bot的工作流中添加HTTP请求节点:

```json
{
  "method": "POST",
  "url": "https://你的API地址/remove-audio/",
  "headers": {
    "Content-Type": "multipart/form-data"
  },
  "body": {
    "type": "form-data",
    "fields": [
      {
        "name": "file",
        "value": "{{用户上传的视频文件}}"
      }
    ]
  }
}
```

3. **配置响应处理**

设置Bot接收返回的视频文件并提供给用户下载。

### 方法2: 创建Coze插件 (高级)

1. **创建插件清单**

在Coze开发者平台创建自定义插件，使用以下配置:

```yaml
name: "视频音频移除"
description: "从视频中移除音频轨道"
version: "1.0.0"
api:
  remove_audio:
    endpoint: "/remove-audio/"
    method: "POST"
    auth: none
    parameters:
      file:
        type: file
        required: true
        description: "要处理的视频文件"
    response:
      type: file
      description: "处理后的视频"
```

2. **在Bot中使用插件**

添加你的自定义插件到Bot，用户可以通过对话直接调用。

## 测试部署

部署后测试API是否正常工作:

```bash
# 测试健康检查
curl https://你的API地址/health

# 测试Coze配置
curl https://你的API地址/coze-manifest

# 测试视频处理
curl -X POST https://你的API地址/remove-audio/ \
  -F "file=@test_video.mp4" \
  --output output.mp4
```

## API端点说明

| 端点 | 方法 | 说明 |
|------|------|------|
| `/` | GET | API信息 |
| `/health` | GET | 健康检查 |
| `/coze-manifest` | GET | Coze集成配置 |
| `/remove-audio/` | POST | 移除视频音频 |
| `/docs` | GET | Swagger文档 |

## 注意事项

1. **文件大小限制**
   - 免费套餐通常有请求超时限制
   - 建议视频文件 < 100MB
   - 考虑添加文件大小验证

2. **并发处理**
   - 免费套餐通常只支持1个实例
   - 多个请求会排队处理

3. **安全性**
   - 生产环境应该添加API密钥验证
   - 限制CORS来源
   - 添加速率限制

4. **成本控制**
   - 监控使用量
   - 设置告警
   - 优化视频处理性能

## 更新CORS设置 (生产环境)

部署到生产环境后，更新main.py中的CORS设置:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://www.coze.com", "你的其他域名"],
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)
```

## 故障排查

### 问题: 部署失败
- 检查requirements.txt是否正确
- 确认所有依赖都能正常安装
- 查看部署日志

### 问题: API超时
- 视频文件太大
- 使用更大的实例类型
- 优化视频处理代码

### 问题: CORS错误
- 检查allow_origins设置
- 确认Coze域名已添加

## 支持的平台URL示例

- Render: `https://video-audio-remover.onrender.com`
- Railway: `https://video-audio-remover.up.railway.app`
- Fly.io: `https://video-audio-remover.fly.dev`

部署成功后，将你的URL替换到Coze配置中即可使用！
