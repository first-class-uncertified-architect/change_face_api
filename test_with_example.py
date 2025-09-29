#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试版本 - 使用官方示例URL
"""

import requests
import time
import json
from typing import Optional


def test_vmodel_api():
    """测试Vmodel API使用官方示例"""
    
    # API Token
    API_TOKEN = "fWDvtDqMBO1AZ-9CkKzrNFcpPV5hr_bJYlV4ZYBL5cbD01VYds9NJ7jjPm7O7T_f6z7FYpD3oIGCw5TnaJghrQ=="
    
    base_url = "https://api.vmodel.ai/api"
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # 视频换脸模型版本ID
    video_swap_version = "537e83f7ed84751dc56aa80fb2391b07696c85a49967c72c64f002a0ca2bb224"
    
    print("🧪 测试Vmodel API")
    print("=" * 50)
    
    # 步骤1: 检查余额
    print("📊 检查账户余额...")
    try:
        credits_url = f"{base_url}/users/v1/account/credits/left"
        response = requests.post(credits_url, headers=headers, json={})
        response.raise_for_status()
        credits = response.json()
        print(f"✅ 余额信息: {json.dumps(credits, indent=2, ensure_ascii=False)}")
    except Exception as e:
        print(f"❌ 检查余额失败: {e}")
        return False
    
    # 步骤2: 创建任务（使用您的图片 + 官方示例视频）
    print("\n🚀 创建换脸任务...")
    
    # 先上传您的图片到Imgur获取URL
    print("📤 上传您的图片到Imgur...")
    try:
        # 使用您的图片路径
        import os
        current_dir = os.path.dirname(os.path.abspath(__file__))
        test_dir = os.path.join(current_dir, "test")
        image_path = os.path.join(test_dir, "1.png")
        
        if os.path.exists(image_path):
            # 上传到Imgur
            imgur_url = "https://api.imgur.com/3/image"
            imgur_headers = {"Authorization": "Client-ID 546c25a59c58ad7"}
            
            with open(image_path, 'rb') as f:
                files = {'image': f}
                response = requests.post(imgur_url, headers=imgur_headers, files=files)
                response.raise_for_status()
                
                result = response.json()
                if result.get("success"):
                    target_image_url = result["data"]["link"]
                    print(f"✅ 您的图片上传成功: {target_image_url}")
                else:
                    print("❌ 图片上传失败，使用官方示例图片")
                    target_image_url = "https://data.vmodel.ai/data/model-example/vmodel/video-face-swap-pro/target.jpg"
        else:
            print("❌ 找不到您的图片，使用官方示例图片")
            target_image_url = "https://data.vmodel.ai/data/model-example/vmodel/video-face-swap-pro/target.jpg"
            
    except Exception as e:
        print(f"❌ 上传图片时出错: {e}，使用官方示例图片")
        target_image_url = "https://data.vmodel.ai/data/model-example/vmodel/video-face-swap-pro/target.jpg"
    
    # 使用官方示例视频
    source_video_url = "https://data.vmodel.ai/data/model-example/vmodel/video-face-swap-pro/source.mp4"
    
    payload = {
        "version": video_swap_version,
        "input": {
            "target": target_image_url,
            "source": source_video_url,
            "disable_safety_checker": True
        }
    }
    
    print(f"📤 请求数据:")
    print(f"   目标图片: {target_image_url}")
    print(f"   源视频: {source_video_url}")
    
    try:
        create_url = f"{base_url}/tasks/v1/create"
        response = requests.post(create_url, headers=headers, json=payload)
        response.raise_for_status()
        
        result = response.json()
        print(f"📥 响应数据: {json.dumps(result, indent=2, ensure_ascii=False)}")
        
        if result.get("code") == 200:
            task_id = result["result"]["task_id"]
            task_cost = result["result"].get("task_cost", 0)
            print(f"✅ 任务创建成功!")
            print(f"   任务ID: {task_id}")
            print(f"   消耗积分: {task_cost}")
        else:
            print(f"❌ 任务创建失败: {result.get('message', '未知错误')}")
            return False
            
    except Exception as e:
        print(f"❌ 创建任务时出错: {e}")
        return False
    
    # 步骤3: 监控任务进度
    print(f"\n⏰ 监控任务进度...")
    max_wait = 300  # 5分钟
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        try:
            status_url = f"{base_url}/tasks/v1/get/{task_id}"
            response = requests.get(status_url, headers=headers)
            response.raise_for_status()
            
            result = response.json()
            if result.get("code") == 200:
                task_data = result["result"]
                status = task_data.get("status")
                
                print(f"📊 任务状态: {status}")
                
                if status == "succeeded":
                    print("🎉 任务完成成功!")
                    output_urls = task_data.get("output", [])
                    if output_urls:
                        print(f"📁 结果文件: {output_urls[0]}")
                        
                        # 下载结果
                        print("📥 下载结果文件...")
                        try:
                            download_response = requests.get(output_urls[0], headers=headers, stream=True)
                            download_response.raise_for_status()
                            
                            with open("my_face_with_example_video.mp4", 'wb') as f:
                                for chunk in download_response.iter_content(chunk_size=8192):
                                    f.write(chunk)
                            
                            print("✅ 下载完成: my_face_with_example_video.mp4")
                            return True
                            
                        except Exception as e:
                            print(f"❌ 下载失败: {e}")
                            return False
                    else:
                        print("❌ 没有找到输出结果")
                        return False
                        
                elif status == "failed":
                    error = task_data.get("error", "未知错误")
                    print(f"❌ 任务失败: {error}")
                    return False
                    
                elif status in ["starting", "processing"]:
                    # 显示进度
                    predict_time = task_data.get("predict_time", 0)
                    total_time = task_data.get("total_time", 0)
                    if total_time > 0:
                        progress = (predict_time / total_time) * 100
                        print(f"📈 处理进度: {progress:.1f}%")
                    
                    print("⏳ 等待中...")
                    time.sleep(10)
                    continue
                else:
                    print(f"⏸️  未知状态: {status}")
                    time.sleep(10)
                    continue
            else:
                print(f"❌ 获取状态失败: {result.get('message', '未知错误')}")
                return False
                
        except Exception as e:
            print(f"❌ 监控任务时出错: {e}")
            return False
    
    print("⏰ 等待超时")
    return False


if __name__ == "__main__":
    success = test_vmodel_api()
    if success:
        print("\n🎊 测试成功完成!")
    else:
        print("\n💥 测试失败!")
