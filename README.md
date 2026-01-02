# 个人博客系统（Flask + SQLite）

这是《软件工程——敏捷 DevOps 方法》大作业的示例项目：一个基于 Flask 的个人博客系统，支持注册/登录、发帖、评论与删除自己的内容。

本仓库已按“可直接部署到华为云 ECS”的方式整理：

- 默认监听 `0.0.0.0:5000`（外网可访问，前提是安全组放通 5000）
- SQLite 数据库固定存放在 instance/blog.db（避免工作目录变化导致部署失败）
- `debug` 默认关闭（可通过环境变量开启）

## 功能

- 用户注册、登录、退出
- 发表文章、浏览列表与详情、删除自己的文章
- 发表评论、删除自己的评论
- 文章搜索与分页

## 技术栈

- 后端：Flask 3 + Flask-SQLAlchemy
- 数据库：SQLite（instance/blog.db）
- 前端：Bootstrap 5（CDN）+ Bootstrap Icons（CDN）

## 目录结构

```
.
├── app.py                Flask 应用入口
├── models.py             ORM 模型
├── templates/            Jinja2 模板
├── static/               静态资源（站点样式）
│   └── site.css
├── instance/             运行时可写目录（SQLite DB 默认存放在这里）
├── requirements.txt      依赖
├── deploy.sh             ECS 部署脚本（按指导文档可直接用）
└── wsgi.py               WSGI 入口（可选：gunicorn）
```

## 本地启动（Windows / macOS / Linux）

1) 安装依赖

```bash
pip install -r requirements.txt
```

2) （推荐）设置环境变量

- Windows PowerShell：

```powershell
$env:SECRET_KEY = "change-me"
$env:FLASK_DEBUG = "0"
```

- macOS / Linux：

```bash
export SECRET_KEY="change-me"
export FLASK_DEBUG=0
```

3) 启动

```bash
python app.py
```

4) 访问

- http://localhost:5000

## 华为云部署（按你的《华为云操作详细指导》）

下面步骤与指导文档的“构建/部署”流程匹配（构建产物为 blog.zip，部署到 `/opt/blog` 并后台启动）。

### 1. CodeArts 构建（打包产物）

构建环境执行：

```bash
pip install -r requirements.txt

mkdir -p dist
zip -r dist/blog.zip . \
	-x "*.git*" "__pycache__/*" "*.pyc" "dist/*" "app.log" "instance/*.db"
```

产物：dist/blog.zip

（如果构建机没有 `zip`，可以改用 Python 打包：）

```bash
python -c "import os, zipfile; os.makedirs('dist', exist_ok=True);\
zf=zipfile.ZipFile('dist/blog.zip','w',zipfile.ZIP_DEFLATED);\
import pathlib;\
ignore={'dist','__pycache__','.git','instance'};\
for p in pathlib.Path('.').rglob('*'):\
	if any(part in ignore for part in p.parts):\
		continue\
	if p.is_file():\
		zf.write(p.as_posix());\
zf.close(); print('OK')"
```

### 2. ECS 部署与启动

在 ECS 上按指导文档准备 Python 3.10 后，推荐部署目录：

```bash
mkdir -p /opt/blog
```

把 blog.zip 上传到 `/opt/blog/` 后：

```bash
cd /opt/blog
unzip -o blog.zip -d .
chmod +x deploy.sh

# 必须：设置 SECRET_KEY（用于 Session 加密）
export SECRET_KEY="请换成你自己的随机字符串"

# 推荐：关闭调试
export FLASK_DEBUG=0

./deploy.sh
```

访问：

- http://ECS公网IP:5000

注意：需要在安全组放通 5000 端口。

### 3. （可选）使用 gunicorn 运行（更稳）

如果你希望更“生产化”的启动方式，可以在 ECS 上安装 gunicorn：

```bash
python3.10 -m pip install gunicorn
export SECRET_KEY="请换成你自己的随机字符串"
export FLASK_DEBUG=0
cd /opt/blog
nohup gunicorn -w 2 -b 0.0.0.0:5000 wsgi:app > app.log 2>&1 &
```

## 配置项（环境变量）

- `SECRET_KEY`：强烈建议设置（不设置也能启动，但不建议用于生产）
- `FLASK_DEBUG`：`1` 开启调试，默认 `0`
- `HOST`：默认 `0.0.0.0`
- `PORT`：默认 `5000`

## 常见部署问题排查

- 访问不了：检查安全组是否放通 5000；ECS 防火墙是否放通。
- 运行报错：查看日志 `tail -f /opt/blog/app.log`
- 依赖安装失败：确认使用 `python3.10 -m pip ...`，并检查网络/镜像源。
