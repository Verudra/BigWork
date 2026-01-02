# -*- coding: utf-8 -*-
"""
图片提取与合并脚本
用于从HTML中提取图片URL，下载图片，并合并为PDF
"""

import os
import requests
from bs4 import BeautifulSoup
from PIL import Image
from reportlab.lib.pagesizes import portrait
from reportlab.pdfgen import canvas

# HTML内容
html_content = '''<ul>
                     <li id="anchor1">
                 <img src=" `https://s3.ananas.chaoxing.com/sv-w8/doc/26/97/25/2b693b3e615c91220f24c3e376100bfa/thumb/1.png` ">
                 <span class="pageNum" style="opacity: 0;">1</span>
             </li>
                     <li id="anchor2">
                 <img src=" `https://s3.ananas.chaoxing.com/sv-w8/doc/26/97/25/2b693b3e615c91220f24c3e376100bfa/thumb/2.png` ">
                 <span class="pageNum" style="opacity: 0;">2</span>
             </li>
                     <li id="anchor3">
                 <img src=" `https://s3.ananas.chaoxing.com/sv-w8/doc/26/97/25/2b693b3e615c91220f24c3e376100bfa/thumb/3.png` ">
                 <span class="pageNum" style="opacity: 0;">3</span>
             </li>
                     <li id="anchor4">
                 <img src=" `https://s3.ananas.chaoxing.com/sv-w8/doc/26/97/25/2b693b3e615c91220f24c3e376100bfa/thumb/4.png` ">
                 <span class="pageNum" style="opacity: 0;">4</span>
             </li>
                     <li id="anchor5">
                 <img src=" `https://s3.ananas.chaoxing.com/sv-w8/doc/26/97/25/2b693b3e615c91220f24c3e376100bfa/thumb/5.png` ">
                 <span class="pageNum" style="opacity: 0;">5</span>
             </li>
                     <li id="anchor6">
                 <img src=" `https://s3.ananas.chaoxing.com/sv-w8/doc/26/97/25/2b693b3e615c91220f24c3e376100bfa/thumb/6.png` ">
                 <span class="pageNum" style="opacity: 0;">6</span>
             </li>
                     <li id="anchor7">
                 <img src=" `https://s3.ananas.chaoxing.com/sv-w8/doc/26/97/25/2b693b3e615c91220f24c3e376100bfa/thumb/7.png` ">
                 <span class="pageNum" style="opacity: 0;">7</span>
             </li>
                     <li id="anchor8">
                 <img src=" `https://s3.ananas.chaoxing.com/sv-w8/doc/26/97/25/2b693b3e615c91220f24c3e376100bfa/thumb/8.png` ">
                 <span class="pageNum" style="opacity: 0;">8</span>
             </li>
                     <li id="anchor9">
                 <img src=" `https://s3.ananas.chaoxing.com/sv-w8/doc/26/97/25/2b693b3e615c91220f24c3e376100bfa/thumb/9.png` ">
                 <span class="pageNum" style="opacity: 0;">9</span>
             </li>
             </ul>'''

# 图片下载目录
download_dir = r'c:\Users\Administrator\Desktop\软工实践\大作业\report_template_imgs'
# 输出PDF文件名
output_pdf = r'c:\Users\Administrator\Desktop\软工实践\大作业\报告模版.pdf'

# 创建下载目录
if not os.path.exists(download_dir):
    os.makedirs(download_dir)
    print(f"创建下载目录: {download_dir}")

# 解析HTML，提取图片URL
soup = BeautifulSoup(html_content, 'html.parser')
img_tags = soup.find_all('img')

# 提取并清理图片URL
img_urls = []
for img in img_tags:
    src = img['src'].strip(' `')  # 去除首尾的空格和反引号
    img_urls.append(src)

print(f"找到 {len(img_urls)} 张图片:")
for i, url in enumerate(img_urls, 1):
    print(f"  {i}. {url}")

# 下载所有图片
downloaded_files = []
for i, img_url in enumerate(img_urls, 1):
    try:
        print(f"\n下载图片 {i}/{len(img_urls)}:")
        print(f"  URL: {img_url}")
        
        # 发送请求下载图片
        response = requests.get(img_url, timeout=10)
        response.raise_for_status()
        
        # 从URL中提取文件名
        file_name = f"image_{i}.png"
        file_path = os.path.join(download_dir, file_name)
        
        # 保存图片
        with open(file_path, 'wb') as f:
            f.write(response.content)
        
        print(f"  保存成功: {file_path}")
        print(f"  文件大小: {len(response.content) / 1024:.2f} KB")
        
        downloaded_files.append(file_path)
        
    except Exception as e:
        print(f"  下载失败: {e}")
        continue

if not downloaded_files:
    print("\n错误：没有成功下载任何图片！")
    exit(1)

print(f"\n成功下载 {len(downloaded_files)} 张图片")

# 创建PDF对象
c = canvas.Canvas(output_pdf)

# 将图片添加到PDF中
for file_path in downloaded_files:
    try:
        # 打开图片
        img = Image.open(file_path)
        # 获取图片尺寸
        width, height = img.size
        print(f"\n处理图片: {os.path.basename(file_path)} (尺寸: {width}x{height})")
        
        # 设置PDF页面大小为图片尺寸
        c.setPageSize(portrait((width, height)))
        
        # 绘制图片到PDF
        c.drawImage(file_path, 0, 0, width, height)
        
        # 保存当前页面，开始新页面
        c.showPage()
        
    except Exception as e:
        print(f"  处理失败: {e}")
        continue

# 保存PDF文件
c.save()
print(f"\nPDF生成成功！")
print(f"输出文件: {output_pdf}")
print(f"文件大小: {os.path.getsize(output_pdf) / 1024:.2f} KB")
