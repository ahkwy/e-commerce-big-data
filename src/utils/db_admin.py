# src/utils/db_admin.py
import sqlite3
import pandas as pd
from src.models.user_model import user_db
import getpass


def admin_menu():
    """管理员菜单"""
    print("=" * 60)
    print("用户数据库管理工具")
    print("=" * 60)

    # 验证管理员权限
    print("\n请先验证管理员身份:")
    username = input("管理员用户名: ").strip()
    password = getpass.getpass("管理员密码: ").strip()

    success, result = user_db.authenticate_user(username, password)

    if not success or result.get('role') != 'admin':
        print("❌ 无管理员权限")
        return

    print(f"\n✅ 欢迎, {result['full_name'] or result['username']}!")

    while True:
        print("\n" + "=" * 60)
        print("数据库管理选项:")
        print("1. 📋 查看所有用户")
        print("2. 📝 查看用户活动日志")
        print("3. 🔑 重置用户密码")
        print("4. ⚠️  禁用/启用用户")
        print("5. 📊 导出用户数据")
        print("6. 🆕 创建新用户")
        print("7. 📈 系统统计")
        print("8. 🚪 退出")

        choice = input("\n请选择操作 (1-8): ").strip()

        if choice == "1":
            show_all_users()
        elif choice == "2":
            show_user_activities()
        elif choice == "3":
            reset_user_password()
        elif choice == "4":
            toggle_user_status()
        elif choice == "5":
            export_user_data()
        elif choice == "6":
            create_new_user()
        elif choice == "7":
            show_system_stats()
        elif choice == "8":
            print("退出管理工具")
            break
        else:
            print("无效选项")


def show_all_users():
    """显示所有用户"""
    try:
        conn = sqlite3.connect(user_db.db_path)
        query = '''
                SELECT id, \
                       username, \
                       email, \
                       full_name, \
                       role,
                       created_at, \
                       last_login, \
                       is_active
                FROM users
                ORDER BY id \
                '''
        df = pd.read_sql_query(query, conn)
        conn.close()

        print("\n📋 所有用户列表:")
        print("=" * 100)
        print(df.to_string())
        print("=" * 100)

        print(f"\n📊 统计:")
        print(f"  总用户数: {len(df)}")
        print(f"  管理员数: {len(df[df['role'] == 'admin'])}")
        print(f"  普通用户数: {len(df[df['role'] == 'user'])}")
        print(f"  活跃用户数: {len(df[df['is_active'] == 1])}")
        print(f"  禁用用户数: {len(df[df['is_active'] == 0])}")

    except Exception as e:
        print(f"❌ 查询用户失败: {str(e)}")


def show_user_activities():
    """显示用户活动日志"""
    try:
        conn = sqlite3.connect(user_db.db_path)
        query = '''
                SELECT u.username, a.activity_type, a.description, a.created_at
                FROM user_activity a
                         JOIN users u ON a.user_id = u.id
                ORDER BY a.created_at DESC LIMIT 100 \
                '''
        df = pd.read_sql_query(query, conn)
        conn.close()

        print("\n📝 最近活动日志 (最近100条):")
        print("=" * 120)

        if len(df) > 0:
            for i, (_, row) in enumerate(df.iterrows(), 1):
                print(f"{i:3d}. [{row['created_at']}] {row['username']} - {row['activity_type']}: {row['description']}")
        else:
            print("暂无活动记录")

        print("=" * 120)

        # 活动统计
        activity_counts = df['activity_type'].value_counts()
        print("\n📊 活动统计:")
        for activity_type, count in activity_counts.items():
            print(f"  {activity_type}: {count}次")

    except Exception as e:
        print(f"❌ 查询活动日志失败: {str(e)}")


