# src/models/user_model.py
import sqlite3
import hashlib
import os
import base64
from datetime import datetime

from src.config import USERS_DB

# PBKDF2配置
PBKDF2_ITERATIONS = 600_000
HASH_ALGO = 'sha256'
SALT_LENGTH = 16
HASH_VERSION = 'pbkdf2-sha256'


def _generate_salt(length=SALT_LENGTH):
    return os.urandom(length)


def _pbkdf2_hash(password: str, salt: bytes) -> str:
    """使用PBKDF2-SHA256哈希密码，编码为可存储格式"""
    key = hashlib.pbkdf2_hmac(HASH_ALGO, password.encode('utf-8'), salt, PBKDF2_ITERATIONS)
    salt_b64 = base64.b64encode(salt).decode('ascii')
    key_b64 = base64.b64encode(key).decode('ascii')
    return f'${HASH_VERSION}${PBKDF2_ITERATIONS}${salt_b64}${key_b64}'


def _verify_pbkdf2(password: str, stored: str) -> bool:
    """验证PBKDF2哈希密码"""
    parts = stored.split('$')
    if len(parts) != 5:
        return False
    _, version, iterations_str, salt_b64, key_b64 = parts
    salt = base64.b64decode(salt_b64)
    iterations = int(iterations_str)
    key = hashlib.pbkdf2_hmac(version.split('-')[1] if '-' in version else 'sha256',
                               password.encode('utf-8'), salt, iterations)
    expected = base64.b64encode(key).decode('ascii')
    return key_b64 == expected


def is_pbkdf2_hash(stored: str) -> bool:
    return stored.startswith('$')


