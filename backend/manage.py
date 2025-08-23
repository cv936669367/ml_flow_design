#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Management script for AI Flow Design backend.

This script provides command-line interface for database migrations
and other administrative tasks.

Usage:
    python manage.py db init     # 初始化迁移环境
    python manage.py db migrate  # 创建新的迁移文件
    python manage.py db upgrade  # 应用迁移到数据库
    python manage.py db downgrade # 回滚迁移
    python manage.py create-admin # 创建管理员用户
    python manage.py init-data   # 初始化基础数据
"""

import os
import sys
import click
from flask.cli import with_appcontext
from flask_migrate import init, migrate, upgrade, downgrade

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models import db

# 创建Flask应用实例
app = create_app()


@click.group()
def cli():
    """AI Flow Design 管理命令行工具"""
    pass


@cli.group()
def db():
    """数据库管理命令"""
    pass


@db.command()
@with_appcontext
def init():
    """初始化数据库迁移环境"""
    try:
        from flask_migrate import init as migrate_init

        migrate_init()
        click.echo("✅ 数据库迁移环境初始化成功！")
        click.echo("📁 迁移文件将保存在 migrations/ 目录中")
    except Exception as e:
        click.echo(f"❌ 初始化失败: {str(e)}")
        sys.exit(1)


@db.command()
@click.option("-m", "--message", default="Auto migration", help="迁移描述信息")
@with_appcontext
def migrate(message):
    """创建新的数据库迁移文件"""
    try:
        from flask_migrate import migrate as migrate_db

        migrate_db(message=message)
        click.echo(f"✅ 迁移文件创建成功: {message}")
        click.echo(
            "💡 请检查生成的迁移文件，确认无误后执行 'python manage.py db upgrade'"
        )
    except Exception as e:
        click.echo(f"❌ 创建迁移失败: {str(e)}")
        sys.exit(1)


@db.command()
@with_appcontext
def upgrade():
    """应用数据库迁移"""
    try:
        from flask_migrate import upgrade as upgrade_db

        upgrade_db()
        click.echo("✅ 数据库迁移应用成功！")
    except Exception as e:
        click.echo(f"❌ 应用迁移失败: {str(e)}")
        sys.exit(1)


@db.command()
@with_appcontext
def downgrade():
    """回滚数据库迁移"""
    try:
        from flask_migrate import downgrade as downgrade_db

        downgrade_db()
        click.echo("✅ 数据库迁移回滚成功！")
    except Exception as e:
        click.echo(f"❌ 回滚迁移失败: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    with app.app_context():
        cli()
