📊 电商销售大数据分析系统
一个基于Spark的电商销售大数据分析系统，提供完整的数据分析、可视化展示和用户管理功能。

🌟 功能特点
🔐 用户认证系统
完整的用户注册、登录、登出功能

角色管理（管理员/普通用户）

用户活动日志记录

密码加密存储和安全验证

📈 数据分析模块
基础销售分析：销售额、利润、订单数等关键指标

趋势分析：年度、月度销售趋势分析

地区分析：各地区销售表现对比

品类分析：产品品类销售贡献分析

客户价值分析：RFM模型客户分群

⚡ 技术架构
数据处理：Apache Spark分布式计算

数据存储：SQLite用户数据库 + CSV/Parquet数据文件

可视化：Streamlit交互式仪表板 + Plotly图表

数据管道：完整的数据加载、清洗、分析流程

📁 项目结构
text
ecommerce-analysis/
├── src/
│   ├── auth/              # 认证管理模块
│   │   └── auth_manager.py
│   ├── models/            # 数据模型
│   │   └── user_model.py
│   ├── crawler/           # 数据获取
│   │   └── data_simulator.py
│   ├── utils/             # 工具函数
│   │   ├── data_preparation.py
│   │   └── db_admin.py
│   ├── spark/             # Spark分析
│   │   ├── basic_analysis.py
│   │   └── rfm_analysis.py
│   └── visualization/     # 可视化
│       └── simple_dashboard.py
├── data/
│   ├── raw/               # 原始数据
│   ├── processed/         # 处理后的数据
│   └── results/           # 分析结果
├── outputs/               # 输出文件
│   └── visualizations/
├── logs/                  # 运行日志
└── 配置文件
    ├── requirements.txt
    ├── run_ecommerce_system.py
    ├── run_dashboard.py
    ├── run_analysis.bat
    └── run_analysis.sh
🚀 快速开始
环境要求
Python 3.8+

JDK 8+（用于Spark）

内存建议4GB以上

安装步骤
克隆项目

bash
git clone <项目地址>
cd ecommerce-analysis
安装依赖

bash
pip install -r requirements.txt
初始化项目结构

bash
# Windows
run_analysis.bat

# Linux/Mac
chmod +x run_analysis.sh
./run_analysis.sh
运行系统
完整系统启动
bash
python run_ecommerce_system.py
# 然后选择选项1启动完整系统
直接启动仪表板
bash
python run_dashboard.py
# 或
streamlit run src/visualization/simple_dashboard.py
📊 系统功能详解
1. 用户认证模块
默认账户：

管理员：admin / admin123

普通用户：user / user123

功能：注册、登录、修改密码、查看活动日志

2. 数据预处理
加载原始Excel/CSV数据

数据清洗和异常值处理

衍生特征生成（时间特征、利润率等）

输出清洗后的CSV和Parquet格式

3. Spark数据分析
基础分析：计算核心业务指标

销售趋势：年度、月度趋势分析

地区分析：各地区销售排行

品类分析：产品品类表现

客户分析：客户购买行为分析

4. RFM客户价值分析
基于最近购买时间、频率、金额的客户分群

5种客户类型：高价值客户、重要保持客户等

生成客户价值洞察和营销建议

5. 可视化仪表板
实时KPI指标展示

交互式图表（趋势图、分布图、地理图）

数据筛选功能（年份、地区）

响应式布局设计

🎯 使用指南
首次使用
确保安装了所有依赖包

运行数据预处理脚本生成清洗数据

运行Spark分析生成分析结果

启动仪表板查看可视化结果

管理员功能
用户管理：查看、禁用、重置用户密码

系统监控：查看系统资源使用情况

数据管理：备份、清理、重新加载数据

数据分析流程
数据准备 → 2. 数据清洗 → 3. 基础分析 → 4. RFM分析 → 5. 可视化展示

⚙️ 配置说明
文件路径配置
系统默认使用以下路径，可在各模块中修改：

数据文件：C:/Users/xyh/ecommerce-analysis/ecommerce-analysis/data/

用户数据库：C:/Users/xyh/ecommerce-analysis/ecommerce-analysis/data/users.db

分析结果：C:/Users/xyh/ecommerce-analysis/ecommerce-analysis/data/results/

Spark配置
内存：4GB（可修改）

分区数：200（可根据数据量调整）

🔧 常见问题
Q1: Spark安装失败
A：确保已安装Java JDK，并设置JAVA_HOME环境变量

Q2: 数据加载失败
A：检查原始数据文件路径是否正确，文件是否存在

Q3: 仪表板无法启动
A：检查端口8501是否被占用，或尝试更改端口号

Q4: 内存不足
A：减少Spark内存配置或增加系统内存

Q5: 中文显示乱码
A：确保使用UTF-8编码，文件保存为UTF-8 with BOM格式

📈 数据说明
数据字段
订单信息：订单日期、发货日期、订单ID

产品信息：产品ID、类别、子类别

客户信息：客户ID、客户名称、细分、地区

交易信息：销售额、利润、数量、折扣

运输信息：邮寄方式、发货时长

数据规模
示例数据：约11,000条销售记录

时间范围：2021-2024年

覆盖地区：全国7大地区

产品品类：3大类，6小类

🛠️ 技术栈
编程语言：Python 3.8+

数据处理：Apache Spark 3.5+, Pandas 2.0+

可视化：Streamlit 1.28+, Plotly 5.17+

数据库：SQLite 3.35+

图表库：Plotly、Matplotlib

开发工具：VS Code、PyCharm

📝 许可证
本项目仅供学习和研究使用，遵循MIT许可证。

🤝 贡献指南
Fork 项目

创建功能分支 (git checkout -b feature/AmazingFeature)

提交更改 (git commit -m 'Add some AmazingFeature')

推送到分支 (git push origin feature/AmazingFeature)

开启 Pull Request

📞 支持
如有问题，请通过以下方式联系：

邮箱：1608003988@@qq.com

电话：15060759756

gitee:https://gitee.com/ahkwy/e-commerce-big-data.git
github：https://github.com/ahkwy/e-commerce-big-data.git

🎉 开始使用
现在您已经了解了系统的全部功能，可以开始探索数据洞察了！1

立即开始：

bash
# 快速启动
python run_ecommerce_system.py
访问地址：http://localhost:8501