# src/models/user_model.py
import sqlite3
import hashlib
import os
from datetime import datetime
import json


class UserDatabase:
    def __init__(self, db_path='C:/Users/xyh/ecommerce-analysis/ecommerce-analysis/data/users.db'):
        """初始化用户数据库"""
        self.db_path = db_path
        self.init_database()

    def init_database(self):
        """初始化数据库表"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 创建用户表
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS users
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           username
                           TEXT
                           UNIQUE
                           NOT
                           NULL,
                           email
                           TEXT
                           UNIQUE,
                           password_hash
                           TEXT
                           NOT
                           NULL,
                           full_name
                           TEXT,
                           role
                           TEXT
                           DEFAULT
                           'user',
                           created_at
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP,
                           last_login
                           TIMESTAMP,
                           is_active
                           INTEGER
                           DEFAULT
                           1
                       )
                       ''')

        # 创建用户活动日志表
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS user_activity
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           user_id
                           INTEGER,
                           activity_type
                           TEXT,
                           description
                           TEXT,
                           ip_address
                           TEXT,
                           user_agent
                           TEXT,
                           created_at
                           TIMESTAMP
                           DEFAULT
                           CURRENT_TIMESTAMP,
                           FOREIGN
                           KEY
                       (
                           user_id
                       ) REFERENCES users
                       (
                           id
                       )
                           )
                       ''')

        # 创建默认管理员用户（如果不存在）
        admin_password = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute('''
                       INSERT
                       OR IGNORE INTO users (username, email, password_hash, full_name, role)
        VALUES (?, ?, ?, ?, ?)
                       ''', ('admin', 'admin@ecommerce.com', admin_password, '系统管理员', 'admin'))

        # 创建默认测试用户
        test_password = hashlib.sha256("user123".encode()).hexdigest()
        cursor.execute('''
                       INSERT
                       OR IGNORE INTO users (username, email, password_hash, full_name, role)
        VALUES (?, ?, ?, ?, ?)
                       ''', ('user', 'user@ecommerce.com', test_password, '测试用户', 'user'))

        conn.commit()
        conn.close()

        print(f"数据库已初始化: {self.db_path}")

    def hash_password(self, password):
        """哈希密码"""
        return hashlib.sha256(password.encode()).hexdigest()

    def register_user(self, username, password, email=None, full_name=None):
        """注册新用户"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 检查用户名是否已存在
            cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
            if cursor.fetchone():
                return False, "用户名已存在"

            # 检查邮箱是否已存在（如果提供了邮箱）
            if email:
                cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
                if cursor.fetchone():
                    return False, "邮箱已被注册"

            # 哈希密码
            password_hash = self.hash_password(password)

            # 插入新用户
            cursor.execute('''
                           INSERT INTO users (username, email, password_hash, full_name)
                           VALUES (?, ?, ?, ?)
                           ''', (username, email, password_hash, full_name))

            user_id = cursor.lastrowid

            # 记录注册活动
            cursor.execute('''
                           INSERT INTO user_activity (user_id, activity_type, description)
                           VALUES (?, ?, ?)
                           ''', (user_id, 'register', '用户注册'))

            conn.commit()
            conn.close()

            return True, "注册成功"

        except Exception as e:
            return False, f"注册失败: {str(e)}"

    def authenticate_user(self, username, password):
        """验证用户登录"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 获取用户信息
            cursor.execute('''
                           SELECT id, username, password_hash, role, full_name, email
                           FROM users
                           WHERE username = ?
                             AND is_active = 1
                           ''', (username,))

            user = cursor.fetchone()

            if not user:
                return False, "用户名或密码错误"

            user_id, username, stored_hash, role, full_name, email = user

            # 验证密码
            input_hash = self.hash_password(password)

            if input_hash != stored_hash:
                return False, "用户名或密码错误"

            # 更新最后登录时间
            cursor.execute('''
                           UPDATE users
                           SET last_login = CURRENT_TIMESTAMP
                           WHERE id = ?
                           ''', (user_id,))

            # 记录登录活动
            cursor.execute('''
                           INSERT INTO user_activity (user_id, activity_type, description)
                           VALUES (?, ?, ?)
                           ''', (user_id, 'login', '用户登录'))

            conn.commit()
            conn.close()

            user_info = {
                'id': user_id,
                'username': username,
                'role': role,
                'full_name': full_name,
                'email': email
            }

            return True, user_info

        except Exception as e:
            return False, f"登录失败: {str(e)}"

    def get_user_by_id(self, user_id):
        """根据ID获取用户信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                           SELECT id, username, email, full_name, role, created_at, last_login
                           FROM users
                           WHERE id = ?
                             AND is_active = 1
                           ''', (user_id,))

            user = cursor.fetchone()
            conn.close()

            if user:
                return {
                    'id': user[0],
                    'username': user[1],
                    'email': user[2],
                    'full_name': user[3],
                    'role': user[4],
                    'created_at': user[5],
                    'last_login': user[6]
                }
            return None

        except Exception as e:
            print(f"获取用户信息失败: {str(e)}")
            return None

    def update_user_profile(self, user_id, full_name=None, email=None):
        """更新用户资料"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            updates = []
            params = []

            if full_name:
                updates.append("full_name = ?")
                params.append(full_name)

            if email:
                # 检查邮箱是否已被其他用户使用
                cursor.execute('SELECT id FROM users WHERE email = ? AND id != ?', (email, user_id))
                if cursor.fetchone():
                    return False, "邮箱已被其他用户使用"

                updates.append("email = ?")
                params.append(email)

            if not updates:
                return False, "没有要更新的信息"

            params.append(user_id)

            query = f"UPDATE users SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)

            # 记录活动
            cursor.execute('''
                           INSERT INTO user_activity (user_id, activity_type, description)
                           VALUES (?, ?, ?)
                           ''', (user_id, 'update_profile', '更新个人资料'))

            conn.commit()
            conn.close()

            return True, "资料更新成功"

        except Exception as e:
            return False, f"更新失败: {str(e)}"

    def change_password(self, user_id, old_password, new_password):
        """修改密码"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 验证旧密码
            cursor.execute('SELECT password_hash FROM users WHERE id = ?', (user_id,))
            result = cursor.fetchone()

            if not result:
                return False, "用户不存在"

            stored_hash = result[0]
            old_hash = self.hash_password(old_password)

            if old_hash != stored_hash:
                return False, "旧密码错误"

            # 更新为新密码
            new_hash = self.hash_password(new_password)
            cursor.execute('UPDATE users SET password_hash = ? WHERE id = ?', (new_hash, user_id))

            # 记录活动
            cursor.execute('''
                           INSERT INTO user_activity (user_id, activity_type, description)
                           VALUES (?, ?, ?)
                           ''', (user_id, 'change_password', '修改密码'))

            conn.commit()
            conn.close()

            return True, "密码修改成功"

        except Exception as e:
            return False, f"修改密码失败: {str(e)}"

    def get_user_activity(self, user_id, limit=10):
        """获取用户活动日志"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                           SELECT activity_type, description, created_at
                           FROM user_activity
                           WHERE user_id = ?
                           ORDER BY created_at DESC LIMIT ?
                           ''', (user_id, limit))

            activities = []
            for row in cursor.fetchall():
                activities.append({
                    'activity_type': row[0],
                    'description': row[1],
                    'created_at': row[2]
                })

            conn.close()
            return activities

        except Exception as e:
            print(f"获取活动日志失败: {str(e)}")
            return []

    def logout_user(self, user_id):
        """用户登出"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 记录登出活动
            cursor.execute('''
                           INSERT INTO user_activity (user_id, activity_type, description)
                           VALUES (?, ?, ?)
                           ''', (user_id, 'logout', '用户登出'))

            conn.commit()
            conn.close()
            return True

        except Exception as e:
            print(f"记录登出日志失败: {str(e)}")
            return False


# 创建全局数据库实例
user_db = UserDatabase()