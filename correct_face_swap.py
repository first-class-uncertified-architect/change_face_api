#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
正确的AI视频换脸工具 - 使用免费文件托管服务
"""

import requests
import time
import json
import os
import base64
from typing import Optional


class CorrectFaceSwap:
    """正确的Vmodel视频换脸客户端"""
    
    def __init__(self, api_token: str):
        self.api_token = api_token
        self.base_url = "https://api.vmodel.ai/api"
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }
        # 视频换脸模型版本ID
        self.video_swap_version = "537e83f7ed84751dc56aa80fb2391b07696c85a49967c72c64f002a0ca2bb224"
    
    def check_credits(self) -> dict:
        """步骤1: 检查账户余额"""
        print("📊 检查账户余额...")
        url = f"{self.base_url}/users/v1/account/credits/left"
        
        try:
            response = requests.post(url, headers=self.headers, json={})
            response.raise_for_status()
            result = response.json()
            print(f"✅ 余额检查完成")
            return result
        except Exception as e:
            print(f"❌ 检查余额失败: {e}")
            return {}
    
    def upload_to_imgur(self, file_path: str) -> Optional[str]:
        """上传图片到Imgur获取公开URL"""
        print(f"📤 上传图片到Imgur: {os.path.basename(file_path)}")
        
        if not os.path.exists(file_path):
            print(f"❌ 文件不存在: {file_path}")
            return None
        
        # Imgur API (匿名上传)
        url = "https://api.imgur.com/3/image"
        headers = {"Authorization": "Client-ID 546c25a59c58ad7"}
        
        try:
            with open(file_path, 'rb') as f:
                files = {'image': f}
                response = requests.post(url, headers=headers, files=files)
                response.raise_for_status()
                
                result = response.json()
                if result.get("success"):
                    image_url = result["data"]["link"]
                    print(f"✅ 图片上传成功: {image_url}")
                    return image_url
                else:
                    print(f"❌ Imgur上传失败: {result.get('data', {}).get('error', '未知错误')}")
                    return None
                    
        except Exception as e:
            print(f"❌ 上传到Imgur时出错: {e}")
            return None
    
    def upload_to_fileio(self, file_path: str) -> Optional[str]:
        """上传文件到File.io获取公开URL"""
        print(f"📤 上传文件到File.io: {os.path.basename(file_path)}")
        
        if not os.path.exists(file_path):
            print(f"❌ 文件不存在: {file_path}")
            return None
        
        url = "https://file.io"
        
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                # 增加超时时间和重试
                response = requests.post(url, files=files, timeout=60)
                response.raise_for_status()
                
                result = response.json()
                if result.get("success"):
                    file_url = result["link"]
                    print(f"✅ 文件上传成功: {file_url}")
                    return file_url
                else:
                    print(f"❌ File.io上传失败: {result.get('error', '未知错误')}")
                    return None
                    
        except Exception as e:
            print(f"❌ 上传到File.io时出错: {e}")
            return None
    
    def upload_to_0x0(self, file_path: str) -> Optional[str]:
        """上传文件到0x0.st获取公开URL（备选方案）"""
        print(f"📤 上传文件到0x0.st: {os.path.basename(file_path)}")
        
        if not os.path.exists(file_path):
            print(f"❌ 文件不存在: {file_path}")
            return None
        
        url = "https://0x0.st"
        
        try:
            with open(file_path, 'rb') as f:
                files = {'file': f}
                response = requests.post(url, files=files, timeout=60)
                response.raise_for_status()
                
                # 0x0.st返回的是纯文本URL
                file_url = response.text.strip()
                if file_url.startswith('https://'):
                    print(f"✅ 文件上传成功: {file_url}")
                    return file_url
                else:
                    print(f"❌ 0x0.st上传失败: 无效响应")
                    return None
                    
        except Exception as e:
            print(f"❌ 上传到0x0.st时出错: {e}")
            return None
    
    def upload_video_with_fallback(self, video_path: str) -> Optional[str]:
        """尝试多个服务上传视频文件"""
        print("🔄 尝试上传视频文件...")
        
        # 方案1: File.io
        video_url = self.upload_to_fileio(video_path)
        if video_url:
            return video_url
        
        print("⚠️  File.io失败，尝试0x0.st...")
        
        # 方案2: 0x0.st
        video_url = self.upload_to_0x0(video_path)
        if video_url:
            return video_url
        
        print("❌ 所有视频上传服务都失败了")
        return None
    
    def create_task(self, image_url: str, video_url: str) -> Optional[str]:
        """步骤2: 创建换脸任务（使用公开URL）"""
        print("🚀 创建换脸任务...")
        
        # 按照官方curl格式创建任务
        url = f"{self.base_url}/tasks/v1/create"
        payload = {
            "version": self.video_swap_version,
            "input": {
                "target": image_url,
                "source": video_url,
                "disable_safety_checker": True
            }
        }
        
        print(f"📤 请求数据: {json.dumps(payload, indent=2)}")
        
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            print(f"📥 响应数据: {json.dumps(result, indent=2)}")
            
            if result.get("code") == 200:
                task_id = result["result"]["task_id"]
                task_cost = result["result"].get("task_cost", 0)
                print(f"✅ 任务创建成功! ID: {task_id}, 消耗: {task_cost} 积分")
                return task_id
            else:
                print(f"❌ 任务创建失败: {result.get('message', '未知错误')}")
                return None
                
        except Exception as e:
            print(f"❌ 创建任务时出错: {e}")
            return None
    
    def get_task_result(self, task_id: str) -> Optional[dict]:
        """步骤3: 获取任务结果"""
        print("⏳ 获取任务结果...")
        url = f"{self.base_url}/tasks/v1/get/{task_id}"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            result = response.json()
            if result.get("code") == 200:
                task_data = result["result"]
                status = task_data.get("status")
                
                print(f"📊 任务状态: {status}")
                
                if status == "succeeded":
                    print("✅ 任务完成成功!")
                    return task_data
                elif status == "failed":
                    error = task_data.get("error", "未知错误")
                    print(f"❌ 任务失败: {error}")
                    return None
                elif status in ["starting", "processing"]:
                    # 显示进度
                    predict_time = task_data.get("predict_time", 0)
                    total_time = task_data.get("total_time", 0)
                    if total_time > 0:
                        progress = (predict_time / total_time) * 100
                        print(f"📈 处理进度: {progress:.1f}%")
                    return None  # 继续等待
                else:
                    print(f"⏸️  任务状态: {status}")
                    return None
            else:
                print(f"❌ 获取任务状态失败: {result.get('message', '未知错误')}")
                return None
                
        except Exception as e:
            print(f"❌ 获取任务结果时出错: {e}")
            return None
    
    def wait_for_completion(self, task_id: str, max_wait: int = 600) -> Optional[dict]:
        """等待任务完成"""
        print("⏰ 等待任务完成...")
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            result = self.get_task_result(task_id)
            
            if result is not None:
                return result
            
            print("⏳ 等待中...")
            time.sleep(10)  # 等待10秒后再次检查
        
        print("⏰ 等待超时")
        return None
    
    def download_result(self, url: str, filename: str) -> bool:
        """下载结果文件"""
        print(f"📥 下载结果: {filename}")
        
        try:
            response = requests.get(url, headers=self.headers, stream=True)
            response.raise_for_status()
            
            with open(filename, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"✅ 下载完成: {filename}")
            return True
            
        except Exception as e:
            print(f"❌ 下载失败: {e}")
            return False
    
    def face_swap(self, image_path: str, video_path: str, output_file: str = "result.mp4") -> bool:
        """完整的换脸流程"""
        print("🎬 开始AI视频换脸")
        print("=" * 50)
        
        # 步骤1: 检查余额
        credits = self.check_credits()
        if credits:
            print(f"💰 账户信息: {json.dumps(credits, indent=2, ensure_ascii=False)}")
        
        # 步骤2: 上传文件到免费托管服务获取URL
        print("📤 上传文件到免费托管服务...")
        
        # 上传图片到Imgur
        image_url = self.upload_to_imgur(image_path)
        if not image_url:
            print("❌ 图片上传失败")
            return False
        
        # 上传视频（使用备选方案）
        video_url = self.upload_video_with_fallback(video_path)
        if not video_url:
            print("❌ 视频上传失败")
            return False
        
        # 步骤3: 使用URL创建任务
        task_id = self.create_task(image_url, video_url)
        if not task_id:
            return False
        
        # 步骤4: 等待完成并获取结果
        result = self.wait_for_completion(task_id)
        if not result:
            return False
        
        # 步骤5: 下载结果
        output_urls = result.get("output", [])
        if not output_urls:
            print("❌ 没有找到输出结果")
            return False
        
        success = self.download_result(output_urls[0], output_file)
        if success:
            print("🎉 换脸成功完成!")
            print(f"📁 结果文件: {os.path.abspath(output_file)}")
            return True
        else:
            print("❌ 下载结果失败")
            return False


def main():
    """主函数"""
    # API Token
    API_TOKEN = "fWDvtDqMBO1AZ-9CkKzrNFcpPV5hr_bJYlV4ZYBL5cbD01VYds9NJ7jjPm7O7T_f6z7FYpD3oIGCw5TnaJghrQ=="
    
    # 文件路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_dir = os.path.join(current_dir, "test")
    image_path = os.path.join(test_dir, "1.png")
    video_path = os.path.join(test_dir, "数字人.mp4")
    output_file = "face_swap_result.mp4"
    
    print(f"📁 图片: {image_path}")
    print(f"🎥 视频: {video_path}")
    print(f"💾 输出: {output_file}")
    print()
    
    # 创建客户端并执行换脸
    client = CorrectFaceSwap(API_TOKEN)
    success = client.face_swap(image_path, video_path, output_file)
    
    if success:
        print("\n🎊 任务完成!")
    else:
        print("\n💥 任务失败!")


if __name__ == "__main__":
    main()
