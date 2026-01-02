from bs4 import BeautifulSoup
import requests
import os
import tempfile
import shutil
from reportlab.lib.pagesizes import letter, landscape
from reportlab.pdfgen import canvas
from PIL import Image

# HTML内容（从用户输入中提取）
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

# 创建临时目录存储图片
img_dir = tempfile.mkdtemp()
print(f"已创建临时图片目录: {img_dir}")

# 解析HTML并提取图片URL
soup = BeautifulSoup(html_content, 'html.parser')
img_tags = soup.find_all('img')
img_urls = []

for img in img_tags:
    src = img.get('src')
    if src:
        # 清理URL，移除反引号和空格
        cleaned_src = src.strip().strip('`')
        img_urls.append(cleaned_src)

print(f"找到 {len(img_urls)} 张图片需要下载。")

# 下载图片
downloaded_images = []
for i, url in enumerate(img_urls, 1):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()  # 检查HTTP错误
        
        # 从URL确定文件扩展名
        ext = url.split('.')[-1]
        if ext not in ['jpg', 'jpeg', 'png', 'gif']:
            ext = 'jpg'  # 未知类型默认使用jpg
        
        img_path = os.path.join(img_dir, f'image_{i}.{ext}')
        with open(img_path, 'wb') as f:
            f.write(response.content)
        
        downloaded_images.append(img_path)
        print(f"已下载图片 {i}: {url} -> {img_path}")
    except Exception as e:
        print(f"下载图片 {i} 失败 ({url}): {e}")

# 按文件名排序下载的图片以确保顺序正确
downloaded_images.sort()

# 创建PDF
pdf_filename = "报告模版.pdf"
c = canvas.Canvas(pdf_filename)

for img_path in downloaded_images:
    try:
        # 打开图片获取尺寸
        img = Image.open(img_path)
        img_width, img_height = img.size
        
        # 根据图片宽高比设置PDF页面方向
        if img_width > img_height:
            page_width, page_height = landscape(letter)
        else:
            page_width, page_height = letter
        
        # 计算缩放因子以适应页面，保留边距
        margin = 50
        scale = min((page_width - 2*margin)/img_width, (page_height - 2*margin)/img_height)
        scaled_width = img_width * scale
        scaled_height = img_height * scale
        
        # 计算居中位置
        x = (page_width - scaled_width) / 2
        y = (page_height - scaled_height) / 2
        
        # 在PDF上绘制图片
        c.drawImage(img_path, x, y, width=scaled_width, height=scaled_height)
        c.showPage()  # 结束当前页，开始新页
        
        print(f"已将图片添加到PDF: {img_path}")
    except Exception as e:
        print(f"添加图片到PDF失败 ({img_path}): {e}")

# 保存PDF
c.save()
print(f"PDF创建成功: {pdf_filename}")

# 清理临时图片目录
shutil.rmtree(img_dir)
print(f"已清理临时目录: {img_dir}")
print("\n任务完成！已将HTML中的图片提取并合并为PDF文件：报告模版.pdf")