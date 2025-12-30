from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from moviepy.editor import VideoFileClip
import os
import uuid
from pathlib import Path
import tempfile
import shutil

app = FastAPI(
    title="Video Audio Remover API",
    description="移除视频音频轨道的API服务，支持Coze平台集成",
    version="1.0.0"
)

# 添加CORS支持，允许从Coze平台访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该指定具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 使用临时目录以支持云平台部署
UPLOAD_DIR = Path(tempfile.gettempdir()) / "video_uploads"
OUTPUT_DIR = Path(tempfile.gettempdir()) / "video_outputs"
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)


@app.post("/remove-audio/")
async def remove_audio(file: UploadFile = File(...)):
    """
    移除视频中的音频轨道，保持原始分辨率不变

    参数:
        file: 上传的视频文件

    返回:
        处理后的视频文件（无音频）
    """
    # 验证文件类型
    if not file.content_type.startswith("video/"):
        raise HTTPException(status_code=400, detail="上传的文件必须是视频格式")

    # 生成唯一文件名
    file_id = str(uuid.uuid4())
    input_path = UPLOAD_DIR / f"{file_id}_{file.filename}"
    output_path = OUTPUT_DIR / f"{file_id}_no_audio_{file.filename}"

    try:
        # 保存上传的文件
        with open(input_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        # 处理视频：移除音频但保持分辨率不变
        video_clip = VideoFileClip(str(input_path))

        # 不设置 size 参数，保持原始分辨率
        # 直接移除音频
        video_without_audio = video_clip.without_audio()

        # 导出处理后的视频
        video_without_audio.write_videofile(
            str(output_path),
            codec='libx264',
            audio_codec=None,
            verbose=False,
            logger=None
        )

        # 关闭视频对象
        video_clip.close()
        video_without_audio.close()

        # 返回处理后的文件
        return FileResponse(
            path=str(output_path),
            media_type="video/mp4",
            filename=f"no_audio_{file.filename}",
            background=None  # 下载后删除文件
        )

    except Exception as e:
        # 清理临时文件
        if input_path.exists():
            input_path.unlink()
        if output_path.exists():
            output_path.unlink()

        raise HTTPException(status_code=500, detail=f"视频处理失败: {str(e)}")

    finally:
        # 清理上传的文件
        if input_path.exists():
            input_path.unlink()


@app.get("/")
async def root():
    return {
        "service": "视频音频移除API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "remove_audio": "/remove-audio/",
            "docs": "/docs"
        },
        "features": [
            "移除视频中的音频轨道",
            "保持原始分辨率不变",
            "支持多种视频格式",
            "支持Coze平台集成"
        ]
    }


@app.get("/health")
async def health_check():
    """健康检查端点，用于云平台监控"""
    return {
        "status": "healthy",
        "service": "video-audio-remover",
        "temp_dir": str(UPLOAD_DIR)
    }


@app.get("/coze-manifest")
async def coze_manifest():
    """
    Coze平台集成配置
    访问此端点获取Coze插件的配置信息
    """
    return {
        "manifest": {
            "name": "视频音频移除",
            "description": "从视频中移除音频轨道，保持原始分辨率",
            "version": "1.0.0",
            "author": "Video Processing API",
            "api_endpoints": [
                {
                    "name": "remove_audio",
                    "url": "/remove-audio/",
                    "method": "POST",
                    "description": "移除视频音频",
                    "parameters": [
                        {
                            "name": "file",
                            "type": "file",
                            "required": True,
                            "description": "要处理的视频文件"
                        }
                    ],
                    "response": {
                        "type": "file",
                        "description": "处理后的视频文件（无音频）"
                    }
                }
            ]
        },
        "integration_guide": {
            "base_url": "你的部署域名",
            "example_usage": "发送POST请求到 /remove-audio/ 并附带视频文件"
        }
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8001))  # 支持云平台的环境变量
    uvicorn.run(app, host="0.0.0.0", port=port)
