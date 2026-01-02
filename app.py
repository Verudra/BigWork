### -*- coding: utf-8 -*-
"""
个人博客系统 - Flask应用主文件

功能：
1. 用户认证（注册、登录、退出）
2. 文章管理（发表、查看、删除）
3. 评论功能（发表、查看、删除）
4. 响应式界面设计
5. 详细的日志记录
6. 性能监控
7. 友好的错误页面
"""

# 导入所需的Flask扩展和模块
from flask import Flask, render_template, request, redirect, url_for, session, flash, g
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from models import db, User, Post, Comment
import os
import logging
import time

# 配置日志记录
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),  # 日志写入文件
        logging.StreamHandler()  # 日志输出到控制台
    ]
)

logger = logging.getLogger(__name__)

# 创建Flask应用实例
app = Flask(__name__)

# 应用配置
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')  # 用于加密Session数据的密钥

# 使用 instance 目录存放可写数据（如 SQLite DB），避免因工作目录变化导致部署失败
os.makedirs(app.instance_path, exist_ok=True)
db_path = os.path.join(app.instance_path, 'blog.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"  # SQLite数据库连接URI
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  # 禁用SQLAlchemy的修改跟踪，提高性能

# 初始化数据库

db.init_app(app)


# 路由定义

@app.route('/')
def index():
    """首页路由 - 显示所有文章列表"""
    # 获取当前页码，默认为1
    page = request.args.get('page', 1, type=int)
    # 设置每页显示的文章数量
    per_page = 5
    # 查询所有文章，按创建时间倒序排列，并分页
    pagination = Post.query.order_by(Post.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    # 渲染首页模板，传递分页对象和posts列表
    return render_template('index.html', pagination=pagination, posts=pagination.items)


@app.route('/search')
def search():
    """搜索路由 - 实现文章搜索功能"""
    # 获取搜索关键词
    query = request.args.get('query', '')
    # 获取当前页码，默认为1
    page = request.args.get('page', 1, type=int)
    # 设置每页显示的文章数量
    per_page = 5
    
    logger.info(f"搜索请求 - 关键词: '{query}' - 页码: {page} - IP: {request.remote_addr}")
    
    if query:
        # 使用LIKE语句实现标题和内容的模糊搜索，并分页
        pagination = Post.query.filter(
            (Post.title.like(f'%{query}%')) | (Post.content.like(f'%{query}%'))
        ).order_by(Post.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        logger.info(f"搜索结果 - 关键词: '{query}' - 页码: {page} - 找到 {pagination.total} 篇文章")
    else:
        # 如果没有关键词，显示所有文章，并分页
        pagination = Post.query.order_by(Post.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
    
    # 渲染搜索结果模板，传递分页对象、posts列表和搜索关键词
    return render_template('index.html', pagination=pagination, posts=pagination.items, search_query=query)


@app.route('/post/<int:post_id>')
def post_detail(post_id):
    """文章详情页路由 - 显示单篇文章和评论"""
    # 根据ID查询文章，不存在则返回404
    post = Post.query.get_or_404(post_id)
    # 查询该文章的所有评论，按创建时间倒序排列
    comments = Comment.query.filter_by(post_id=post_id).order_by(Comment.created_at.desc()).all()
    # 查询相关文章，按创建时间倒序排列，排除当前文章
    posts = Post.query.filter(Post.id != post_id).order_by(Post.created_at.desc()).limit(5).all()
    # 渲染文章详情模板
    return render_template('post_detail.html', post=post, comments=comments, posts=posts)


@app.route('/login', methods=['GET', 'POST'])
def login():
    """登录路由 - 处理用户登录请求"""
    if request.method == 'POST':
        # 获取表单提交的用户名和密码
        username = request.form.get('username')
        password = request.form.get('password')
        # 根据用户名查询用户
        user = User.query.filter_by(username=username).first()
        
        # 验证密码是否正确
        if user and check_password_hash(user.password, password):
            # 登录成功，将用户信息存入Session
            session['user_id'] = user.id
            session['username'] = user.username
            # 显示成功提示
            flash('登录成功！', 'success')
            # 重定向到首页
            return redirect(url_for('index'))
        else:
            # 登录失败，显示错误提示
            flash('用户名或密码错误！', 'error')
    
    # GET请求，渲染登录页面
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """注册路由 - 处理用户注册请求"""
    if request.method == 'POST':
        # 获取表单提交的用户名和密码
        username = request.form.get('username')
        password = request.form.get('password')
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            # 用户名已存在，显示错误提示
            flash('用户名已存在！', 'error')
            return redirect(url_for('register'))
        
        # 创建新用户，密码使用哈希加密
        user = User(username=username, password=generate_password_hash(password))
        # 添加到数据库
        db.session.add(user)
        # 提交事务
        db.session.commit()
        
        # 注册成功，显示提示并跳转到登录页
        flash('注册成功！请登录。', 'success')
        return redirect(url_for('login'))
    
    # GET请求，渲染注册页面
    return render_template('register.html')


@app.route('/logout')
def logout():
    """退出路由 - 处理用户退出请求"""
    # 清空Session数据
    session.clear()
    # 显示退出成功提示
    flash('已退出登录！', 'success')
    # 重定向到首页
    return redirect(url_for('index'))


@app.route('/create', methods=['GET', 'POST'])
def create_post():
    """发表文章路由 - 处理文章发表请求"""
    # 检查用户是否登录
    if 'user_id' not in session:
        # 未登录，显示提示并跳转到登录页
        flash('请先登录！', 'error')
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # 获取表单提交的文章标题和内容
        title = request.form.get('title')
        content = request.form.get('content')
        
        # 创建新文章，关联当前登录用户
        post = Post(title=title, content=content, user_id=session['user_id'])
        # 添加到数据库
        db.session.add(post)
        # 提交事务
        db.session.commit()
        
        # 发表成功，显示提示并跳转到首页
        flash('文章发布成功！', 'success')
        return redirect(url_for('index'))
    
    # GET请求，渲染发表文章页面
    return render_template('create_post.html')


@app.route('/comment/<int:post_id>', methods=['POST'])
def add_comment(post_id):
    """添加评论路由 - 处理评论发表请求"""
    # 检查用户是否登录
    if 'user_id' not in session:
        # 未登录，显示提示并跳转到登录页
        flash('请先登录！', 'error')
        return redirect(url_for('login'))
    
    # 获取表单提交的评论内容
    content = request.form.get('content')
    # 创建新评论，关联当前登录用户和文章
    comment = Comment(content=content, post_id=post_id, user_id=session['user_id'])
    # 添加到数据库
    db.session.add(comment)
    # 提交事务
    db.session.commit()
    
    # 评论成功，显示提示并跳转到文章详情页
    flash('评论成功！', 'success')
    return redirect(url_for('post_detail', post_id=post_id))


@app.route('/delete_post/<int:post_id>')
def delete_post(post_id):
    """删除文章路由 - 处理文章删除请求"""
    # 检查用户是否登录
    if 'user_id' not in session:
        # 未登录，显示提示并跳转到登录页
        flash('请先登录！', 'error')
        return redirect(url_for('login'))
    
    # 根据ID查询文章
    post = Post.query.get_or_404(post_id)
    # 检查当前用户是否为文章作者
    if post.user_id != session['user_id']:
        # 不是作者，显示错误提示
        flash('无权删除此文章！', 'error')
        return redirect(url_for('index'))
    
    # 删除文章
    db.session.delete(post)
    # 提交事务
    db.session.commit()
    
    # 删除成功，显示提示并跳转到首页
    flash('文章已删除！', 'success')
    return redirect(url_for('index'))


@app.route('/delete_comment/<int:comment_id>/<int:post_id>')
def delete_comment(comment_id, post_id):
    """删除评论路由 - 处理评论删除请求"""
    # 检查用户是否登录
    if 'user_id' not in session:
        # 未登录，显示提示并跳转到登录页
        flash('请先登录！', 'error')
        return redirect(url_for('login'))
    
    # 根据ID查询评论
    comment = Comment.query.get_or_404(comment_id)
    # 检查当前用户是否为评论作者
    if comment.user_id != session['user_id']:
        # 不是作者，显示错误提示
        flash('无权删除此评论！', 'error')
        return redirect(url_for('post_detail', post_id=post_id))
    
    # 删除评论
    db.session.delete(comment)
    # 提交事务
    db.session.commit()
    
    # 删除成功，显示提示并跳转到文章详情页
    flash('评论已删除！', 'success')
    return redirect(url_for('post_detail', post_id=post_id))


@app.before_request
def before_request():
    """请求前钩子函数 - 记录请求开始时间和基本信息"""
    # 记录请求开始时间
    g.start_time = time.time()
    # 记录请求基本信息
    logger.info(f"请求开始 - {request.method} {request.url} - IP: {request.remote_addr}")


@app.after_request
def after_request(response):
    """请求后钩子函数 - 记录请求处理时间和响应状态"""
    # 计算请求处理时间
    processing_time = time.time() - g.start_time
    # 记录请求结束信息
    logger.info(f"请求结束 - {request.method} {request.url} - 状态码: {response.status_code} - 处理时间: {processing_time:.4f}s")
    return response


# 错误处理页面
@app.errorhandler(404)
def page_not_found(error):
    """404错误处理 - 页面未找到"""
    logger.error(f"404错误 - {request.url} - IP: {request.remote_addr}")
    return render_template('error.html', error_code=404, error_message='页面未找到'), 404


@app.errorhandler(500)
def internal_server_error(error):
    """500错误处理 - 服务器内部错误"""
    logger.error(f"500错误 - {request.url} - IP: {request.remote_addr} - 错误信息: {str(error)}")
    return render_template('error.html', error_code=500, error_message='服务器内部错误'), 500


@app.errorhandler(403)
def forbidden(error):
    """403错误处理 - 禁止访问"""
    logger.error(f"403错误 - {request.url} - IP: {request.remote_addr}")
    return render_template('error.html', error_code=403, error_message='禁止访问'), 403


# 应用入口
if __name__ == '__main__':
    # 确保所有表存在
    with app.app_context():
        db.create_all()
        logger.info("应用启动 - 数据库表已初始化")

    if app.config['SECRET_KEY'] == 'dev-secret-key-change-me':
        logger.warning("SECRET_KEY 未配置，当前使用默认值（不建议用于生产环境）")

    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', '5000'))
    debug = os.environ.get('FLASK_DEBUG', '0') == '1'

    logger.info(f"应用启动 - 监听地址: {host}:{port} - debug={debug}")
    app.run(host=host, port=port, debug=debug)
