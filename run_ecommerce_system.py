# run_ecommerce_system.py
import os
import sys
import subprocess


def main():
    """主函数 - 启动电商分析系统"""
    print("=" * 60)
    print("电商销售分析完整系统")
    print("=" * 60)

    # 项目根目录
    project_root = r"C:\Users\xyh\PycharmProjects\e-commerce-big-data"

    # 切换到项目根目录
    print(f"切换到项目目录: {project_root}")
    try:
        os.chdir(project_root)
        print("✓ 目录切换成功")
    except Exception as e:
        print(f"✗ 目录切换失败: {e}")
        print(f"请手动切换到: {project_root}")
        return

    # 检查目录结构
    print("\n检查项目结构...")
    required_dirs = ['src', 'data', 'src/models', 'src/auth']

    for dir_path in required_dirs:
        if not os.path.exists(dir_path):
            print(f"✗ 缺少目录: {dir_path}")
            create = input(f"是否创建目录 {dir_path}? (y/n): ").lower()
            if create == 'y':
                os.makedirs(dir_path, exist_ok=True)
                print(f"✓ 已创建目录: {dir_path}")

    # 检查依赖
    # run_ecommerce_system.py (修改依赖检查部分)
    # 检查依赖
    print("\n检查依赖包...")
    required_packages = ['streamlit', 'pandas', 'plotly', 'numpy', 'sqlite3', 'psutil', 'openpyxl']

    for package in required_packages:
        if package == 'sqlite3':
            try:
                import sqlite3
                print(f"✓ {package} 已安装")
            except ImportError:
                print(f"⚠ {package} 需要系统支持")
        else:
            try:
                __import__(package)
                print(f"✓ {package} 已安装")
            except ImportError:
                print(f"✗ {package} 未安装")
                install = input(f"是否安装 {package}？(y/n): ").lower()
                if install == 'y':
                    subprocess.run([sys.executable, "-m", "pip", "install", package])
                    print(f"✓ {package} 安装完成")
    print("\n" + "=" * 60)
    print("系统功能:")
    print("1. 🔐 用户登录/注册系统")
    print("2. 🧹 数据预处理与清洗")
    print("3. ⚡ Spark大数据分析")
    print("4. 👥 RFM客户价值分析")
    print("5. 📊 交互式可视化仪表板")
    print("=" * 60)

    # 运行选项
    print("\n选择启动模式:")
    print("1. 🚀 完整系统（仪表板 + 认证）")
    print("2. 📈 仅数据分析（基础分析）")
    print("3. 👥 仅RFM分析")
    print("4. 🧹 运行数据预处理")
    print("5. 👑 数据库管理工具")

    choice = input("\n请输入选项 (1-5): ").strip()

    if choice == "1":
        print("\n" + "=" * 60)
        print("启动完整系统...")
        print("访问地址: http://localhost:8501")
        print("按 Ctrl+C 停止系统")
        print("=" * 60)
        print("\n测试账户:")
        print("管理员: admin / admin123")
        print("普通用户: user / user123")
        print("=" * 60 + "\n")

        try:
            subprocess.run(["streamlit", "run", "src/visualization/simple_dashboard.py"])
        except KeyboardInterrupt:
            print("\n系统已停止")
        except FileNotFoundError:
            print("\n✗ 找不到streamlit命令")
            print("请确保已安装streamlit: pip install streamlit")

    elif choice == "2":
        print("\n启动数据分析...")
        subprocess.run([sys.executable, "src/spark/basic_analysis.py"])

    elif choice == "3":
        print("\n启动RFM分析...")
        subprocess.run([sys.executable, "src/spark/rfm_analysis.py"])

    elif choice == "4":
        print("\n运行数据预处理...")
        subprocess.run([sys.executable, "src/utils/data_preparation.py"])

    elif choice == "5":
        print("\n启动数据库管理工具...")
        subprocess.run([sys.executable, "src/utils/db_admin.py"])

    else:
        print("无效选项")


if __name__ == "__main__":
    main()