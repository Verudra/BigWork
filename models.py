# -*- coding: utf-8 -*-
"""
数据库模型定义文件

定义了以下模型：
1. User - 用户模型
2. Post - 文章模型
3. Comment - 评论模型
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# 创建SQLAlchemy实例
db = SQLAlchemy()


class User(db.Model):
    """用户模型
    
    属性：
        id: 用户ID（主键）
        username: 用户名（唯一）
        password: 密码（哈希加密）
        posts: 关联的文章列表
        comments: 关联的评论列表
    """
    # 主键字段，自动递增
    id = db.Column(db.Integer, primary_key=True)
    # 用户名，唯一，非空，最大长度80字符
    username = db.Column(db.String(80), unique=True, nullable=False)
    # 密码，非空，最大长度200字符（用于存储哈希值）
    password = db.Column(db.String(200), nullable=False)
    # 关联文章，backref='author'表示可以通过post.author访问文章作者
    posts = db.relationship('Post', backref='author', lazy=True)
    # 关联评论，backref='author'表示可以通过comment.author访问评论作者
    comments = db.relationship('Comment', backref='author', lazy=True)


class Post(db.Model):
    """文章模型
    
    属性：
        id: 文章ID（主键）
        title: 文章标题
        content: 文章内容
        created_at: 创建时间
        user_id: 作者ID（外键）
        comments: 关联的评论列表
    """
    # 主键字段，自动递增
    id = db.Column(db.Integer, primary_key=True)
    # 文章标题，非空，最大长度200字符
    title = db.Column(db.String(200), nullable=False)
    # 文章内容，非空，文本类型
    content = db.Column(db.Text, nullable=False)
    # 创建时间，默认为当前时间
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # 外键，关联User表的id字段
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # 关联评论，当文章删除时，关联的评论也会被删除（cascade='all, delete-orphan'）
    comments = db.relationship('Comment', backref='post', lazy=True, cascade='all, delete-orphan')


class Comment(db.Model):
    """评论模型
    
    属性：
        id: 评论ID（主键）
        content: 评论内容
        created_at: 创建时间
        post_id: 文章ID（外键）
        user_id: 评论者ID（外键）
    """
    # 主键字段，自动递增
    id = db.Column(db.Integer, primary_key=True)
    # 评论内容，非空，文本类型
    content = db.Column(db.Text, nullable=False)
    # 创建时间，默认为当前时间
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # 外键，关联Post表的id字段
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    # 外键，关联User表的id字段
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
