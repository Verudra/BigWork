# -*- coding: utf-8 -*-
"""
数据库测试脚本
用于检查数据库表和数据是否正确
"""

from app import app, db, Post, User, Comment

with app.app_context():
    # 打印数据库连接信息
    print("数据库URI:", app.config['SQLALCHEMY_DATABASE_URI'])
    
    # 检查数据库文件是否存在
    import os
    db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
    print("数据库文件存在:", os.path.exists(db_path))
    
    # 查询所有表
    print("\n数据库表列表:")
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    for table in tables:
        print(f"  - {table}")
    
    # 查询所有用户
    print("\n用户列表:")
    users = User.query.all()
    for user in users:
        print(f"  - 用户ID: {user.id}, 用户名: {user.username}")
    
    # 查询所有文章
    print("\n文章列表:")
    posts = Post.query.all()
    for post in posts:
        print(f"  - 文章ID: {post.id}, 标题: {post.title}, 作者ID: {post.user_id}")
    
    # 查询所有评论
    print("\n评论列表:")
    comments = Comment.query.all()
    for comment in comments:
        print(f"  - 评论ID: {comment.id}, 内容: {comment.content[:20]}..., 文章ID: {comment.post_id}, 作者ID: {comment.user_id}")
