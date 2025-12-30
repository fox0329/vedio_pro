# 视频音频移除API

这是一个基于 FastAPI 的视频处理服务，可以从视频中移除音频轨道，同时保持原始分辨率不变。

## 功能特性

- ✅ 移除视频中的音频轨道
- ✅ 保持原始分辨率不变
- ✅ 支持多种视频格式（MP4, AVI, MOV等）
- ✅ 简单的 REST API 接口

## 安装步骤

### 1. 激活虚拟环境

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 安装 MoviePy 依赖

MoviePy 需要 ffmpeg。请确保系统已安装 ffmpeg：

**Windows:**
```bash
# 使用 chocolatey
choco install ffmpeg

# 或从官网下载: https://ffmpeg.org/download.html
```

**Linux:**
```bash
sudo apt-get install ffmpeg
```

**Mac:**
```bash
brew install ffmpeg
```

## 运行服务

```bash
python main.py
```

服务将在 http://localhost:8000 启动

## API 使用方法

### 端点: POST /remove-audio/

**请求示例 (curl):**
```bash
curl -X POST "http://localhost:8000/remove-audio/" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/your/video.mp4" \
  --output output_video.mp4
```

**Python 请求示例:**
```python
import requests

url = "http://localhost:8000/remove-audio/"
files = {"file": open("input_video.mp4", "rb")}
response = requests.post(url, files=files)

with open("output_video.mp4", "wb") as f:
    f.write(response.content)
```

**响应:**
- 成功：返回处理后的视频文件（无音频）
- 失败：返回 HTTP 错误和详细信息

## API 文档

启动服务后，访问以下地址查看交互式 API 文档：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 技术细节

- 使用 MoviePy 进行视频处理
- 不修改视频分辨率
- 使用 libx264 编码器
- 自动清理临时文件

## 注意事项

- 确保上传的是有效的视频文件
- 处理时间取决于视频大小和长度
- 建议用于中小型视频文件（<500MB）
