"""
测试视频音频移除API的示例脚本
"""
import requests
from pathlib import Path


def test_remove_audio_api(video_path: str):
    """
    测试API接口

    参数:
        video_path: 视频文件的路径
    """
    url = "http://localhost:8000/remove-audio/"

    # 检查文件是否存在
    if not Path(video_path).exists():
        print(f"错误: 文件 '{video_path}' 不存在")
        return

    print(f"正在处理视频: {video_path}")
    print("请确保API服务已启动 (python main.py)")
    print("-" * 50)

    try:
        with open(video_path, "rb") as video_file:
            files = {"file": video_file}
            response = requests.post(url, files=files)

        if response.status_code == 200:
            output_filename = f"output_{Path(video_path).name}"
            with open(output_filename, "wb") as f:
                f.write(response.content)

            print(f"✅ 成功!")
            print(f"输出文件: {output_filename}")
            print(f"文件大小: {len(response.content) / 1024 / 1024:.2f} MB")
        else:
            print(f"❌ 错误: {response.status_code}")
            print(response.text)

    except requests.exceptions.ConnectionError:
        print("❌ 连接失败: 请确保API服务正在运行 (python main.py)")
    except Exception as e:
        print(f"❌ 错误: {str(e)}")


if __name__ == "__main__":
    # 使用示例: python test_api.py your_video.mp4
    import sys

    if len(sys.argv) < 2:
        print("使用方法: python test_api.py <视频文件路径>")
        print("示例: python test_api.py test_video.mp4")
    else:
        test_remove_audio_api(sys.argv[1])
