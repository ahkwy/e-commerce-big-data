# 📊 电商销售大数据分析系统

基于 **Apache Spark** 的电商销售大数据分析平台，提供完整的数据 ETL、多维度分析、RFM 客户价值建模和交互式可视化仪表板。

![Python](https://img.shields.io/badge/Python-3.8+-blue?logo=python)
![Spark](https://img.shields.io/badge/Spark-3.5+-orange?logo=apachespark)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red?logo=streamlit)
![License](https://img.shields.io/badge/License-MIT-green)

---

## ✨ 功能概览

| 模块 | 功能 |
|------|------|
| 🔐 **用户认证** | 注册 / 登录 / 角色管理（管理员 + 普通用户）/ 活动日志 / PBKDF2 密码加密 |
| 📈 **核心分析** | 销售额 / 利润 / 订单量 KPI + 年度 / 月度趋势 + 同比增长率 |
| 🗺️ **多维分析** | 地区销售排行、品类贡献分析、客户细分、邮寄方式分布 |
| 👑 **RFM 客户分群** | 基于 Recency / Frequency / Monetary 的高价值客户识别 |
| 🎨 **交互仪表板** | 暗色 / 亮色主题切换、Plotly 动态图表、筛选联动、数据导出 |
| ⚙️ **系统管理** | 用户管理、系统设置、数据备份/清理、实时资源监控 |

---

## 🖥️ 界面截图

- **登录页**：毛玻璃卡片设计，支持登录 / 注册切换
- **仪表板**：玻璃态 KPI 卡片、多图表联动、年份/地区/品类筛选
- **用户中心**：个人资料编辑、密码修改、活动日志时间线
- **系统管理**（管理员）：用户管理表格、系统设置表单、数据操作、资源监控仪表盘
- **主题切换**：一键切换暗色 / 亮色主题，所有页面统一适配

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- Java JDK 8+（Spark 依赖）
- 建议内存 4GB+

### 安装

```bash
git clone https://github.com/ahkwy/e-commerce-big-data.git
cd e-commerce-big-data
pip install -r requirements.txt
```

### 生成数据 & 运行

```bash
# 生成模拟销售数据
python src/crawler/data_simulator.py

# 一键运行：数据预处理 → Spark分析 → RFM分析
# Windows
run_analysis.bat
# Linux / Mac
chmod +x run_analysis.sh && ./run_analysis.sh

# 启动仪表板
streamlit run src/visualization/simple_dashboard.py
```

浏览器访问 **http://localhost:8501**

### 默认账户

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 👑 管理员 | `admin` | `admin123` |
| 👤 普通用户 | `user` | `user123` |

---

## 📁 项目结构

```
e-commerce-big-data/
├── src/
│   ├── auth/                # 认证管理（登录/注册/权限）
│   │   └── auth_manager.py
│   ├── models/              # 数据模型（UserDatabase + PBKDF2）
│   │   └── user_model.py
│   ├── crawler/             # 数据模拟生成器
│   │   └── data_simulator.py
│   ├── utils/               # 数据预处理 & 工具
│   │   └── data_preparation.py
│   ├── spark/               # Spark 分析引擎
│   │   ├── basic_analysis.py   # 核心指标 & 趋势 & 地区 / 品类分析
│   │   └── rfm_analysis.py     # RFM 客户价值分群
│   ├── visualization/       # Streamlit 仪表板
│   │   └── simple_dashboard.py
│   └── config.py            # 全局路径 & 配置（Pathlib 跨平台）
├── data/
│   ├── raw/                 # 原始数据（Excel / CSV）
│   ├── processed/           # 清洗后数据
│   └── results/             # 分析结果（KPI / 趋势 / RFM）
├── outputs/
│   └── visualizations/
├── logs/                    # 运行日志
├── requirements.txt
├── run_analysis.bat         # Windows 一键运行
├── run_analysis.sh          # Linux / Mac 一键运行
├── run_ecommerce_system.py  # 完整系统启动入口
└── README.md
```

---

## 🧱 技术架构

```
┌──────────┐    ┌────────────┐    ┌───────────┐    ┌──────────────┐
│  Excel /  │ -> │  Pandas    │ -> │  Spark    │ -> │  Streamlit   │
│  CSV 数据 │    │  数据清洗   │    │  分析引擎  │    │  可视化仪表板  │
└──────────┘    └────────────┘    └───────────┘    └──────────────┘
                      │                  │                  │
                      ↓                  ↓                  ↓
                 data/processed/    data/results/      Plotly Charts
```

### 核心依赖

| 技术 | 用途 |
|------|------|
| **Apache Spark 3.5+** | 分布式数据处理、聚合计算 |
| **Pandas 2.0+** | 数据清洗、预处理 |
| **Streamlit 1.28+** | 交互式 Web 仪表板框架 |
| **Plotly 5.17+** | 动态图表（趋势 / 饼图 / 散点 / 雷达 / 热力图） |
| **SQLite 3.35+** | 用户数据持久化 |
| **PBKDF2-SHA256** | 密码加密存储（60 万次迭代 + 盐值） |

---

## 🔒 安全特性

- **密码哈希**：PBKDF2-SHA256，16 字节随机盐值，60 万次迭代
- **旧哈希兼容**：登录时自动将旧 SHA256 升级为 PBKDF2
- **权限控制**：基于角色的菜单路由（普通用户无管理入口）
- **会话管理**：登录状态基于 Streamlit Session State

---

## 📈 数据分析维度

1. **核心 KPI**：总销售额、总利润、订单数、客户数、平均利润率
2. **年度趋势**：逐年销售额 / 利润 / 订单量变化 + 同比增长率
3. **地区分析**：七大地区销售占比（饼图）+ 销售额排行（条形图）
4. **品类分析**：办公用品 / 技术 / 家具 的销售额与利润率散点图
5. **RFM 分群**：基于最近购买时间、频率、金额的客户分群（5 类）
6. **利润分布**：直方图 + 箱线图，识别异常值与分布特征
7. **综合仪表**：雷达图展示多维度 KPI 对比

---

## ⚙️ 配置管理

集中路径配置位于 `src/config.py`（基于 `pathlib`，跨平台兼容）：

```python
PROJECT_ROOT  # 项目根目录
DATA_DIR      # data/
RAW_DIR       # data/raw/
PROCESSED_DIR # data/processed/
RESULTS_DIR   # data/results/
CLEANED_CSV   # 清洗后数据文件路径
KPIS_CSV      # KPI 结果路径
RFM_ANALYSIS_CSV  # RFM 分析结果路径
USERS_DB      # SQLite 用户数据库路径
```

---

## 🤝 贡献

欢迎通过 Issue 或 Pull Request 参与贡献。

---

## 📄 许可证

MIT License © 2024

---

## 📬 联系方式

- 邮箱：1608003988@qq.com
- Gitee：https://gitee.com/ahkwy/e-commerce-big-data
- GitHub：https://github.com/ahkwy/e-commerce-big-data
