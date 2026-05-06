# src/auth/auth_manager.py
import streamlit as st
from datetime import datetime, timedelta
import pandas as pd
import sqlite3
import os
import sys
import psutil
import platform
import json
import plotly.graph_objects as go

_project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from src.models.user_model import user_db
from src.config import DATA_DIR, RESULTS_DIR, PROJECT_ROOT


class AuthManager:
    def __init__(self):
        """初始化认证管理器"""
        self.init_session_state()

    def init_session_state(self):
        """初始化session_state"""
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'user_info' not in st.session_state:
            st.session_state.user_info = None
        if 'login_page' not in st.session_state:
            st.session_state.login_page = 'login'
        if 'db_stats' not in st.session_state:
            st.session_state.db_stats = {}

    def login(self, username, password):
        """用户登录"""
        success, result = user_db.authenticate_user(username, password)

        if success:
            st.session_state.authenticated = True
            st.session_state.user_info = result
            st.success(f"欢迎回来, {result['full_name'] or result['username']}!")
            st.rerun()
        else:
            st.error(result)

    def register(self, username, password, confirm_password, email=None, full_name=None):
        """用户注册"""
        # 验证输入
        if not username or not password:
            st.error("用户名和密码不能为空")
            return

        if password != confirm_password:
            st.error("两次输入的密码不一致")
            return

        # 密码强度检查
        if len(password) < 6:
            st.error("密码长度至少6位")
            return

        # 注册用户
        success, message = user_db.register_user(username, password, email, full_name)

        if success:
            st.success(message)
            # 切换到登录页面
            st.session_state.login_page = 'login'
            st.rerun()
        else:
            st.error(message)

    def logout(self):
        """用户登出"""
        if st.session_state.user_info:
            user_db.logout_user(st.session_state.user_info['id'])

        st.session_state.authenticated = False
        st.session_state.user_info = None
        st.success("已成功登出")
        st.rerun()

    def show_login_page(self):
        """显示登录页面"""
        st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
        * { font-family: 'Inter', sans-serif; }

        .login-container {
            max-width: 460px;
            margin: 60px auto;
            background: rgba(255, 255, 255, 0.9);
            backdrop-filter: blur(40px);
            -webkit-backdrop-filter: blur(40px);
            border: 1px solid rgba(255, 255, 255, 0.5);
            border-radius: 24px;
            padding: 40px 32px;
            box-shadow: 0 25px 80px rgba(0, 0, 0, 0.1);
        }

        .login-title {
            text-align: center;
            font-size: 1.8rem;
            font-weight: 800;
            background: linear-gradient(135deg, #667eea, #764ba2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 6px;
            letter-spacing: -0.5px;
        }
        .login-subtitle {
            text-align: center;
            color: #6c757d;
            font-size: 0.9rem;
            margin-bottom: 24px;
        }

        .login-tabs {
            display: flex;
            background: rgba(0,0,0,0.03);
            border-radius: 14px;
            padding: 4px;
            margin-bottom: 24px;
        }
        .login-tab {
            flex: 1;
            text-align: center;
            padding: 10px;
            border-radius: 11px;
            font-weight: 600;
            font-size: 0.9rem;
            color: #6c757d;
            transition: all 0.3s ease;
        }
        .login-tab.active {
            background: rgba(102, 126, 234, 0.15);
            color: #667eea;
        }

        .login-form-container h3 {
            color: #1a1a2e;
            font-size: 1.1rem;
            font-weight: 600;
            margin-bottom: 20px;
        }
        .login-form-container .stTextInput input {
            background: white !important;
            border: 1px solid rgba(0,0,0,0.12) !important;
            border-radius: 12px !important;
            color: #1a1a2e !important;
            padding: 12px 16px !important;
            font-size: 0.9rem !important;
        }
        .login-form-container .stTextInput input:focus {
            border-color: #667eea !important;
            box-shadow: 0 0 0 3px rgba(102,126,234,0.15) !important;
        }
        .login-form-container .stTextInput label {
            color: #495057 !important;
            font-weight: 500 !important;
        }
        .login-form-container .stCheckbox label {
            color: #6c757d !important;
        }

        .stButton > button {
            background: linear-gradient(135deg, #667eea, #764ba2) !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 12px 20px !important;
            font-weight: 600 !important;
            color: white !important;
            transition: all 0.3s ease !important;
        }
        .stButton > button:hover {
            transform: translateY(-2px) !important;
        }
        </style>
        """, unsafe_allow_html=True)

        # 设置全局背景
        st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(135deg, #f0f2f6 0%, #e8ecf1 50%, #f0f2f6 100%);
        }
        </style>
        """, unsafe_allow_html=True)

        st.markdown('<div class="login-container">', unsafe_allow_html=True)

        st.markdown("""
        <div style="text-align:center; font-size:3rem; margin-bottom:8px;">📊</div>
        <div class="login-title">电商数据分析平台</div>
        <div class="login-subtitle">基于 Spark 的大数据分析与可视化系统</div>
        """, unsafe_allow_html=True)

        # 登录/注册切换
        is_login = st.session_state.login_page == 'login'
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔑 登录", use_container_width=True, key="login_tab_btn",
                         type="primary" if is_login else "secondary"):
                st.session_state.login_page = 'login'
                st.rerun()
        with col2:
            if st.button("📝 注册", use_container_width=True, key="register_tab_btn",
                         type="primary" if not is_login else "secondary"):
                st.session_state.login_page = 'register'
                st.rerun()

        st.markdown('<div class="login-form-container">', unsafe_allow_html=True)

        if st.session_state.login_page == 'login':
            self.show_login_form()
        else:
            self.show_register_form()

        st.markdown("</div>", unsafe_allow_html=True)

        # 测试账户信息
        with st.expander("📋 测试账户信息", expanded=True):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**👑 管理员**")
                st.code("admin / admin123")
            with col2:
                st.markdown("**👤 普通用户**")
                st.code("user / user123")

        st.markdown("</div>", unsafe_allow_html=True)

        # 显示测试账户信息
        with st.expander("📋 测试账户信息", expanded=False):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**管理员账户**")
                st.code("用户名: admin\n密码: admin123")
            with col2:
                st.markdown("**普通用户账户**")
                st.code("用户名: user\n密码: user123")

            st.markdown("""
            **权限说明:**
            - 👑 管理员: 完整系统权限
            - 👤 普通用户: 查看分析报告
            """)

    def show_login_form(self):
        """显示登录表单"""
        st.markdown("### 用户登录")

        with st.form("login_form"):
            username = st.text_input("用户名", placeholder="请输入用户名", key="login_username")
            password = st.text_input("密码", type="password", placeholder="请输入密码", key="login_password")

            col1, col2 = st.columns([1, 2])
            with col1:
                remember_me = st.checkbox("记住我", key="remember_me")
            with col2:
                st.markdown("")
                st.markdown('<div class="forgot-link">忘记密码?</div>', unsafe_allow_html=True)

            submit_button = st.form_submit_button("🔓 登录系统", type="primary", use_container_width=True)

            if submit_button:
                if username and password:
                    self.login(username, password)
                else:
                    st.error("请输入用户名和密码")

    def show_register_form(self):
        """显示注册表单"""
        st.markdown("### 用户注册")

        with st.form("register_form"):
            username = st.text_input("用户名*", placeholder="请输入用户名（必填）", key="register_username")
            full_name = st.text_input("姓名", placeholder="请输入真实姓名", key="register_fullname")
            email = st.text_input("邮箱", placeholder="请输入邮箱", key="register_email")

            col1, col2 = st.columns(2)
            with col1:
                password = st.text_input("密码*", type="password", placeholder="至少6位字符", key="register_password")
            with col2:
                confirm_password = st.text_input("确认密码*", type="password", placeholder="再次输入密码",
                                                 key="register_confirm_password")

            # 密码强度指示器
            if password:
                strength = len(password)
                if strength < 6:
                    st.warning("🔴 密码强度: 弱")
                elif strength < 10:
                    st.info("🟡 密码强度: 中等")
                else:
                    st.success("🟢 密码强度: 强")

            agree_terms = st.checkbox("我已阅读并同意服务条款和隐私政策", key="agree_terms")

            submit_button = st.form_submit_button("🚀 注册账户", type="primary", use_container_width=True)

            if submit_button:
                if not username or not password or not confirm_password:
                    st.error("带*号的为必填项")
                elif not agree_terms:
                    st.error("请同意服务条款和隐私政策")
                else:
                    self.register(username, password, confirm_password, email, full_name)

    def show_user_profile(self):
        """显示用户资料页面并返回菜单选项"""
        st.sidebar.markdown("---")

        # 用户信息卡片
        if st.session_state.user_info:
            user_info = st.session_state.user_info
            st.sidebar.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 20px;
                border-radius: 10px;
                margin-bottom: 20px;
            ">
                <div style="font-size: 1.3rem; font-weight: bold; margin-bottom: 5px;">
                    👤 {user_info.get('full_name') or user_info['username']}
                </div>
                <div style="font-size: 0.9rem; opacity: 0.9;">
                    {self.get_role_badge(user_info.get('role', 'user'))}
                </div>
            </div>
            """, unsafe_allow_html=True)

        # 用户菜单
        menu_options = ["仪表板", "我的资料", "修改密码", "活动日志", "系统信息"]

        if st.session_state.user_info and st.session_state.user_info.get('role') == 'admin':
            menu_options.append("系统管理")

        menu_option = st.sidebar.selectbox(
            "📂 用户中心",
            menu_options
        )

        # 登出按钮
        st.sidebar.markdown("---")
        if st.sidebar.button("🚪 退出登录", use_container_width=True, type="secondary"):
            self.logout()

        return menu_option

    def get_role_badge(self, role):
        """获取角色徽章"""
        badges = {
            'admin': '👑 管理员',
            'user': '👤 普通用户'
        }
        return badges.get(role, '👤 用户')

    def show_profile_page(self):
        """显示个人资料页面"""
        st.title("👤 我的资料")

        user_info = st.session_state.user_info
        full_info = user_db.get_user_by_id(user_info['id'])

        if full_info:
            col1, col2 = st.columns([1, 2])

            with col1:
                st.markdown("### 📋 基本信息")
                st.markdown(f"**用户名:** {full_info['username']}")
                st.markdown(f"**角色:** {full_info['role']}")
                st.markdown(f"**注册时间:** {full_info['created_at']}")
                st.markdown(f"**最后登录:** {full_info['last_login'] or '从未登录'}")

            with col2:
                st.markdown("### ✏️ 编辑资料")

                with st.form("profile_form"):
                    new_full_name = st.text_input("姓名", value=full_info['full_name'] or "")
                    new_email = st.text_input("邮箱", value=full_info['email'] or "")

                    col1, col2 = st.columns(2)
                    with col1:
                        if st.form_submit_button("💾 保存修改", use_container_width=True):
                            success, message = user_db.update_user_profile(
                                user_info['id'], new_full_name, new_email
                            )
                            if success:
                                st.success(message)
                                # 更新session中的用户信息
                                st.session_state.user_info['full_name'] = new_full_name
                                st.session_state.user_info['email'] = new_email
                                st.rerun()
                            else:
                                st.error(message)
                    with col2:
                        if st.form_submit_button("↩️ 取消", use_container_width=True):
                            st.rerun()

    def show_change_password_page(self):
        """显示修改密码页面"""
        st.title("🔐 修改密码")

        with st.form("change_password_form"):
            old_password = st.text_input("当前密码", type="password")
            new_password = st.text_input("新密码", type="password")
            confirm_password = st.text_input("确认新密码", type="password")

            # 密码强度检查
            if new_password:
                strength = len(new_password)
                if strength < 6:
                    st.warning("🔴 密码强度: 弱 (建议至少8位)")
                elif strength < 10:
                    st.info("🟡 密码强度: 中等")
                else:
                    st.success("🟢 密码强度: 强")

            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("🔑 修改密码", use_container_width=True):
                    if not old_password or not new_password or not confirm_password:
                        st.error("请填写所有密码字段")
                    elif new_password != confirm_password:
                        st.error("新密码与确认密码不一致")
                    elif len(new_password) < 6:
                        st.error("新密码长度至少6位")
                    else:
                        success, message = user_db.change_password(
                            st.session_state.user_info['id'], old_password, new_password
                        )
                        if success:
                            st.success(message)
                            st.balloons()
                        else:
                            st.error(message)
            with col2:
                if st.form_submit_button("↩️ 取消", use_container_width=True):
                    st.rerun()

    def show_activity_log_page(self):
        """显示活动日志页面 - 使用真实数据"""
        st.title("📝 活动日志")

        # 从数据库获取真实的活动日志
        user_id = st.session_state.user_info['id']
        activities = user_db.get_user_activity(user_id, limit=50)

        if activities:
            # 创建数据框以便更好显示
            activity_df = pd.DataFrame(activities)
            activity_df['时间'] = pd.to_datetime(activity_df['created_at'])
            activity_df = activity_df.sort_values('时间', ascending=False)

            st.markdown(f"**最近活动记录 (共{len(activity_df)}条):**")

            # 按天分组显示
            activity_df['日期'] = activity_df['时间'].dt.date

            for date, group in activity_df.groupby('日期', sort=False):
                st.markdown(f"### 📅 {date}")

                for _, activity in group.iterrows():
                    col1, col2 = st.columns([3, 2])
                    with col1:
                        icon = self.get_activity_icon(activity['activity_type'])
                        st.markdown(f"**{icon} {activity['activity_type']}**")
                        st.caption(activity['description'])
                    with col2:
                        time_str = activity['时间'].strftime('%H:%M:%S')
                        st.caption(f"🕐 {time_str}")

                    st.divider()

            # 显示统计信息
            st.markdown("### 📊 活动统计")
            col1, col2, col3 = st.columns(3)

            with col1:
                total_activities = len(activity_df)
                st.metric("总活动数", total_activities)

            with col2:
                login_count = len(activity_df[activity_df['activity_type'] == 'login'])
                st.metric("登录次数", login_count)

            with col3:
                today = datetime.now().date()
                today_activities = len(activity_df[activity_df['日期'] == today])
                st.metric("今日活动", today_activities)

        else:
            st.info("暂无活动记录")

    def get_activity_icon(self, activity_type):
        """获取活动图标"""
        icons = {
            'login': '🔑',
            'logout': '🚪',
            'register': '📝',
            'update_profile': '✏️',
            'change_password': '🔐',
            'admin_reset_password': '🔑',
            'admin_toggle_status': '⚙️'
        }
        return icons.get(activity_type, '📋')

    def show_system_info_page(self):
        """显示系统信息页面 - 使用真实系统信息"""
        st.title("ℹ️ 系统信息")

        # 获取真实系统信息
        system_info = self.get_real_system_info()

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 🚀 系统状态")

            # 数据库状态
            db_status = self.check_database_status()
            if db_status:
                st.success("✅ 数据库连接正常")
            else:
                st.error("❌ 数据库连接异常")

            # 数据文件状态
            data_files = self.check_data_files()
            if data_files['total'] > 0:
                st.success(f"✅ 数据文件正常 ({data_files['total']}个)")
            else:
                st.warning("⚠️ 未找到数据文件")

            st.info(f"👤 当前用户: {st.session_state.user_info['username']}")
            st.info(f"💼 用户角色: {st.session_state.user_info['role']}")

            # 真实的系统资源信息
            st.markdown("### 📊 系统资源")

            try:
                # CPU使用率
                cpu_usage = psutil.cpu_percent(interval=1)
                st.metric("CPU使用率", f"{cpu_usage:.1f}%")

                # 内存使用率
                memory = psutil.virtual_memory()
                memory_usage = memory.percent
                st.metric("内存使用率", f"{memory_usage:.1f}%")
                st.caption(f"可用: {memory.available // (1024 ** 3)}GB / 总共: {memory.total // (1024 ** 3)}GB")

                # 磁盘使用率
                disk = psutil.disk_usage('/')
                disk_usage = disk.percent
                st.metric("磁盘使用率", f"{disk_usage:.1f}%")
                st.caption(f"可用: {disk.free // (1024 ** 3)}GB / 总共: {disk.total // (1024 ** 3)}GB")

            except Exception as e:
                st.warning(f"无法获取系统资源: {str(e)}")
                # 使用模拟数据作为备选
                st.info("CPU使用率: 模拟数据")
                st.info("内存使用率: 模拟数据")

        with col2:
            st.markdown("### 🛠️ 系统功能")
            features = [
                ("✅", "用户认证与权限管理"),
                ("✅", "数据加载与清洗"),
                ("✅", "Spark大数据分析"),
                ("✅", "RFM客户价值分析"),
                ("✅", "交互式可视化仪表板"),
                ("✅", "实时数据监控"),
                ("✅", "系统管理工具")
            ]

            for icon, feature in features:
                st.markdown(f"{icon} {feature}")

            # 运行环境信息
            st.markdown("### 🌐 运行环境")
            st.code(f"""
