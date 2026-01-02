# -*- coding: utf-8 -*-
"""
图片下载脚本
用于下载HTML中的所有图片到指定文件夹
"""

import os
import requests
from bs4 import BeautifulSoup

# 目标文件夹路径
target_folder = r'c:\Users\Administrator\Desktop\软工实践\大作业\imgs'

# 确保目标文件夹存在
if not os.path.exists(target_folder):
    os.makedirs(target_folder)
    print(f"创建目标文件夹: {target_folder}")

# HTML内容
html_content = '''<ul>
                     <li id="anchor1">
                 <img src=" `https://s3.cldisk.com/sv-w9/doc/3f/7f/06/0c926ffc82dfccca551329e96f0581d7/thumb/1.png` ">
                 <span class="pageNum" style="opacity: 0;">1</span>
             </li>
                     <li id="anchor2">
                 <img src=" `https://s3.cldisk.com/sv-w9/doc/3f/7f/06/0c926ffc82dfccca551329e96f0581d7/thumb/2.png` ">
                 <span class="pageNum" style="opacity: 0;">2</span>
             </li>
                     <li id="anchor3">
                 <img src=" `https://s3.cldisk.com/sv-w9/doc/3f/7f/06/0c926ffc82dfccca551329e96f0581d7/thumb/3.png` ">
                 <span class="pageNum" style="opacity: 0;">3</span>
             </li>
                     <li id="anchor4">
                 <img src=" `https://s3.cldisk.com/sv-w9/doc/3f/7f/06/0c926ffc82dfccca551329e96f0581d7/thumb/4.png` ">
                 <span class="pageNum" style="opacity: 0;">4</span>
             </li>
                     <li id="anchor5">
                 <img src=" `https://s3.cldisk.com/sv-w9/doc/3f/7f/06/0c926ffc82dfccca551329e96f0581d7/thumb/5.png` ">
                 <span class="pageNum" style="opacity: 0;">5</span>
             </li>
                     <li id="anchor6">
                 <img src=" `https://s3.cldisk.com/sv-w9/doc/3f/7f/06/0c926ffc82dfccca551329e96f0581d7/thumb/6.png` ">
                 <span class="pageNum" style="opacity: 0;">6</span>
             </li>
                     <li id="anchor7">
                 <img src=" `https://s3.cldisk.com/sv-w9/doc/3f/7f/06/0c926ffc82dfccca551329e96f0581d7/thumb/7.png` ">
                 <span class="pageNum" style="opacity: 0;">7</span>
             </li>
                     <li id="anchor8">
                 <img src=" `https://s3.cldisk.com/sv-w9/doc/3f/7f/06/0c926ffc82dfccca551329e96f0581d7/thumb/8.png` ">
                 <span class="pageNum" style="opacity: 0;">8</span>
             </li>
             </ul>'''

# 解析HTML
soup = BeautifulSoup(html_content, 'html.parser')

# 提取所有img标签的src属性
img_tags = soup.find_all('img')

print(f"找到 {len(img_tags)} 张图片")

# 下载每张图片
for i, img_tag in enumerate(img_tags):
    # 获取图片URL，并去除首尾的空格和反引号
    img_url = img_tag['src'].strip(' `')
    print(f"\n下载第 {i+1} 张图片:")
    print(f"  URL: {img_url}")
    
    try:
        # 发送GET请求下载图片
        response = requests.get(img_url, timeout=10)
        response.raise_for_status()  # 检查请求是否成功
        
        # 从URL中提取文件名
        file_name = os.path.basename(img_url)
        file_path = os.path.join(target_folder, file_name)
        
        # 保存图片
        with open(file_path, 'wb') as f:
            f.write(response.content)
        
        print(f"  保存成功: {file_path}")
        print(f"  文件大小: {len(response.content) / 1024:.2f} KB")
        
    except Exception as e:
        print(f"  下载失败: {e}")

print("\n所有图片下载完成!")