def reset_user_password():
    """重置用户密码"""
    username = input("请输入要重置密码的用户名: ").strip()

    if not username:
        print("❌ 用户名不能为空")
        return

    try:
        conn = sqlite3.connect(user_db.db_path)
        cursor = conn.cursor()

        # 检查用户是否存在
        cursor.execute('SELECT id, full_name FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()

        if not user:
            print(f"❌ 用户 '{username}' 不存在")
            return

        user_id, full_name = user
        print(f"\n用户信息:")
        print(f"  用户名: {username}")
        print(f"  姓名: {full_name or '未设置'}")

        # 确认操作
        confirm = input(f"\n⚠️  确认要重置用户 '{username}' 的密码吗？(y/n): ").strip().lower()
        if confirm != 'y':
            print("操作已取消")
            return

        new_password = getpass.getpass("请输入新密码: ").strip()
        if len(new_password) < 6:
            print("❌ 密码长度至少6位")
            return

        confirm_password = getpass.getpass("请确认新密码: ").strip()
        if new_password != confirm_password:
            print("❌ 两次输入的密码不一致")
            return

        # 更新密码
        new_hash = user_db.hash_password(new_password)
        cursor.execute('UPDATE users SET password_hash = ? WHERE username = ?',
                       (new_hash, username))

        # 记录活动
        cursor.execute('''
                       INSERT INTO user_activity (user_id, activity_type, description)
                       VALUES (?, ?, ?)
                       ''', (user_id, 'admin_reset_password', '管理员重置密码'))

        conn.commit()
        conn.close()

        print(f"✅ 用户 '{username}' 密码已重置成功")

    except Exception as e:
        print(f"❌ 重置密码失败: {str(e)}")


def toggle_user_status():
    """切换用户状态"""
    username = input("请输入用户名: ").strip()

    if not username:
        print("❌ 用户名不能为空")
        return

    try:
        conn = sqlite3.connect(user_db.db_path)
        cursor = conn.cursor()

        # 获取当前状态
        cursor.execute('SELECT id, is_active, full_name FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()

        if not user:
            print(f"❌ 用户 '{username}' 不存在")
            return

        user_id, is_active, full_name = user
        new_status = 0 if is_active else 1
        status_text = "禁用" if is_active else "启用"

        print(f"\n用户信息:")
        print(f"  用户名: {username}")
        print(f"  姓名: {full_name or '未设置'}")
        print(f"  当前状态: {'✅ 活跃' if is_active else '❌ 禁用'}")
        print(f"  新状态: {'✅ 活跃' if new_status else '❌ 禁用'}")

        # 确认操作
        confirm = input(f"\n⚠️  确认要{status_text}用户 '{username}' 吗？(y/n): ").strip().lower()
        if confirm != 'y':
            print("操作已取消")
            return

        # 更新状态
        cursor.execute('UPDATE users SET is_active = ? WHERE id = ?', (new_status, user_id))

        # 记录活动
        cursor.execute('''
                       INSERT INTO user_activity (user_id, activity_type, description)
                       VALUES (?, ?, ?)
                       ''', (user_id, 'admin_toggle_status', f'管理员{status_text}用户'))

        conn.commit()
        conn.close()

        print(f"✅ 用户 '{username}' 已{status_text}")

    except Exception as e:
        print(f"❌ 切换状态失败: {str(e)}")


def create_new_user():
    """创建新用户"""
    print("\n🆕 创建新用户")
    print("-" * 40)

    username = input("用户名: ").strip()
    if not username:
        print("❌ 用户名不能为空")
        return

    password = getpass.getpass("密码: ").strip()
    if len(password) < 6:
        print("❌ 密码长度至少6位")
        return

    confirm_password = getpass.getpass("确认密码: ").strip()
    if password != confirm_password:
        print("❌ 两次输入的密码不一致")
        return

    full_name = input("姓名 (可选): ").strip()
    email = input("邮箱 (可选): ").strip()

    role = input("角色 (admin/user, 默认: user): ").strip()
    if role not in ['admin', 'user']:
        role = 'user'

    print(f"\n用户信息:")
    print(f"  用户名: {username}")
    print(f"  姓名: {full_name or '未设置'}")
    print(f"  邮箱: {email or '未设置'}")
    print(f"  角色: {role}")

    confirm = input("\n确认创建此用户吗？(y/n): ").strip().lower()
    if confirm != 'y':
        print("操作已取消")
        return

    success, message = user_db.register_user(username, password, email, full_name)
    if success:
        # 如果指定了admin角色，更新角色
        if role == 'admin':
            try:
                conn = sqlite3.connect(user_db.db_path)
                cursor = conn.cursor()
                cursor.execute('UPDATE users SET role = ? WHERE username = ?', ('admin', username))
                conn.commit()
                conn.close()
                print(f"✅ 管理员用户 '{username}' 创建成功")
            except Exception as e:
                print(f"⚠️  用户创建成功，但设置角色失败: {str(e)}")
        else:
            print(f"✅ 用户 '{username}' 创建成功")
    else:
        print(f"❌ 创建用户失败: {message}")


def export_user_data():
    """导出用户数据"""
    try:
        conn = sqlite3.connect(user_db.db_path)

        # 导出用户数据
        users_df = pd.read_sql_query('SELECT * FROM users', conn)

        # 导出活动日志
        activities_df = pd.read_sql_query('SELECT * FROM user_activity', conn)

        conn.close()

        # 保存到Excel
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f'user_data_export_{timestamp}.xlsx'

        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            users_df.to_excel(writer, sheet_name='用户数据', index=False)
            activities_df.to_excel(writer, sheet_name='活动日志', index=False)

        print(f"✅ 数据已导出到: {filename}")
        print(f"   用户数据: {len(users_df)} 条记录")
        print(f"   活动日志: {len(activities_df)} 条记录")

    except Exception as e:
        print(f"❌ 导出数据失败: {str(e)}")
        print("请确保已安装openpyxl: pip install openpyxl")


def show_system_stats():
    """显示系统统计"""
    try:
        conn = sqlite3.connect(user_db.db_path)
        cursor = conn.cursor()

        print("\n📈 系统统计")
        print("=" * 40)

        # 用户统计
        cursor.execute('SELECT COUNT(*) FROM users')
        total_users = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM users WHERE role = "admin"')
        admin_users = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM users WHERE role = "user"')
        normal_users = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM users WHERE is_active = 1')
        active_users = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM users WHERE is_active = 0')
        inactive_users = cursor.fetchone()[0]

        print(f"👥 用户统计:")
        print(f"  总用户数: {total_users}")
        print(f"  管理员数: {admin_users}")
        print(f"  普通用户数: {normal_users}")
        print(f"  活跃用户数: {active_users}")
        print(f"  禁用用户数: {inactive_users}")

        # 活动统计
        cursor.execute('SELECT COUNT(*) FROM user_activity')
        total_activities = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM user_activity WHERE activity_type = "login"')
        login_activities = cursor.fetchone()[0]

        cursor.execute('SELECT COUNT(*) FROM user_activity WHERE activity_type = "register"')
        register_activities = cursor.fetchone()[0]

        print(f"\n📝 活动统计:")
        print(f"  总活动数: {total_activities}")
        print(f"  登录次数: {login_activities}")
        print(f"  注册次数: {register_activities}")

        # 最近活跃用户
        cursor.execute('''
                       SELECT u.username, MAX(a.created_at) as last_activity
                       FROM user_activity a
                                JOIN users u ON a.user_id = u.id
                       GROUP BY u.username
                       ORDER BY last_activity DESC LIMIT 5
                       ''')

        recent_users = cursor.fetchall()
        print(f"\n🔥 最近活跃用户 (前5名):")
        for i, (username, last_activity) in enumerate(recent_users, 1):
            print(f"  {i}. {username} - {last_activity}")

        conn.close()

    except Exception as e:
        print(f"❌ 获取系统统计失败: {str(e)}")


if __name__ == "__main__":
    try:
        admin_menu()
    except KeyboardInterrupt:
        print("\n\n👋 已退出管理工具")
    except Exception as e:
        print(f"\n❌ 程序异常: {str(e)}")