Python版本: {sys.version.split()[0]}
Streamlit版本: {st.__version__}
操作系统: {platform.system()} {platform.release()}
处理器: {platform.processor()}
            """)

            st.markdown("### 📞 技术支持")
            st.markdown("如需技术支持，请联系:")
            st.markdown("📧 16080039888@qq.com")
            st.markdown("📱 15060759756")

            # 显示最近的数据更新时间
            if 'last_update' in st.session_state.db_stats:
                st.info(f"📅 数据最后更新: {st.session_state.db_stats['last_update']}")

    def show_system_admin_page(self):
        """显示系统管理页面（仅管理员）- 完善版本"""
        if not st.session_state.user_info or st.session_state.user_info.get('role') != 'admin':
            st.error("⚠️ 无管理员权限")
            return

        st.title("👑 系统管理")

        # 获取真实系统统计
        system_stats = self.get_system_statistics()

        tab1, tab2, tab3, tab4 = st.tabs(["用户管理", "系统设置", "数据管理", "系统监控"])

        with tab1:
            st.subheader("👥 用户管理")

            try:
                # 获取真实用户数据
                conn = sqlite3.connect(user_db.db_path)
                users_df = pd.read_sql_query(
                    "SELECT id, username, email, full_name, role, created_at, last_login, is_active FROM users", conn)
                conn.close()

                # 显示用户统计
                total_users = len(users_df)
                active_users = len(users_df[users_df['is_active'] == 1])
                admin_users = len(users_df[users_df['role'] == 'admin'])

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("总用户数", total_users)
                with col2:
                    st.metric("活跃用户", active_users)
                with col3:
                    st.metric("管理员", admin_users)

                # 用户操作区
                st.markdown("### 用户操作")

                col1, col2 = st.columns(2)
                with col1:
                    with st.expander("🆕 添加新用户", expanded=False):
                        self.add_new_user_form()

                with col2:
                    with st.expander("🔄 批量操作", expanded=False):
                        self.batch_user_operations()

                # 用户表格
                st.markdown("### 用户列表")
                st.dataframe(
                    users_df,
                    column_config={
                        "id": "ID",
                        "username": "用户名",
                        "email": "邮箱",
                        "full_name": "姓名",
                        "role": "角色",
                        "created_at": "注册时间",
                        "last_login": "最后登录",
                        "is_active": "状态"
                    },
                    use_container_width=True,
                    hide_index=True
                )

                # 搜索和筛选
                st.markdown("### 🔍 搜索用户")
                search_col1, search_col2 = st.columns(2)
                with search_col1:
                    search_term = st.text_input("搜索用户名或邮箱")
                with search_col2:
                    role_filter = st.selectbox("按角色筛选", ["全部", "admin", "user"])

                if search_term or role_filter != "全部":
                    filtered_df = users_df.copy()
                    if search_term:
                        filtered_df = filtered_df[
                            filtered_df['username'].str.contains(search_term, case=False, na=False) |
                            filtered_df['email'].str.contains(search_term, case=False, na=False)
                            ]
                    if role_filter != "全部":
                        filtered_df = filtered_df[filtered_df['role'] == role_filter]

                    st.write(f"找到 {len(filtered_df)} 个用户")
                    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

            except Exception as e:
                st.error(f"加载用户数据失败: {str(e)}")

        with tab2:
            st.subheader("⚙️ 系统设置")

            # 读取当前设置
            current_settings = self.load_system_settings()

            # 系统配置表单
            with st.form("system_settings_form"):
                system_name = st.text_input("系统名称", value=current_settings.get('system_name', '电商数据分析平台'))
                maintenance_mode = st.checkbox("维护模式", value=current_settings.get('maintenance_mode', False))

                data_refresh_interval = st.selectbox(
                    "数据刷新间隔",
                    ["5分钟", "15分钟", "30分钟", "1小时", "3小时", "6小时"],
                    index=["5分钟", "15分钟", "30分钟", "1小时", "3小时", "6小时"].index(
                        current_settings.get('data_refresh_interval', '30分钟')
                    )
                )

                log_retention = st.number_input("日志保留天数", min_value=1, max_value=365,
                                                value=current_settings.get('log_retention', 30))

                # 高级设置
                with st.expander("高级设置"):
                    max_users = st.number_input("最大用户数", min_value=10, max_value=10000,
                                                value=current_settings.get('max_users', 1000))
                    session_timeout = st.number_input("会话超时(分钟)", min_value=5, max_value=240,
                                                      value=current_settings.get('session_timeout', 30))

                col1, col2 = st.columns(2)
                with col1:
                    if st.form_submit_button("💾 保存设置", use_container_width=True):
                        settings = {
                            'system_name': system_name,
                            'maintenance_mode': maintenance_mode,
                            'data_refresh_interval': data_refresh_interval,
                            'log_retention': log_retention,
                            'max_users': max_users,
                            'session_timeout': session_timeout,
                            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                            'updated_by': st.session_state.user_info['username']
                        }
                        self.save_system_settings(settings)
                        st.success("系统设置已保存")
                        st.rerun()

                with col2:
                    if st.form_submit_button("↩️ 恢复默认", use_container_width=True):
                        default_settings = self.get_default_settings()
                        self.save_system_settings(default_settings)
                        st.success("已恢复默认设置")
                        st.rerun()

        with tab3:
            st.subheader("🗃️ 数据管理")

            # 数据统计
            data_stats = self.get_data_statistics()

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("总数据量", f"{data_stats.get('total_records', 0):,} 条")
            with col2:
                st.metric("文件大小", f"{data_stats.get('total_size_mb', 0):.1f} MB")
            with col3:
                st.metric("最后更新", data_stats.get('last_updated', '未知'))

            # 数据操作
            st.markdown("### 数据操作")

            op_col1, op_col2, op_col3 = st.columns(3)

            with op_col1:
                if st.button("🔄 重新加载所有数据", use_container_width=True):
                    with st.spinner("正在重新加载数据..."):
                        result = self.reload_all_data()
                        if result:
                            st.success("数据重新加载任务已提交")
                        else:
                            st.error("数据重新加载失败")

            with op_col2:
                if st.button("🧹 清理临时文件", use_container_width=True):
                    with st.spinner("正在清理临时文件..."):
                        cleaned = self.clean_temp_files()
                        st.success(f"清理完成，释放 {cleaned:.1f} MB 空间")

            with op_col3:
                if st.button("📁 备份系统数据", use_container_width=True):
                    with st.spinner("正在备份数据..."):
                        backup_path = self.backup_system_data()
                        st.success(f"系统数据备份完成: {backup_path}")

            # 数据文件列表
            st.markdown("### 数据文件")
            data_files = self.list_data_files()

            if data_files:
                for file_info in data_files:
                    with st.container():
                        col1, col2, col3 = st.columns([3, 2, 1])
                        with col1:
                            st.markdown(f"**{file_info['name']}**")
                            st.caption(f"路径: {file_info['path']}")
                        with col2:
                            st.caption(f"大小: {file_info['size']}")
                            st.caption(f"修改时间: {file_info['modified']}")
                        with col3:
                            if st.button("查看", key=f"view_{file_info['name']}"):
                                st.session_state.current_file = file_info['path']
                                st.rerun()
                        st.divider()
            else:
                st.info("未找到数据文件")

        with tab4:
            st.subheader("📈 系统监控")

            # 实时系统监控
            st.markdown("### 实时监控")

            # 创建图表显示系统资源使用情况
            fig = self.create_system_monitoring_chart()
            if fig:
                st.plotly_chart(fig, use_container_width=True)

            # 系统日志
            st.markdown("### 系统日志")
            system_logs = self.get_system_logs(limit=20)

            if system_logs:
                for log in system_logs:
                    log_type = log.get('type', 'INFO')
                    color = {
                        'ERROR': '🔴',
                        'WARNING': '🟡',
                        'INFO': '🔵',
                        'SUCCESS': '🟢'
                    }.get(log_type, '⚪')

                    col1, col2 = st.columns([4, 1])
                    with col1:
                        st.markdown(f"{color} **{log['message']}**")
                    with col2:
                        st.caption(log['timestamp'])
                    st.divider()
            else:
                st.info("暂无系统日志")

            # 刷新按钮
            if st.button("🔄 刷新监控数据", use_container_width=True):
                st.rerun()

    def get_real_system_info(self):
        """获取真实的系统信息"""
        info = {
            'platform': platform.platform(),
            'python_version': sys.version,
            'streamlit_version': st.__version__,
            'processor': platform.processor(),
            'hostname': platform.node(),
            'os': platform.system(),
            'os_version': platform.version(),
            'cpu_count': psutil.cpu_count() if hasattr(psutil, 'cpu_count') else '未知',
            'total_memory': f"{psutil.virtual_memory().total // (1024 ** 3)} GB" if hasattr(psutil,
                                                                                            'virtual_memory') else '未知'
        }
        return info

    def check_database_status(self):
        """检查数据库状态"""
        try:
            conn = sqlite3.connect(user_db.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()
            conn.close()
            return len(tables) > 0
        except:
            return False

    def check_data_files(self):
        """检查数据文件状态"""
        data_dir = DATA_DIR
        if os.path.exists(data_dir):
            files = []
            for root, dirs, file_list in os.walk(data_dir):
                for file in file_list:
                    if file.endswith(('.csv', '.json', '.parquet', '.db')):
                        files.append(os.path.join(root, file))
            return {'total': len(files), 'files': files}
        return {'total': 0, 'files': []}

    def get_system_statistics(self):
        """获取系统统计数据"""
        stats = {}

        try:
            # 用户统计
            conn = sqlite3.connect(user_db.db_path)
            cursor = conn.cursor()

            # 用户数
            cursor.execute("SELECT COUNT(*) FROM users")
            stats['total_users'] = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
            stats['active_users'] = cursor.fetchone()[0]

            # 活动日志数
            cursor.execute("SELECT COUNT(*) FROM user_activity")
            stats['total_activities'] = cursor.fetchone()[0]

            # 最近活动
            cursor.execute("SELECT COUNT(*) FROM user_activity WHERE created_at >= datetime('now', '-1 day')")
            stats['daily_activities'] = cursor.fetchone()[0]

            conn.close()

        except Exception as e:
            print(f"获取系统统计失败: {str(e)}")

        return stats

    def load_system_settings(self):
        """加载系统设置"""
        settings_file = os.path.join(DATA_DIR, 'system_settings.json')
        default_settings = self.get_default_settings()

        try:
            if os.path.exists(settings_file):
                with open(settings_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass

        return default_settings

    def save_system_settings(self, settings):
        """保存系统设置"""
        settings_file = os.path.join(DATA_DIR, 'system_settings.json')

        try:
            os.makedirs(os.path.dirname(settings_file), exist_ok=True)
            with open(settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存系统设置失败: {str(e)}")
            return False

    def get_default_settings(self):
        """获取默认系统设置"""
        return {
            'system_name': '电商数据分析平台',
            'maintenance_mode': False,
            'data_refresh_interval': '30分钟',
            'log_retention': 30,
            'max_users': 1000,
            'session_timeout': 30,
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

    def add_new_user_form(self):
        """添加新用户表单"""
        with st.form("add_user_form"):
            username = st.text_input("用户名", placeholder="请输入用户名")
            password = st.text_input("密码", type="password", placeholder="请输入密码")
            confirm_password = st.text_input("确认密码", type="password", placeholder="请确认密码")
            full_name = st.text_input("姓名", placeholder="请输入姓名")
            email = st.text_input("邮箱", placeholder="请输入邮箱")
            role = st.selectbox("角色", ["user", "admin"])

            if st.form_submit_button("添加用户", use_container_width=True):
                if password != confirm_password:
                    st.error("两次输入的密码不一致")
                elif len(password) < 6:
                    st.error("密码长度至少6位")
                else:
                    success, message = user_db.register_user(username, password, email, full_name)
                    if success:
                        # 更新角色
                        try:
                            conn = sqlite3.connect(user_db.db_path)
                            cursor = conn.cursor()
                            cursor.execute("UPDATE users SET role = ? WHERE username = ?", (role, username))
                            conn.commit()
                            conn.close()
                            st.success(f"用户 '{username}' 添加成功")
                        except Exception as e:
                            st.warning(f"用户创建成功但设置角色失败: {str(e)}")
                    else:
                        st.error(message)

    def batch_user_operations(self):
        """批量用户操作"""
        operation = st.selectbox("选择操作", ["启用用户", "禁用用户", "重置密码"])

        if operation == "重置密码":
            new_password = st.text_input("新密码", type="password")
            if st.button("批量重置密码", use_container_width=True):
                st.warning("批量操作请谨慎使用")

        if st.button("执行批量操作", use_container_width=True):
            st.info("批量操作功能开发中...")

    def get_data_statistics(self):
        """获取数据统计信息"""
        stats = {
            'total_records': 0,
            'total_size_mb': 0,
            'last_updated': '未知'
        }

        try:
            # 检查结果目录
            results_dir = os.path.join(DATA_DIR, 'results')
            if os.path.exists(results_dir):
                total_size = 0
                for file in os.listdir(results_dir):
                    file_path = os.path.join(results_dir, file)
                    if os.path.isfile(file_path):
                        total_size += os.path.getsize(file_path)

                        # 获取修改时间
                        mtime = os.path.getmtime(file_path)
                        file_time = datetime.fromtimestamp(mtime)
                        if stats['last_updated'] == '未知' or file_time > datetime.strptime(stats['last_updated'],
                                                                                            '%Y-%m-%d %H:%M:%S'):
                            stats['last_updated'] = file_time.strftime('%Y-%m-%d %H:%M:%S')

                stats['total_size_mb'] = total_size / (1024 * 1024)

                # 估算记录数
                for file in os.listdir(results_dir):
                    if file.endswith('.csv'):
                        file_path = os.path.join(results_dir, file)
                        try:
                            df = pd.read_csv(file_path)
                            stats['total_records'] += len(df)
                        except:
                            pass
        except Exception as e:
            print(f"获取数据统计失败: {str(e)}")

        return stats

    def reload_all_data(self):
        """重新加载所有数据"""
        try:
            # 调用数据预处理脚本
            import subprocess
            subprocess.run([sys.executable, "src/utils/data_preparation.py"])
            return True
        except Exception as e:
            print(f"重新加载数据失败: {str(e)}")
            return False

    def clean_temp_files(self):
        """清理临时文件"""
        temp_dirs = [
            os.path.join(PROJECT_ROOT, 'temp'),
            os.path.join(DATA_DIR, 'temp')
        ]

        cleaned_size = 0
        for temp_dir in temp_dirs:
            if os.path.exists(temp_dir):
                for file in os.listdir(temp_dir):
                    file_path = os.path.join(temp_dir, file)
                    if os.path.isfile(file_path):
                        cleaned_size += os.path.getsize(file_path)
                        try:
                            os.remove(file_path)
                        except:
                            pass

        return cleaned_size / (1024 * 1024)

    def backup_system_data(self):
        """备份系统数据"""
        backup_dir = os.path.join(PROJECT_ROOT, 'backup')
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = os.path.join(backup_dir, f'backup_{timestamp}.zip')

        try:
            os.makedirs(backup_dir, exist_ok=True)

            # 这里应该实现真正的备份逻辑
            # 简单示例：复制重要文件
            import shutil
            import glob

            important_files = [
                user_db.db_path,
                os.path.join(DATA_DIR, 'processed', 'sales_data_cleaned.csv'),
                os.path.join(DATA_DIR, 'results')
            ]

            # 创建临时备份目录
            temp_backup = os.path.join(backup_dir, f'temp_{timestamp}')
            os.makedirs(temp_backup, exist_ok=True)

            # 复制文件
            for file_path in important_files:
                if os.path.exists(file_path):
                    if os.path.isdir(file_path):
                        shutil.copytree(file_path, os.path.join(temp_backup, os.path.basename(file_path)))
                    else:
                        shutil.copy2(file_path, temp_backup)

            # 创建压缩包
            shutil.make_archive(backup_path.replace('.zip', ''), 'zip', temp_backup)

            # 清理临时文件
            shutil.rmtree(temp_backup)

            return backup_path
        except Exception as e:
            print(f"备份数据失败: {str(e)}")
            return "备份失败"

    def list_data_files(self):
        """列出数据文件"""
        data_files = []
        data_dir = str(DATA_DIR)

        if os.path.exists(data_dir):
            for root, dirs, files in os.walk(data_dir):
                for file in files:
                    if file.endswith(('.csv', '.json', '.parquet', '.db', '.xlsx')):
                        file_path = os.path.join(root, file)
                        size_mb = os.path.getsize(file_path) / (1024 * 1024)
                        mtime = datetime.fromtimestamp(os.path.getmtime(file_path))

                        data_files.append({
                            'name': file,
                            'path': file_path,
                            'size': f"{size_mb:.2f} MB",
                            'modified': mtime.strftime('%Y-%m-%d %H:%M:%S')
                        })

        return data_files

    def create_system_monitoring_chart(self):
        """创建系统监控图表"""
        try:
            # 获取系统资源数据
            cpu_usage = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            memory_usage = memory.percent
            disk = psutil.disk_usage('/')
            disk_usage = disk.percent

            # 创建仪表图
            fig = go.Figure()

            fig.add_trace(go.Indicator(
                mode="gauge+number",
                value=cpu_usage,
                title={'text': "CPU使用率"},
                domain={'row': 0, 'column': 0},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 50], 'color': "lightgreen"},
                        {'range': [50, 80], 'color': "yellow"},
                        {'range': [80, 100], 'color': "red"}
                    ]
                }
            ))

            fig.add_trace(go.Indicator(
                mode="gauge+number",
                value=memory_usage,
                title={'text': "内存使用率"},
                domain={'row': 0, 'column': 1},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 60], 'color': "lightgreen"},
                        {'range': [60, 85], 'color': "yellow"},
                        {'range': [85, 100], 'color': "red"}
                    ]
                }
            ))

            fig.add_trace(go.Indicator(
                mode="gauge+number",
                value=disk_usage,
                title={'text': "磁盘使用率"},
                domain={'row': 0, 'column': 2},
                gauge={
                    'axis': {'range': [None, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 70], 'color': "lightgreen"},
                        {'range': [70, 90], 'color': "yellow"},
                        {'range': [90, 100], 'color': "red"}
                    ]
                }
            ))

            fig.update_layout(
                grid={'rows': 1, 'columns': 3, 'pattern': "independent"},
                height=300
            )

            return fig
        except Exception as e:
            print(f"创建监控图表失败: {str(e)}")
            return None

    def get_system_logs(self, limit=20):
        """获取系统日志"""
        logs = []

        # 这里应该从真实的日志文件中读取
        # 暂时返回模拟数据
        log_types = ['INFO', 'WARNING', 'ERROR', 'SUCCESS']
        actions = ['系统启动', '用户登录', '数据更新', '备份完成', '错误发生', '警告提示']

        import random
        for i in range(min(limit, 10)):
            log_type = random.choice(log_types)
            message = f"{random.choice(actions)} - 示例日志 {i + 1}"
            timestamp = (datetime.now() - timedelta(hours=random.randint(0, 24),
                                                    minutes=random.randint(0, 59))).strftime('%Y-%m-%d %H:%M:%S')
            logs.append({
                'type': log_type,
                'message': message,
                'timestamp': timestamp
            })

        return logs

    def get_activity_count(self):
        """获取活动日志数量"""
        try:
            import sqlite3
            conn = sqlite3.connect(user_db.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM user_activity")
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except:
            return "N/A"

    def get_report_count(self):
        """获取报告数量"""
        import os
        results_dir = os.path.join(DATA_DIR, 'results')
        if os.path.exists(results_dir):
            files = [f for f in os.listdir(results_dir) if f.endswith('.csv') or f.endswith('.json')]
            return len(files)
        return 0