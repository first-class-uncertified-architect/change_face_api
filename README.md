# AI视频换脸工具

这是一个使用Vmodel API实现的AI视频换脸工具，支持本地文件上传和换脸处理。

## 功能特点

- ✅ 检查账户余额
- ✅ 创建视频换脸任务
- ✅ 实时监控任务进度
- ✅ 自动下载结果视频
- ✅ **支持本地文件上传**
- ✅ 文件格式自动验证
- ✅ 交互式用户界面
- ✅ 简单易用的Python接口

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 交互式使用（推荐）

直接运行脚本，程序会引导您选择使用方式：

```bash
python video_face_swap.py
```

程序会提供两个选项：
- **选项1**: 使用本地文件上传（推荐）
- **选项2**: 使用示例URL测试

### 2. 本地文件上传模式

选择选项1后，程序会提示您输入：
- 目标人脸图片路径（支持 .jpg, .jpeg, .png, .bmp, .tiff）
- 源视频路径（支持 .mp4, .avi, .mov, .mkv, .wmv, .flv）
- 输出文件名（可选，默认为 my_face_swap.mp4）

示例：
```
请输入目标人脸图片路径: C:\Users\YourName\Pictures\face.jpg
请输入源视频路径: C:\Users\YourName\Videos\source.mp4
请输入输出文件名: my_result.mp4
```

### 3. 编程接口使用

```python
from video_face_swap import VModelFaceSwap

# 初始化客户端
client = VModelFaceSwap("您的API_TOKEN")

# 方式1: 使用本地文件上传
success = client.face_swap_video_with_upload(
    target_image_path="本地图片路径",
    source_video_path="本地视频路径",
    output_filename="输出文件名.mp4"
)

# 方式2: 使用URL
success = client.face_swap_video(
    target_image_url="目标人脸图片URL",
    source_video_url="源视频URL",
    output_filename="输出文件名.mp4"
)
```

### 4. 简化测试版本

使用您的图片配合官方示例视频进行测试：

```bash
python test_with_example.py
```

这个版本会：
- 上传您的图片到Imgur
- 使用官方示例视频
- 创建换脸任务
- 下载结果

## API说明

### VModelFaceSwap类

#### 初始化
```python
client = VModelFaceSwap(api_token)
```

#### 主要方法

1. **upload_file()** - 上传单个文件到服务器
2. **upload_image_and_video()** - 批量上传图片和视频
3. **check_credits()** - 检查账户余额
4. **create_face_swap_task()** - 创建换脸任务
5. **get_task_status()** - 获取任务状态
6. **wait_for_completion()** - 等待任务完成
7. **download_result()** - 下载结果文件
8. **face_swap_video_with_upload()** - 使用本地文件的完整换脸流程
9. **face_swap_video()** - 使用URL的完整换脸流程

## 支持的文件格式

### 图片格式
- `.jpg` / `.jpeg`
- `.png`
- `.bmp`
- `.tiff`

### 视频格式
- `.mp4`
- `.avi`
- `.mov`
- `.mkv`
- `.wmv`
- `.flv`

## 注意事项

1. 确保您有足够的API积分
2. 本地文件路径请使用绝对路径或相对于脚本的路径
3. 任务处理时间取决于视频长度和复杂度
4. 结果文件会在任务完成后自动下载
5. 文件上传需要稳定的网络连接

## 错误处理

脚本包含完整的错误处理机制：
- 网络请求异常
- API响应错误
- 任务执行失败
- 文件下载失败

## 示例输出

### 本地文件上传模式
```
请选择使用方式:
1. 使用本地文件上传
2. 使用示例URL测试
请输入选择 (1 或 2): 1

=== 本地文件上传模式 ===
请输入目标人脸图片路径: face.jpg
请输入源视频路径: video.mp4
请输入输出文件名 (默认: my_face_swap.mp4): my_result.mp4

=== AI视频换脸开始（本地文件上传） ===
1. 检查账户余额...
余额信息: {...}
2. 上传本地文件...
开始上传文件...
正在上传image文件: face.jpg
文件上传成功: https://data.vmodel.ai/upload/xxx.jpg
正在上传video文件: video.mp4
文件上传成功: https://data.vmodel.ai/upload/xxx.mp4
3. 创建换脸任务...
任务创建成功! 任务ID: d9o1w1f3fxqqv5514f
任务消耗: 10 积分
4. 等待任务完成...
当前状态: processing
处理进度: 45.2%
当前状态: succeeded
任务完成成功!
5. 下载结果...
开始下载: my_result.mp4
下载完成: my_result.mp4
=== 视频换脸完成 ===
✅ 换脸成功完成!
结果文件已保存为: my_result.mp4
```

## 项目结构

```
change_face_api/
├── video_face_swap.py      # 主要换脸工具
├── simple_face_swap.py     # 简化版本
├── correct_face_swap.py    # 修正版本（使用免费托管服务）
├── test_with_example.py    # 测试版本（使用官方示例）
├── run_face_swap.py        # 快速运行脚本
├── requirements.txt        # 依赖包列表
├── README.md              # 说明文档
├── .gitignore             # Git忽略文件
└── test/                  # 测试文件目录
    ├── 1.png             # 测试图片
    └── 数字人.mp4         # 测试视频
```

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

## 联系方式

如有问题，请通过GitHub Issues联系。
