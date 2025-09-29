#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版AI视频换脸工具
直接使用test文件夹中的文件进行换脸
"""

import os
import sys
from video_face_swap import VModelFaceSwap


def main():
    """主函数 - 直接使用test文件夹中的文件"""
    
    # 您的API Token
    API_TOKEN = "fWDvtDqMBO1AZ-9CkKzrNFcpPV5hr_bJYlV4ZYBL5cbD01VYds9NJ7jjPm7O7T_f6z7FYpD3oIGCw5TnaJghrQ=="
    
    # 创建客户端
    client = VModelFaceSwap(API_TOKEN)
    
    # 获取当前脚本所在目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    test_dir = os.path.join(current_dir, "test")
    
    # 文件路径
    image_path = os.path.join(test_dir, "1.png")
    video_path = os.path.join(test_dir, "数字人.mp4")
    output_filename = "face_swap_result.mp4"
    
    print("🎬 AI视频换脸工具")
    print("=" * 50)
    print(f"📁 工作目录: {current_dir}")
    print(f"🖼️  目标图片: {image_path}")
    print(f"🎥 源视频: {video_path}")
    print(f"💾 输出文件: {output_filename}")
    print("=" * 50)
    
    # 检查文件是否存在
    if not os.path.exists(image_path):
        print(f"❌ 错误: 图片文件不存在")
        print(f"   请确保文件存在: {image_path}")
        return False
    
    if not os.path.exists(video_path):
        print(f"❌ 错误: 视频文件不存在")
        print(f"   请确保文件存在: {video_path}")
        return False
    
    print("✅ 文件检查通过")
    print("🚀 开始换脸流程...")
    print()
    
    # 执行换脸
    success = client.face_swap_video_with_upload(
        target_image_path=image_path,
        source_video_path=video_path,
        output_filename=output_filename
    )
    
    print()
    if success:
        print("🎉 换脸成功完成!")
        print(f"📁 结果文件保存在: {os.path.abspath(output_filename)}")
        return True
    else:
        print("❌ 换脸失败")
        return False


if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  用户中断操作")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 程序执行出错: {e}")
        sys.exit(1)

