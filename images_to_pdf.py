# -*- coding: utf-8 -*-
"""
图片转PDF脚本
用于将指定文件夹中的图片按顺序生成一个PDF文件
"""

from PIL import Image
from reportlab.lib.pagesizes import portrait
from reportlab.pdfgen import canvas
import os

# 图片文件夹路径
images_folder = r'c:\Users\Administrator\Desktop\软工实践\大作业\imgs'
# 输出PDF文件名
output_pdf = r'c:\Users\Administrator\Desktop\软工实践\大作业\软件工程--敏捷 DevOps方法_大作业.pdf'

# 获取文件夹中的所有图片文件
image_files = [f for f in os.listdir(images_folder) if f.endswith('.png') or f.endswith('.jpg') or f.endswith('.jpeg')]

# 按文件名排序（确保1.png到8.png的顺序）
image_files.sort()

# 打印图片列表
print(f"找到 {len(image_files)} 张图片:")
for f in image_files:
    print(f"  - {f}")

# 确保有图片可以处理
if not image_files:
    print("错误：文件夹中没有图片文件！")
    exit(1)

# 创建PDF对象
c = canvas.Canvas(output_pdf)

# 遍历所有图片，添加到PDF中
for image_file in image_files:
    # 构建完整的图片路径
    image_path = os.path.join(images_folder, image_file)
    
    try:
        # 打开图片
        img = Image.open(image_path)
        # 获取图片尺寸（转换为像素）
        width, height = img.size
        print(f"处理图片: {image_file} (尺寸: {width}x{height})")
        
        # 设置PDF页面大小为图片的尺寸（使用portrait确保纵向）
        c.setPageSize(portrait((width, height)))
        
        # 将图片绘制到PDF页面
        c.drawImage(image_path, 0, 0, width, height)
        
        # 保存当前页面，并开始新页面
        c.showPage()
        
    except Exception as e:
        print(f"处理图片 {image_file} 失败: {e}")
        continue

# 保存PDF文件
c.save()
print(f"\nPDF生成成功！")
print(f"输出文件: {output_pdf}")
print(f"文件大小: {os.path.getsize(output_pdf) / 1024:.2f} KB")