class UserDatabase:
    def __init__(self, db_path=None):
        """初始化用户数据库"""
        self.db_path = str(db_path or USERS_DB)
        self.init_database()

    def init_database(self):
        """初始化数据库表"""
        if self.db_path != ':memory:':
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE,
                password_hash TEXT NOT NULL,
                full_name TEXT,
                role TEXT DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active INTEGER DEFAULT 1
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_activity (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                activity_type TEXT,
                description TEXT,
                ip_address TEXT,
                user_agent TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')

        # 创建默认管理员用户
        admin_password = self.hash_password("admin123")
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, email, password_hash, full_name, role)
            VALUES (?, ?, ?, ?, ?)
        ''', ('admin', 'admin@ecommerce.com', admin_password, '系统管理员', 'admin'))

        # 创建默认测试用户
        test_password = self.hash_password("user123")
        cursor.execute('''
            INSERT OR IGNORE INTO users (username, email, password_hash, full_name, role)
            VALUES (?, ?, ?, ?, ?)
        ''', ('user', 'user@ecommerce.com', test_password, '测试用户', 'user'))

        conn.commit()
        conn.close()
        print(f"数据库已初始化: {self.db_path}")

    def hash_password(self, password):
        """使用PBKDF2-SHA256哈希密码（含盐）"""
        salt = _generate_salt()
        return _pbkdf2_hash(password, salt)

    def verify_password(self, password, stored_hash):
        """验证密码，兼容旧版SHA256"""
        if is_pbkdf2_hash(stored_hash):
            return _verify_pbkdf2(password, stored_hash)
        # 兼容旧的SHA256哈希
        return hashlib.sha256(password.encode()).hexdigest() == stored_hash

    def register_user(self, username, password, email=None, full_name=None):
        """注册新用户"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
            if cursor.fetchone():
                return False, "用户名已存在"

            if email:
                cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
                if cursor.fetchone():
                    return False, "邮箱已被注册"

            password_hash = self.hash_password(password)

            cursor.execute('''
                INSERT INTO users (username, email, password_hash, full_name)
                VALUES (?, ?, ?, ?)
            ''', (username, email, password_hash, full_name))

            user_id = cursor.lastrowid
            cursor.execute('''
                INSERT INTO user_activity (user_id, activity_type, description, created_at)
                VALUES (?, ?, ?, ?)
            ''', (user_id, 'register', '用户注册', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))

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

            cursor.execute('''
                SELECT id, username, password_hash, role, full_name, email
                FROM users WHERE username = ? AND is_active = 1
            ''', (username,))

            user = cursor.fetchone()
            if not user:
                return False, "用户名或密码错误"

            user_id, username, stored_hash, role, full_name, email = user

            if not self.verify_password(password, stored_hash):
                return False, "用户名或密码错误"

            # 如果是旧版SHA256哈希，自动升级到PBKDF2
            if not is_pbkdf2_hash(stored_hash):
                new_hash = self.hash_password(password)
                cursor.execute('UPDATE users SET password_hash = ? WHERE id = ?', (new_hash, user_id))

            cursor.execute('''
                UPDATE users SET last_login = ? WHERE id = ?
            ''', (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), user_id))

            cursor.execute('''
                INSERT INTO user_activity (user_id, activity_type, description, created_at)
                VALUES (?, ?, ?, ?)
            ''', (user_id, 'login', '用户登录', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))

            conn.commit()
            conn.close()

            return True, {
                'id': user_id,
                'username': username,
                'role': role,
                'full_name': full_name,
                'email': email
            }

        except Exception as e:
            return False, f"登录失败: {str(e)}"

    def get_user_by_id(self, user_id):
        """根据ID获取用户信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, username, email, full_name, role, created_at, last_login
                FROM users WHERE id = ? AND is_active = 1
            ''', (user_id,))
            user = cursor.fetchone()
            conn.close()
            if user:
                return {
                    'id': user[0], 'username': user[1], 'email': user[2],
                    'full_name': user[3], 'role': user[4], 'created_at': user[5],
                    'last_login': user[6]
                }
            return None
        except Exception:
            return None

    def update_user_profile(self, user_id, full_name=None, email=None):
        """更新用户资料"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            updates, params = [], []
            if full_name:
                updates.append("full_name = ?")
                params.append(full_name)
            if email:
                cursor.execute('SELECT id FROM users WHERE email = ? AND id != ?', (email, user_id))
                if cursor.fetchone():
                    return False, "邮箱已被其他用户使用"
                updates.append("email = ?")
                params.append(email)
            if not updates:
                return False, "没有要更新的信息"
            params.append(user_id)
            cursor.execute(f"UPDATE users SET {', '.join(updates)} WHERE id = ?", params)
            cursor.execute('''
                INSERT INTO user_activity (user_id, activity_type, description, created_at)
                VALUES (?, ?, ?, ?)
            ''', (user_id, 'update_profile', '更新个人资料', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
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
            cursor.execute('SELECT password_hash FROM users WHERE id = ?', (user_id,))
            result = cursor.fetchone()
            if not result:
                return False, "用户不存在"
            stored_hash = result[0]
            if not self.verify_password(old_password, stored_hash):
                return False, "旧密码错误"
            new_hash = self.hash_password(new_password)
            cursor.execute('UPDATE users SET password_hash = ? WHERE id = ?', (new_hash, user_id))
            cursor.execute('''
                INSERT INTO user_activity (user_id, activity_type, description, created_at)
                VALUES (?, ?, ?, ?)
            ''', (user_id, 'change_password', '修改密码', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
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
                FROM user_activity WHERE user_id = ?
                ORDER BY created_at DESC LIMIT ?
            ''', (user_id, limit))
            activities = [{'activity_type': r[0], 'description': r[1], 'created_at': r[2]} for r in cursor.fetchall()]
            conn.close()
            return activities
        except Exception:
            return []

    def logout_user(self, user_id):
        """用户登出"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO user_activity (user_id, activity_type, description, created_at)
                VALUES (?, ?, ?, ?)
            ''', (user_id, 'logout', '用户登出', datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
            conn.commit()
            conn.close()
            return True
        except Exception:
            return False


user_db = UserDatabase()
