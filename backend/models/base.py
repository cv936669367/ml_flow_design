#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Base model class for all database models.
"""

import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Integer, Text
from sqlalchemy.dialects.postgresql import UUID
from .database import db


class BaseModel(db.Model):
    """
    基础模型类，包含所有表的公共字段
    """

    __abstract__ = True

    # 主键ID，使用UUID，32位小写
    id = Column(
        String(32),
        primary_key=True,
        default=lambda: str(uuid.uuid4()).replace("-", "").lower(),
        comment="主键ID，32位小写UUID",
    )

    # 创建时间
    create_time = Column(
        DateTime, nullable=False, default=datetime.utcnow, comment="创建时间"
    )

    # 创建人
    create_by = Column(String(32), nullable=True, comment="创建人ID")

    # 更新人
    update_by = Column(String(32), nullable=True, comment="更新人ID")

    # 更新时间
    update_time = Column(
        DateTime,
        nullable=True,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        comment="更新时间",
    )

    # 状态：1-正常，0-删除，2-禁用
    status = Column(
        Integer, nullable=False, default=1, comment="状态：1-正常，0-删除，2-禁用"
    )

    # 描述
    desc = Column(Text, nullable=True, comment="描述信息")

    # 排序字段
    order = Column(
        Integer, nullable=False, default=0, comment="排序字段，数值越小越靠前"
    )

    def to_dict(self):
        """
        将模型对象转换为字典
        """
        result = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if isinstance(value, datetime):
                value = value.isoformat()
            result[column.name] = value
        return result

    def update_from_dict(self, data):
        """
        从字典更新模型对象
        """
        for key, value in data.items():
            if hasattr(self, key) and key not in ["id", "create_time", "create_by"]:
                setattr(self, key, value)
        self.update_time = datetime.utcnow()

    def __repr__(self):
        return f"<{self.__class__.__name__}(id='{self.id}')>"

    # ==================== 实例方法 ====================

    def save(self):
        """
        保存当前实例到数据库
        """
        try:
            db.session.add(self)
            db.session.commit()
            return self
        except Exception as e:
            db.session.rollback()
            raise e

    def delete(self):
        """
        软删除当前实例（设置status为0）
        """
        try:
            self.status = 0
            self.update_time = datetime.utcnow()
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            raise e

    def hard_delete(self):
        """
        物理删除当前实例
        """
        try:
            db.session.delete(self)
            db.session.commit()
            return True
        except Exception as e:
            db.session.rollback()
            raise e

    def refresh(self):
        """
        刷新当前实例（从数据库重新加载）
        """
        db.session.refresh(self)
        return self

    def clone(self, **kwargs):
        """
        克隆当前实例（创建一个新的实例）
        """
        # 获取当前实例的所有属性
        data = self.to_dict()
        # 移除主键和时间戳字段
        data.pop("id", None)
        data.pop("create_time", None)
        data.pop("update_time", None)
        # 更新传入的参数
        data.update(kwargs)
        # 创建新实例
        return self.__class__(**data)

    # ==================== 类方法 ====================

    @classmethod
    def create(cls, **kwargs):
        """
        创建新记录
        """
        try:
            instance = cls(**kwargs)
            db.session.add(instance)
            db.session.commit()
            return instance
        except Exception as e:
            db.session.rollback()
            raise e

    @classmethod
    def get_by_id(cls, id):
        """
        根据ID获取记录
        """
        return cls.query.filter_by(id=id, status=1).first()

    @classmethod
    def get_by_ids(cls, ids):
        """
        根据ID列表批量获取记录
        """
        return cls.query.filter(cls.id.in_(ids), cls.status == 1).all()

    @classmethod
    def get_all(cls, status=1):
        """
        获取所有记录（默认只获取正常状态）
        """
        query = cls.query
        if status is not None:
            query = query.filter_by(status=status)
        return query.order_by(cls.order.asc(), cls.create_time.desc()).all()

    @classmethod
    def get_list(cls, page=1, per_page=20, status=1, **filters):
        """
        分页查询
        """
        query = cls.query

        # 状态过滤
        if status is not None:
            query = query.filter_by(status=status)

        # 其他过滤条件
        for key, value in filters.items():
            if hasattr(cls, key) and value is not None:
                query = query.filter(getattr(cls, key) == value)

        # 排序
        query = query.order_by(cls.order.asc(), cls.create_time.desc())

        # 分页
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        return {
            "items": pagination.items,
            "total": pagination.total,
            "page": page,
            "per_page": per_page,
            "pages": pagination.pages,
            "has_prev": pagination.has_prev,
            "has_next": pagination.has_next,
        }

    @classmethod
    def count(cls, **filters):
        """
        统计记录数量
        """
        query = cls.query

        # 过滤条件
        for key, value in filters.items():
            if hasattr(cls, key) and value is not None:
                query = query.filter(getattr(cls, key) == value)

        return query.count()

    @classmethod
    def exists(cls, id):
        """
        检查记录是否存在
        """
        return cls.query.filter_by(id=id, status=1).first() is not None

    @classmethod
    def bulk_create(cls, data_list):
        """
        批量创建记录
        """
        try:
            instances = []
            for data in data_list:
                instance = cls(**data)
                instances.append(instance)

            db.session.add_all(instances)
            db.session.commit()
            return instances
        except Exception as e:
            db.session.rollback()
            raise e

    @classmethod
    def bulk_update(cls, data_list):
        """
        批量更新记录
        data_list: [{'id': 'xxx', 'field1': 'value1', ...}, ...]
        """
        try:
            updated_count = 0
            for data in data_list:
                if "id" not in data:
                    continue

                record_id = data.pop("id")
                data["update_time"] = datetime.utcnow()

                result = cls.query.filter_by(id=record_id).update(data)
                updated_count += result

            db.session.commit()
            return updated_count
        except Exception as e:
            db.session.rollback()
            raise e

    @classmethod
    def delete_by_id(cls, id):
        """
        根据ID软删除记录
        """
        try:
            result = cls.query.filter_by(id=id).update(
                {"status": 0, "update_time": datetime.utcnow()}
            )
            db.session.commit()
            return result > 0
        except Exception as e:
            db.session.rollback()
            raise e

    @classmethod
    def delete_by_ids(cls, ids):
        """
        根据ID列表批量软删除记录
        """
        try:
            result = cls.query.filter(cls.id.in_(ids)).update(
                {"status": 0, "update_time": datetime.utcnow()},
                synchronize_session=False,
            )
            db.session.commit()
            return result
        except Exception as e:
            db.session.rollback()
            raise e

    @classmethod
    def hard_delete_by_id(cls, id):
        """
        根据ID物理删除记录
        """
        try:
            instance = cls.query.filter_by(id=id).first()
            if instance:
                db.session.delete(instance)
                db.session.commit()
                return True
            return False
        except Exception as e:
            db.session.rollback()
            raise e

    # ==================== 查询辅助方法 ====================

    @classmethod
    def filter_by(cls, **kwargs):
        """
        条件过滤
        返回查询对象，可以继续链式调用
        """
        query = cls.query
        for key, value in kwargs.items():
            if hasattr(cls, key) and value is not None:
                query = query.filter(getattr(cls, key) == value)
        return query

    @classmethod
    def order_by(cls, *args):
        """
        排序
        返回查询对象，可以继续链式调用

        使用示例:
        Model.order_by(Model.create_time.desc())
        Model.order_by('create_time')
        Model.order_by('-create_time')  # 降序
        """
        query = cls.query

        for arg in args:
            if isinstance(arg, str):
                # 字符串形式的排序
                if arg.startswith("-"):
                    # 降序
                    field_name = arg[1:]
                    if hasattr(cls, field_name):
                        query = query.order_by(getattr(cls, field_name).desc())
                else:
                    # 升序
                    if hasattr(cls, arg):
                        query = query.order_by(getattr(cls, arg).asc())
            else:
                # SQLAlchemy表达式
                query = query.order_by(arg)

        return query

    # ==================== 便捷查询方法 ====================

    @classmethod
    def find(cls, **kwargs):
        """
        查找单个记录（便捷方法）
        """
        return cls.filter_by(**kwargs).first()

    @classmethod
    def find_all(cls, **kwargs):
        """
        查找所有匹配记录（便捷方法）
        """
        return cls.filter_by(**kwargs).all()

    @classmethod
    def get_or_create(cls, defaults=None, **kwargs):
        """
        获取或创建记录
        """
        instance = cls.find(**kwargs)
        if instance:
            return instance, False
        else:
            params = kwargs.copy()
            if defaults:
                params.update(defaults)
            return cls.create(**params), True
