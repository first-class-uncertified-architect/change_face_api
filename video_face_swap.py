#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI视频换脸工具 - 使用Vmodel API
简单易用的视频换脸功能
"""

import requests
import time
import json
import os
from typing import Optional, Dict, Any
from pathlib import Path


class VModelFaceSwap:
    """Vmodel视频换脸API客户端"""
    
    def __init__(self, api_token: str):
        """
        初始化API客户端
        
        Args:
            api_token: Vmodel API token
        """
        self.api_token = api_token
        self.base_url = "https://api.vmodel.ai/api"
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }
        
        # 视频换脸模型版本ID
        self.video_swap_version = "537e83f7ed84751dc56aa80fb2391b07696c85a49967c72c64f002a0ca2bb224"
    
    def upload_file(self, file_path: str, file_type: str = "video") -> Optional[str]:
        """
        上传文件到Vmodel服务器
        
        Args:
            file_path: 本地文件路径
            file_type: 文件类型 ("video" 或 "image")
            
        Returns:
            上传后的URL，如果上传失败则返回None
        """
        if not os.path.exists(file_path):
            print(f"文件不存在: {file_path}")
            return None
        
        # 验证文件格式
        file_ext = Path(file_path).suffix.lower()
        if file_type == "video":
            if file_ext not in ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv']:
                print(f"不支持的视频格式: {file_ext}")
                return None
        elif file_type == "image":
            if file_ext not in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
                print(f"不支持的图片格式: {file_ext}")
                return None
        
        url = f"{self.base_url}/files/v1/upload"
        
        # 准备上传文件
        files = {
            'file': (os.path.basename(file_path), open(file_path, 'rb'), 
                    'application/octet-stream' if file_type == 'video' else 'image/jpeg')
        }
        
        # 上传请求头（不包含Content-Type，让requests自动设置）
        upload_headers = {
            "Authorization": f"Bearer {self.api_token}"
        }
        
        try:
            print(f"正在上传{file_type}文件: {file_path}")
            response = requests.post(url, headers=upload_headers, files=files)
            response.raise_for_status()
            
            result = response.json()
            if result.get("code") == 200:
                file_url = result["result"]["url"]
                print(f"文件上传成功: {file_url}")
                return file_url
            else:
                print(f"文件上传失败: {result.get('message', '未知错误')}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"上传文件时出错: {e}")
            return None
        finally:
            # 确保文件被关闭
            if 'files' in locals():
                files['file'][1].close()
    
    def upload_image_and_video(self, image_path: str, video_path: str) -> tuple[Optional[str], Optional[str]]:
        """
        上传图片和视频文件
        
        Args:
            image_path: 图片文件路径
            video_path: 视频文件路径
            
        Returns:
            (图片URL, 视频URL) 的元组
        """
        print("开始上传文件...")
        
        # 上传图片
        image_url = self.upload_file(image_path, "image")
        if not image_url:
            return None, None
        
        # 上传视频
        video_url = self.upload_file(video_path, "video")
        if not video_url:
            return image_url, None
        
        return image_url, video_url
    
    def check_credits(self) -> Dict[str, Any]:
        """
        检查账户余额
        
        Returns:
            包含余额信息的字典
        """
        url = f"{self.base_url}/users/v1/account/credits/left"
        
        try:
            response = requests.post(url, headers=self.headers, json={})
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"检查余额时出错: {e}")
            return {}
    
    def create_face_swap_task_with_files(self, target_image_path: str, source_video_path: str, 
                                        disable_safety_checker: bool = True) -> Optional[str]:
        """
        使用本地文件创建视频换脸任务
        
        Args:
            target_image_path: 目标人脸图片本地路径
            source_video_path: 源视频本地路径
            disable_safety_checker: 是否禁用安全检查器
            
        Returns:
            任务ID，如果创建失败则返回None
        """
        url = f"{self.base_url}/tasks/v1/create"
        
        # 准备文件上传
        try:
            with open(target_image_path, 'rb') as target_file, \
                 open(source_video_path, 'rb') as source_file:
                
                files = {
                    'target': (os.path.basename(target_image_path), target_file, 'image/jpeg'),
                    'source': (os.path.basename(source_video_path), source_file, 'video/mp4')
                }
                
                data = {
                    'version': self.video_swap_version,
                    'disable_safety_checker': str(disable_safety_checker).lower()
                }
                
                # 使用multipart/form-data而不是JSON
                upload_headers = {
                    "Authorization": f"Bearer {self.api_token}"
                }
                
                print(f"正在创建换脸任务...")
                response = requests.post(url, headers=upload_headers, data=data, files=files)
                response.raise_for_status()
                
                result = response.json()
                if result.get("code") == 200:
                    task_id = result["result"]["task_id"]
                    task_cost = result["result"].get("task_cost", 0)
                    print(f"任务创建成功! 任务ID: {task_id}")
                    print(f"任务消耗: {task_cost} 积分")
                    return task_id
                else:
                    print(f"任务创建失败: {result.get('message', '未知错误')}")
                    return None
                    
        except requests.exceptions.RequestException as e:
            print(f"创建任务时出错: {e}")
            return None
        except FileNotFoundError as e:
            print(f"文件未找到: {e}")
            return None
    
    def create_face_swap_task(self, target_image_url: str, source_video_url: str, 
                            disable_safety_checker: bool = True) -> Optional[str]:
        """
        创建视频换脸任务（使用URL）
        
        Args:
            target_image_url: 目标人脸图片URL
            source_video_url: 源视频URL
            disable_safety_checker: 是否禁用安全检查器
            
        Returns:
            任务ID，如果创建失败则返回None
        """
        url = f"{self.base_url}/tasks/v1/create"
        
        payload = {
            "version": self.video_swap_version,
            "input": {
                "target": target_image_url,
                "source": source_video_url,
                "disable_safety_checker": disable_safety_checker
            }
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            
            result = response.json()
            if result.get("code") == 200:
                task_id = result["result"]["task_id"]
                task_cost = result["result"].get("task_cost", 0)
                print(f"任务创建成功! 任务ID: {task_id}")
                print(f"任务消耗: {task_cost} 积分")
                return task_id
            else:
                print(f"任务创建失败: {result.get('message', '未知错误')}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"创建任务时出错: {e}")
            return None
    
    def get_task_status(self, task_id: str) -> Optional[Dict[str, Any]]:
        """
        获取任务状态
        
        Args:
            task_id: 任务ID
            
        Returns:
            任务状态信息，如果获取失败则返回None
        """
        url = f"{self.base_url}/tasks/v1/get/{task_id}"
        
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            
            result = response.json()
            if result.get("code") == 200:
                return result["result"]
            else:
                print(f"获取任务状态失败: {result.get('message', '未知错误')}")
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"获取任务状态时出错: {e}")
            return None
    
    def wait_for_completion(self, task_id: str, max_wait_time: int = 600, 
                          check_interval: int = 10) -> Optional[Dict[str, Any]]:
        """
        等待任务完成
        
        Args:
            task_id: 任务ID
            max_wait_time: 最大等待时间（秒）
            check_interval: 检查间隔（秒）
            
        Returns:
            最终任务结果，如果失败则返回None
        """
        print(f"等待任务完成...")
        start_time = time.time()
        
        while time.time() - start_time < max_wait_time:
            task_info = self.get_task_status(task_id)
            if not task_info:
                return None
            
            status = task_info.get("status")
            print(f"当前状态: {status}")
            
            if status == "succeeded":
                print("任务完成成功!")
                return task_info
            elif status == "failed":
                error = task_info.get("error", "未知错误")
                print(f"任务失败: {error}")
                return None
            elif status == "canceled":
                print("任务被取消")
                return None
            
            # 显示进度信息
            if "predict_time" in task_info and "total_time" in task_info:
                predict_time = task_info["predict_time"]
                total_time = task_info["total_time"]
                if total_time > 0:
                    progress = (predict_time / total_time) * 100
                    print(f"处理进度: {progress:.1f}%")
            
            time.sleep(check_interval)
        
        print(f"等待超时（{max_wait_time}秒）")
        return None
    
    def download_result(self, url: str, filename: str) -> bool:
        """
        下载结果文件
        
        Args:
            url: 下载URL
            filename: 保存的文件名
            
        Returns:
            下载是否成功
        """
        try:
            print(f"开始下载: {filename}")
            response = requests.get(url, headers=self.headers, stream=True)
            response.raise_for_status()
            
            with open(filename, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            print(f"下载完成: {filename}")
            return True
            
        except requests.exceptions.RequestException as e:
            print(f"下载失败: {e}")
            return False
    
    def face_swap_video_with_upload(self, target_image_path: str, source_video_path: str, 
                                   output_filename: str = "result.mp4") -> bool:
        """
        使用本地文件进行视频换脸的完整流程
        
        Args:
            target_image_path: 目标人脸图片本地路径
            source_video_path: 源视频本地路径
            output_filename: 输出文件名
            
        Returns:
            是否成功完成换脸
        """
        print("=== AI视频换脸开始（本地文件上传） ===")
        
        # 1. 检查余额
        print("1. 检查账户余额...")
        credits_info = self.check_credits()
        if credits_info:
            print(f"余额信息: {json.dumps(credits_info, indent=2, ensure_ascii=False)}")
        
        # 2. 上传文件
        print("2. 上传本地文件...")
        image_url, video_url = self.upload_image_and_video(target_image_path, source_video_path)
        if not image_url or not video_url:
            print("文件上传失败，退出")
            return False
        
        # 3. 创建任务
        print("3. 创建换脸任务...")
        task_id = self.create_face_swap_task(image_url, video_url)
        if not task_id:
            print("任务创建失败，退出")
            return False
        
        # 4. 等待任务完成
        print("4. 等待任务完成...")
        final_result = self.wait_for_completion(task_id)
        if not final_result:
            print("任务执行失败，退出")
            return False
        
        # 5. 下载结果
        print("5. 下载结果...")
        output_urls = final_result.get("output", [])
        if not output_urls:
            print("没有找到输出结果")
            return False
        
        # 下载第一个结果文件
        success = self.download_result(output_urls[0], output_filename)
        if success:
            print("=== 视频换脸完成 ===")
            return True
        else:
            print("下载结果失败")
            return False
    
    def face_swap_video(self, target_image_url: str, source_video_url: str, 
                       output_filename: str = "result.mp4") -> bool:
        """
        完整的视频换脸流程
        
        Args:
            target_image_url: 目标人脸图片URL
            source_video_url: 源视频URL
            output_filename: 输出文件名
            
        Returns:
            是否成功完成换脸
        """
        print("=== AI视频换脸开始 ===")
        
        # 1. 检查余额
        print("1. 检查账户余额...")
        credits_info = self.check_credits()
        if credits_info:
            print(f"余额信息: {json.dumps(credits_info, indent=2, ensure_ascii=False)}")
        
        # 2. 创建任务
        print("2. 创建换脸任务...")
        task_id = self.create_face_swap_task(target_image_url, source_video_url)
        if not task_id:
            print("任务创建失败，退出")
            return False
        
        # 3. 等待任务完成
        print("3. 等待任务完成...")
        final_result = self.wait_for_completion(task_id)
        if not final_result:
            print("任务执行失败，退出")
            return False
        
        # 4. 下载结果
        print("4. 下载结果...")
        output_urls = final_result.get("output", [])
        if not output_urls:
            print("没有找到输出结果")
            return False
        
        # 下载第一个结果文件
        success = self.download_result(output_urls[0], output_filename)
        if success:
            print("=== 视频换脸完成 ===")
            return True
        else:
            print("下载结果失败")
            return False


def main():
    """主函数 - 直接使用test文件夹中的文件"""
    
    # 您的API Token
    API_TOKEN = "fWDvtDqMBO1AZ-9CkKzrNFcpPV5hr_bJYlV4ZYBL5cbD01VYds9NJ7jjPm7O7T_f6z7FYpD3oIGCw5TnaJghrQ=="
    
    # 创建客户端
    client = VModelFaceSwap(API_TOKEN)
    
    # 直接使用test文件夹中的文件
    test_dir = "G:\\working_project\\change_faces\\test"
    image_path = os.path.join(test_dir, "1.png")
    video_path = os.path.join(test_dir, "数字人.mp4")
    output_filename = "face_swap_result.mp4"
    
    print("=== 自动使用test文件夹中的文件 ===")
    print(f"目标图片: {image_path}")
    print(f"源视频: {video_path}")
    print(f"输出文件: {output_filename}")
    
    # 检查文件是否存在
    if not os.path.exists(image_path):
        print(f"❌ 图片文件不存在: {image_path}")
        return
    
    if not os.path.exists(video_path):
        print(f"❌ 视频文件不存在: {video_path}")
        return
    
    print("✅ 文件检查通过，开始换脸...")
    
    # 执行换脸
    success = client.face_swap_video_with_upload(
        target_image_path=image_path,
        source_video_path=video_path,
        output_filename=output_filename
    )
    
    if success:
        print("✅ 换脸成功完成!")
        print(f"结果文件已保存为: {output_filename}")
    else:
        print("❌ 换脸失败")


if __name__ == "__main__":
    main()
