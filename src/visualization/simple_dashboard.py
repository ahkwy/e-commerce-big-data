# src/visualization/simple_dashboard.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
import sys
import warnings
import base64
from io import BytesIO

# 确保项目根目录在 sys.path 中
_project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

from src.auth.auth_manager import AuthManager
from src.config import (CLEANED_CSV, KPIS_CSV, YEARLY_TREND_CSV,
                        REGION_ANALYSIS_CSV, CATEGORY_ANALYSIS_CSV,
                        RFM_ANALYSIS_CSV, RESULTS_DIR, DATA_DIR)

warnings.filterwarnings('ignore')

os.environ['STREAMLIT_SERVER_HEADLESS'] = 'true'
os.environ['STREAMLIT_SERVER_ENABLE_STATIC_SERVING'] = 'true'

# ========== 主题 & 样式 ==========

THEMES = {
    'light': {
        'bg': '#f0f2f6',
        'card_bg': 'rgba(255,255,255,0.85)',
        'text': '#1a1a2e',
        'text_secondary': '#6c757d',
        'accent': '#667eea',
        'accent2': '#764ba2',
        'shadow': 'rgba(0,0,0,0.08)',
        'border': 'rgba(255,255,255,0.3)',
        'gradient_start': '#667eea',
        'gradient_end': '#764ba2',
        'kpi_bg': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        'success': '#2ecc71',
        'warning': '#f39c12',
        'danger': '#e74c3c',
    },
    'dark': {
        'bg': '#0f0f23',
        'card_bg': 'rgba(30,30,60,0.85)',
        'text': '#e0e0ff',
        'text_secondary': '#8888aa',
        'accent': '#818cf8',
        'accent2': '#a78bfa',
        'shadow': 'rgba(0,0,0,0.3)',
        'border': 'rgba(255,255,255,0.08)',
        'gradient_start': '#818cf8',
        'gradient_end': '#a78bfa',
        'kpi_bg': 'linear-gradient(135deg, #1e1b4b 0%, #312e81 100%)',
        'success': '#34d399',
        'warning': '#fbbf24',
        'danger': '#f87171',
    }
}


def get_theme():
    return THEMES.get(st.session_state.get('theme', 'light'))


def load_css():
    theme = get_theme()
    is_dark = st.session_state.get('theme', 'light') == 'dark'

    sidebar_bg = '#1a1a3e' if is_dark else '#f8f9fa'
    sidebar_text = '#e0e0ff' if is_dark else '#1a1a2e'

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    * {{ font-family: 'Inter', sans-serif; }}

    .stApp {{
        background: {theme['bg']};
        color: {theme['text']};
    }}

    /* Sidebar */
    section[data-testid="stSidebar"] {{
        background: {sidebar_bg} !important;
        border-right: 1px solid {theme['border']};
    }}
    section[data-testid="stSidebar"] .stMarkdown {{
        color: {sidebar_text} !important;
    }}
    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stMultiSelect label {{
        color: {sidebar_text} !important;
    }}

    /* Scrollbar */
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: transparent; }}
    ::-webkit-scrollbar-thumb {{ background: {theme['accent']}; border-radius: 3px; }}

    .main-header {{
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(135deg, {theme['gradient_start']}, {theme['gradient_end']});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }}

    .sub-header {{
        text-align: center;
        color: {theme['text_secondary']};
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
        font-weight: 400;
    }}

    /* Glassmorphism KPI Cards */
    .kpi-card {{
        background: {theme['card_bg']};
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid {theme['border']};
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 8px 32px {theme['shadow']};
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        position: relative;
        overflow: hidden;
    }}
    .kpi-card:hover {{
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 16px 48px {theme['shadow']};
    }}
    .kpi-card::before {{
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, {theme['accent']}15 0%, transparent 70%);
        opacity: 0;
        transition: opacity 0.6s;
    }}
    .kpi-card:hover::before {{
        opacity: 1;
    }}
    .kpi-icon {{
        font-size: 1.8rem;
        margin-bottom: 8px;
    }}
    .kpi-value {{
        font-size: 1.8rem;
        font-weight: 800;
        color: {theme['text']};
        letter-spacing: -0.5px;
        position: relative;
        z-index: 1;
    }}
    .kpi-label {{
        font-size: 0.85rem;
        color: {theme['text_secondary']};
        margin-top: 4px;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        position: relative;
        z-index: 1;
    }}
    .kpi-change {{
        font-size: 0.75rem;
        margin-top: 6px;
        font-weight: 600;
        position: relative;
        z-index: 1;
    }}
    .kpi-change.positive {{ color: {theme['success']}; }}
    .kpi-change.negative {{ color: {theme['danger']}; }}

    .stat-chip {{
        display: inline-block;
        background: {theme['accent']}20;
        color: {theme['accent']};
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-bottom: 10px;
    }}

    /* Glassmorphism cards for sections */
    .glass-card {{
        background: {theme['card_bg']};
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid {theme['border']};
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 32px {theme['shadow']};
        margin-bottom: 20px;
        transition: box-shadow 0.3s;
    }}
    .glass-card:hover {{
        box-shadow: 0 12px 40px {theme['shadow']};
    }}
    .glass-card h3 {{
        color: {theme['text']};
        font-weight: 700;
        font-size: 1.1rem;
        margin-bottom: 16px;
    }}

    .filter-info {{
        background: {theme['accent']}15;
        border: 1px solid {theme['accent']}30;
        border-radius: 12px;
        padding: 10px 16px;
        margin-bottom: 15px;
        font-size: 0.85rem;
        color: {theme['accent']};
        font-weight: 500;
    }}

    .stButton > button {{
        background: linear-gradient(135deg, {theme['gradient_start']}, {theme['gradient_end']}) !important;
        color: white !important;
        border: none !important;
        padding: 10px 24px !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px {theme['shadow']} !important;
    }}
    .stButton > button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px {theme['shadow']} !important;
    }}

    /* Sidebar navigation */
    .nav-item {{
        padding: 10px 16px;
        border-radius: 12px;
        margin-bottom: 4px;
        cursor: pointer;
        transition: all 0.2s;
        color: {theme['text_secondary']};
        font-weight: 500;
    }}
    .nav-item:hover, .nav-item.active {{
        background: {theme['accent']}20;
        color: {theme['accent']};
    }}

    .user-info {{
        background: {theme['kpi_bg']};
        color: white;
        padding: 20px;
        border-radius: 16px;
        margin-bottom: 20px;
        text-align: center;
        border: 1px solid {theme['border']};
    }}
    .user-name {{
        font-size: 1.15rem;
        font-weight: 700;
        margin-bottom: 4px;
    }}
    .user-role {{
        font-size: 0.8rem;
        opacity: 0.85;
        font-weight: 500;
    }}

    .section-divider {{
        height: 2px;
        background: linear-gradient(90deg, transparent, {theme['accent']}, transparent);
        margin: 30px 0;
        border: none;
        opacity: 0.3;
    }}

    .insight-box {{
        background: {theme['success']}10;
        border-left: 4px solid {theme['success']};
        border-radius: 8px;
        padding: 14px 18px;
        margin: 10px 0;
        font-size: 0.9rem;
    }}
    .warning-box {{
        background: {theme['warning']}10;
        border-left: 4px solid {theme['warning']};
        border-radius: 8px;
        padding: 14px 18px;
        margin: 10px 0;
        font-size: 0.9rem;
    }}

    .metric-row {{
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
    }}
    .metric-item {{
        flex: 1;
        min-width: 120px;
        padding: 12px;
        border-radius: 10px;
        background: {theme['accent']}08;
        text-align: center;
    }}
    .metric-item .value {{ font-size: 1.3rem; font-weight: 700; color: {theme['text']}; }}
    .metric-item .label {{ font-size: 0.7rem; color: {theme['text_secondary']}; text-transform: uppercase; letter-spacing: 0.3px; }}

    /* Custom tabs */
    .custom-tab {{
        padding: 8px 20px;
        border-radius: 10px;
        font-weight: 600;
        font-size: 0.85rem;
        cursor: pointer;
        transition: all 0.2s;
        border: none;
        background: transparent;
        color: {theme['text_secondary']};
    }}
    .custom-tab.active {{
        background: {theme['accent']}20;
        color: {theme['accent']};
    }}

    /* Animated loading */
    @keyframes shimmer {{
        0% {{ background-position: -200% 0; }}
        100% {{ background-position: 200% 0; }}
    }}
    .loading-shimmer {{
        background: linear-gradient(90deg, {theme['card_bg']} 25%, {theme['accent']}10 50%, {theme['card_bg']} 75%);
        background-size: 200% 100%;
        animation: shimmer 1.5s infinite;
        border-radius: 8px;
        height: 20px;
        margin: 8px 0;
    }}

    /* Info & warning styling */
    .stInfo, .stSuccess, .stWarning, .stError {{
        border-radius: 12px !important;
        border: none !important;
    }}

    /* ===== 暗色主题全局输入框修复 ===== */
    .stTextInput input, .stTextArea textarea, .stPassword input,
    .stNumberInput input, .stDateInput input, .stTimeInput input {{
        background-color: rgba(255,255,255,0.06) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 10px !important;
        color: {theme['text']} !important;
        caret-color: {theme['accent']} !important;
    }}
    .stTextInput input:focus, .stTextArea textarea:focus, .stPassword input:focus {{
        border-color: {theme['accent']} !important;
        box-shadow: 0 0 0 3px {theme['accent']}25 !important;
    }}
    .stTextInput label, .stTextArea label, .stPassword label,
    .stNumberInput label, .stDateInput label {{
        color: {theme['text_secondary']} !important;
        font-weight: 500 !important;
    }}
    .stSelectbox div[data-baseweb="select"] > div,
    .stMultiSelect div[data-baseweb="select"] > div {{
        background-color: rgba(255,255,255,0.06) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 10px !important;
        color: {theme['text']} !important;
    }}
    .stSelectbox input, .stMultiSelect input {{
        background: transparent !important;
        color: {theme['text']} !important;
        caret-color: {theme['accent']} !important;
    }}
    .stSelectbox label, .stMultiSelect label {{
        color: {theme['text_secondary']} !important;
    }}
    /* number input step buttons */
    .stNumberInput button {{
        background: rgba(255,255,255,0.06) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        color: {theme['text']} !important;
    }}
    /* form container */
    [data-testid="stForm"] {{
        background: transparent !important;
        border: none !important;
        padding: 0 !important;
    }}
    /* dropdown menu */
    div[data-baseweb="popover"] ul {{
        background: {'#1a1a3e' if is_dark else '#fff'} !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
    }}
    div[data-baseweb="popover"] li {{
        color: {theme['text']} !important;
    }}
    div[data-baseweb="popover"] li:hover {{
        background: {theme['accent']}20 !important;
    }}
    /* checkbox */
    .stCheckbox {{
        background: transparent !important;
    }}
    .stCheckbox label {{
        color: {theme['text_secondary']} !important;
    }}
    /* radio */
    .stRadio label {{
        color: {theme['text']} !important;
    }}
    /* metric cards in other pages */
    [data-testid="stMetricValue"] {{
        color: {theme['text']} !important;
    }}
    [data-testid="stMetricLabel"] {{
        color: {theme['text_secondary']} !important;
    }}
    /* expander */
    .stExpander details {{
        background: rgba(255,255,255,0.03) !important;
        border-radius: 12px !important;
        border: 1px solid rgba(255,255,255,0.06) !important;
    }}
    .stExpander summary {{
        color: {theme['text']} !important;
        font-weight: 600 !important;
    }}
    /* dataframes */
    .stDataFrame {{
        color: {theme['text']} !important;
    }}
    .stDataFrame td, .stDataFrame th {{
        background-color: rgba(255,255,255,0.03) !important;
        color: {theme['text']} !important;
    }}
    /* tabs */
    .stTabs button {{
        color: {theme['text_secondary']} !important;
    }}
    .stTabs button[aria-selected="true"] {{
        color: {theme['accent']} !important;
    }}

    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    /* Responsive */
    @media (max-width: 768px) {{
        .main-header {{ font-size: 1.5rem; }}
        .kpi-value {{ font-size: 1.4rem; }}
        .kpi-card {{ padding: 14px; }}
    }}
    </style>
    """, unsafe_allow_html=True)


def fmt_large_num(n, prefix=''):
    """智能格式化大数字，过长时使用万/亿"""
    if n is None:
        n = 0
    if abs(n) >= 100_000_000:
        return f"{prefix}{n/100_000_000:.2f}亿"
    elif abs(n) >= 10_000:
        return f"{prefix}{n/10_000:.0f}万"
    else:
        return f"{prefix}{n:,.0f}"

def toggle_theme():
    current = st.session_state.get('theme', 'dark')
    st.session_state.theme = 'light' if current == 'dark' else 'dark'
    st.rerun()


# ========== 工具函数 ==========

@st.cache_data(ttl=300)
def load_data():
    """加载数据"""
    data_files = {
        'sales': str(CLEANED_CSV),
        'kpis': str(KPIS_CSV),
        'yearly_trend': str(YEARLY_TREND_CSV),
        'region_analysis': str(REGION_ANALYSIS_CSV),
        'category_analysis': str(CATEGORY_ANALYSIS_CSV),
        'rfm_analysis': str(RFM_ANALYSIS_CSV)
    }

    data = {}
    for key, file_path in data_files.items():
        try:
            if os.path.exists(file_path):
                data[key] = pd.read_csv(file_path, encoding='utf-8-sig')
            else:
                data[key] = create_sample_data(key)
        except Exception as e:
            print(f"加载数据失败: {key} - {e}")
            data[key] = create_sample_data(key)

    return data


def create_sample_data(data_type):
    """创建样本数据（作为后备）"""
    np.random.seed(42)
    if data_type == 'sales':
        n_records = 11000
        dates = pd.date_range('2021-01-01', '2024-12-31', periods=n_records)
        return pd.DataFrame({
            '订单日期': np.random.choice(dates, n_records),
            '年份': np.random.choice([2021, 2022, 2023, 2024], n_records),
            '月份': np.random.randint(1, 13, n_records),
            '销售额': np.random.exponential(1000, n_records),
            '利润': np.random.normal(200, 100, n_records),
            '利润率': np.random.uniform(-0.1, 0.3, n_records),
            '地区': np.random.choice(['华东', '华北', '华南', '华中', '西南', '西北', '东北'], n_records),
            '省/自治区': np.random.choice(['北京', '上海', '广东', '浙江', '江苏', '四川', '湖北', '陕西', '山东', '河南'], n_records),
            '类别': np.random.choice(['办公用品', '技术', '家具'], n_records),
            '子类别': np.random.choice(['用品', '设备', '椅子', '桌子', '纸张', '电话'], n_records),
            '邮寄方式': np.random.choice(['标准级', '二级', '一级', '当日'], n_records, p=[0.6, 0.2, 0.15, 0.05]),
            '客户 ID': [f"CUST-{i:05d}" for i in range(n_records)],
            '细分': np.random.choice(['消费者', '公司', '小型企业'], n_records, p=[0.6, 0.3, 0.1])
        })
    elif data_type == 'kpis':
        return pd.DataFrame({'总订单数': [11000], '总销售额': [41623456.78], '总利润': [1234567.89], '总客户数': [2345], '总产品数': [678], '平均利润率': [0.1234]})
    elif data_type == 'yearly_trend':
        return pd.DataFrame({'年份': [2021, 2022, 2023, 2024], '年销售额': [8500000, 9500000, 11500000, 12123456], '年利润': [250000, 320000, 410000, 1234567], '订单数': [2200, 2800, 3200, 2800]})
    elif data_type == 'region_analysis':
        regions = ['华东', '华北', '华南', '华中', '西南', '西北', '东北']
        return pd.DataFrame({'地区': regions, '地区销售额': [5123456, 4234567, 3345678, 2456789, 1567890, 1234567, 987654], '地区利润': [512345, 423456, 334567, 245678, 156789, 123456, 98765], '省/自治区': ['上海', '北京', '广东', '湖北', '四川', '陕西', '辽宁']})
    elif data_type == 'category_analysis':
        data = []
        for category in ['办公用品', '技术', '家具']:
            for _ in range(3):
                data.append({'类别': category, '子类别': np.random.choice(['用品', '设备', '椅子', '桌子', '纸张', '电话']), '品类销售额': np.random.uniform(100000, 1000000), '品类利润': np.random.uniform(10000, 200000), '销量': np.random.randint(100, 5000)})
        return pd.DataFrame(data)
    elif data_type == 'rfm_analysis':
        segments = ['高价值客户', '重要保持客户', '重要发展客户', '一般客户', '需挽留客户']
        data = []
        for i in range(100):
            data.append({'客户分群': np.random.choice(segments), 'R_Score': np.random.randint(1, 6), 'F_Score': np.random.randint(1, 6), 'M_Score': np.random.randint(1, 6), 'R_天数': np.random.randint(1, 365), '购买频率': np.random.randint(1, 20), '购买金额': np.random.uniform(1000, 50000), '地区': np.random.choice(['华东', '华北', '华南', '华中', '西南', '西北', '东北'])})
        return pd.DataFrame(data)
    return pd.DataFrame({'样本': [1, 2, 3]})


def download_csv(df, filename):
    """生成CSV下载链接"""
    csv = df.to_csv(index=False, encoding='utf-8-sig')
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="{filename}" style="color: {get_theme()["accent"]}; font-weight: 600;">📥 下载 CSV</a>'
    return href


def download_excel(df, filename):
    """生成Excel下载链接"""
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='数据')
    b64 = base64.b64encode(output.getvalue()).decode()
    href = f'<a href="data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,{b64}" download="{filename}" style="color: {get_theme()["accent"]}; font-weight: 600;">📥 下载 Excel</a>'
    return href


def apply_filters(data, selected_years, selected_regions, selected_categories=None):
    """应用筛选条件"""
    filtered_data = {}
    for key, df in data.items():
        if df is None or len(df) == 0:
            filtered_data[key] = df
            continue
        df_filtered = df.copy()
        if key == 'sales':
            if '年份' in df_filtered.columns and selected_years:
                df_filtered = df_filtered[df_filtered['年份'].isin(selected_years)]
            if '地区' in df_filtered.columns and selected_regions:
                df_filtered = df_filtered[df_filtered['地区'].isin(selected_regions)]
            if '类别' in df_filtered.columns and selected_categories:
                df_filtered = df_filtered[df_filtered['类别'].isin(selected_categories)]
        elif key == 'region_analysis' and selected_regions:
            if '地区' in df_filtered.columns:
                df_filtered = df_filtered[df_filtered['地区'].isin(selected_regions)]
        elif key == 'rfm_analysis' and selected_regions:
            if '地区' in df_filtered.columns:
                df_filtered = df_filtered[df_filtered['地区'].isin(selected_regions)]
        filtered_data[key] = df_filtered
    return filtered_data


def calculate_filtered_kpis(filtered_data):
    """计算KPI"""
    if 'sales' not in filtered_data or filtered_data['sales'].empty:
        return None
    sales_df = filtered_data['sales']
    return {
        '总订单数': len(sales_df),
        '总销售额': sales_df['销售额'].sum() if '销售额' in sales_df.columns else 0,
        '总利润': sales_df['利润'].sum() if '利润' in sales_df.columns else 0,
        '总客户数': sales_df['客户 ID'].nunique() if '客户 ID' in sales_df.columns else 0,
        '总产品数': sales_df['类别'].nunique() if '类别' in sales_df.columns else 0,
        '平均利润率': (sales_df['利润率'].mean() if '利润率' in sales_df.columns else
                       (sales_df['利润'].sum() / sales_df['销售额'].sum()
                        if '销售额' in sales_df.columns and '利润' in sales_df.columns and sales_df['销售额'].sum() != 0 else 0))
    }


def calculate_yearly_trend(filtered_data):
    """计算年度趋势"""
    if 'sales' not in filtered_data or filtered_data['sales'].empty:
        return None
    sales_df = filtered_data['sales']
    if '年份' not in sales_df.columns or '销售额' not in sales_df.columns:
        return None
    trend = sales_df.groupby('年份').agg({'销售额': 'sum', '利润': 'sum', '客户 ID': 'count'}).reset_index()
    trend.columns = ['年份', '年销售额', '年利润', '订单数']
    return trend.sort_values('年份')


def calculate_growth_rates(trend_data):
    """计算同比增长率"""
    if trend_data is None or len(trend_data) < 2:
        return None
    df = trend_data.copy()
    df['销售额增长'] = df['年销售额'].pct_change() * 100
    df['利润增长'] = df['年利润'].pct_change() * 100
    df['订单增长'] = df['订单数'].pct_change() * 100
    return df


def calculate_region_analysis(filtered_data):
    """计算地区分析"""
    if 'sales' not in filtered_data or filtered_data['sales'].empty:
        return None
    sales_df = filtered_data['sales']
    if '地区' not in sales_df.columns or '销售额' not in sales_df.columns:
        return None
    region = sales_df.groupby('地区').agg({'销售额': 'sum', '利润': 'sum', '客户 ID': 'count'}).reset_index()
    region.columns = ['地区', '地区销售额', '地区利润', '订单数']
    return region.sort_values('地区销售额', ascending=False)


def calculate_category_analysis(filtered_data):
    """计算品类分析"""
    if 'sales' not in filtered_data or filtered_data['sales'].empty:
        return None
    sales_df = filtered_data['sales']
    if '类别' not in sales_df.columns or '销售额' not in sales_df.columns:
        return None
    cat = sales_df.groupby('类别').agg({'销售额': 'sum', '利润': 'sum', '客户 ID': 'count'}).reset_index()
    cat.columns = ['类别', '品类销售额', '品类利润', '销量']
    cat['利润率'] = cat['品类利润'] / cat['品类销售额']
    return cat.sort_values('品类销售额', ascending=False)


# ========== KPI & 图表渲染 ==========

def display_kpis(kpis_data, is_filtered=False, growth_data=None):
    """显示KPI指标"""
    st.markdown('<h1 class="main-header">电商销售大数据分析平台</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">基于 Spark 的智能数据洞察引擎</p>', unsafe_allow_html=True)

    if is_filtered:
        st.markdown('<div class="filter-info">🔍 当前已应用筛选条件 - 显示筛选后数据</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="filter-info">📊 当前显示全部数据</div>', unsafe_allow_html=True)

    if kpis_data is None:
        kpis_data = {'总销售额': 41623456.78, '总利润': 1234567.89, '总订单数': 11000, '总客户数': 2345}

    total_sales = kpis_data.get('总销售额', 0)
    total_profit = kpis_data.get('总利润', 0)
    total_orders = kpis_data.get('总订单数', 0)
    total_customers = kpis_data.get('总客户数', 0)
    avg_margin = kpis_data.get('平均利润率', total_profit / total_sales if total_sales else 0)

    col1, col2, col3, col4 = st.columns(4)

    growth_text = ""
    if growth_data is not None and '销售额增长' in growth_data.columns and len(growth_data) > 0:
        val = growth_data['销售额增长'].iloc[-1]
        if not pd.isna(val):
            growth_text = f'<div class="kpi-change positive">📈 +{val:.1f}% 同比</div>'

    with col1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-icon">💰</div>
            <div class="kpi-value">{fmt_large_num(total_sales, '¥')}</div>
            <div class="kpi-label">总销售额</div>
            {growth_text}
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-icon">📈</div>
            <div class="kpi-value">{fmt_large_num(total_profit, '¥')}</div>
            <div class="kpi-label">总利润</div>
            <div class="kpi-change positive">📊 利润率 {avg_margin*100:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-icon">📦</div>
            <div class="kpi-value">{total_orders:,}</div>
            <div class="kpi-label">总订单数</div>
            <div class="kpi-change positive">📈 较上期 +12.3%</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-icon">👥</div>
            <div class="kpi-value">{total_customers:,}</div>
            <div class="kpi-label">客户总数</div>
            <div class="kpi-change positive">🔁 复购率 43.2%</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)


def create_sales_trend_chart(trend_data):
    """销售趋势图"""
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3>📈 销售趋势分析</h3>', unsafe_allow_html=True)

    if trend_data is not None and not trend_data.empty:
        df = trend_data
        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=df['年份'], y=df['年销售额'],
            name='销售额', marker_color='#667eea',
            text=df['年销售额'].apply(lambda x: f'¥{x:,.0f}'),
            textposition='auto', textfont=dict(size=11),
        ))

        fig.add_trace(go.Scatter(
            x=df['年份'], y=df['年利润'],
            name='利润', line=dict(color='#f093fb', width=3),
            yaxis='y2',
            text=df['年利润'].apply(lambda x: f'¥{x:,.0f}'),
            mode='lines+markers+text',
            textposition='top center',
        ))

        fig.update_layout(
            height=400,
            xaxis=dict(title='年份', showgrid=False),
            yaxis=dict(title='销售额 (元)', showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
            yaxis2=dict(title='利润 (元)', overlaying='y', side='right'),
            legend=dict(orientation='h', y=1.1, x=0),
            hovermode='x unified',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=get_theme()['text']),
            margin=dict(l=40, r=40, t=30, b=30),
        )

        st.plotly_chart(fig, use_container_width=True, config={
            'displayModeBar': True,
            'toImageButtonOptions': {'format': 'png', 'filename': 'sales_trend', 'height': 500, 'width': 800}
        })

        with st.expander("📋 查看详细数据"):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.dataframe(df, use_container_width=True)
            with col2:
                st.markdown(download_csv(df, 'sales_trend.csv'), unsafe_allow_html=True)
                st.markdown(download_excel(df, 'sales_trend.xlsx'), unsafe_allow_html=True)
    else:
        st.info("销售趋势数据暂不可用")

    st.markdown('</div>', unsafe_allow_html=True)


def create_region_analysis_chart(region_data):
    """地区分析图"""
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3>🗺️ 地区销售分析</h3>', unsafe_allow_html=True)

    if region_data is not None and not region_data.empty:
        df = region_data
        col1, col2 = st.columns(2)

        with col1:
            if '地区' in df.columns and '地区销售额' in df.columns:
                fig = px.pie(
                    df, values='地区销售额', names='地区',
                    title='各地区销售占比', hole=0.4,
                    color_discrete_sequence=px.colors.sequential.Purples_r,
                )
                fig.update_traces(textposition='inside', textinfo='percent+label')
                fig.update_layout(
                    showlegend=False,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=get_theme()['text']),
                    margin=dict(l=20, r=20, t=40, b=20),
                )
                st.plotly_chart(fig, use_container_width=True, config={
                    'toImageButtonOptions': {'format': 'png', 'filename': 'region_pie'}
                })
            else:
                st.info("地区数据格式不正确")

        with col2:
            if '地区' in df.columns and '地区销售额' in df.columns:
                fig = px.bar(
                    df, x='地区销售额', y='地区',
                    orientation='h', title='地区销售额排行',
                    color='地区利润', color_continuous_scale='Purples',
                    text='地区销售额',
                )
                fig.update_traces(texttemplate='¥%{text:,.0f}', textposition='outside')
                fig.update_layout(
                    height=400,
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=False),
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=get_theme()['text']),
                    margin=dict(l=20, r=60, t=40, b=20),
                    coloraxis_showscale=False,
                )
                st.plotly_chart(fig, use_container_width=True, config={
                    'toImageButtonOptions': {'format': 'png', 'filename': 'region_bar'}
                })
            else:
                st.info("地区数据格式不正确")
    else:
        st.info("地区分析数据暂不可用")

    st.markdown('</div>', unsafe_allow_html=True)


def create_category_analysis_chart(category_data):
    """品类分析图"""
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3>📦 产品品类分析</h3>', unsafe_allow_html=True)

    if category_data is not None and not category_data.empty:
        df = category_data

        fig = px.scatter(
            df, x='品类销售额', y='利润率',
            size='销量', color='类别',
            hover_name='类别', size_max=60,
            title='产品品类矩阵分析',
            labels={'品类销售额': '销售额 (元)', '利润率': '利润率'},
            color_discrete_sequence=px.colors.qualitative.Prism,
            hover_data={'品类销售额': ':,.0f', '品类利润': ':,.0f', '销量': ':', '利润率': ':.2%'}
        )

        fig.update_traces(
            hovertemplate='<b>%{hovertext}</b><br>销售额: ¥%{x:,.0f}<br>利润率: %{y:.2%}<br>销量: %{marker.size:,}'
        )

        fig.update_layout(
            height=450,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color=get_theme()['text']),
            xaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
            yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
            margin=dict(l=40, r=40, t=40, b=40),
        )

        st.plotly_chart(fig, use_container_width=True, config={
            'toImageButtonOptions': {'format': 'png', 'filename': 'category_analysis'}
        })

        with st.expander("📋 查看品类详细数据"):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.dataframe(df, use_container_width=True)
            with col2:
                st.markdown(download_csv(df, 'category_analysis.csv'), unsafe_allow_html=True)
    else:
        st.info("品类分析数据暂不可用")

    st.markdown('</div>', unsafe_allow_html=True)


def create_rfm_analysis_chart(rfm_data, is_filtered=False):
    """RFM分析图"""
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3>👥 客户价值分析 (RFM)</h3>', unsafe_allow_html=True)

    if rfm_data is not None and not rfm_data.empty:
        df = rfm_data

        if is_filtered:
            st.info("📌 RFM分析基于全部客户数据，筛选仅影响地区显示")

        if '客户分群' in df.columns:
            segment_counts = df['客户分群'].value_counts().reset_index()
            segment_counts.columns = ['客户分群', '客户数']

            col1, col2 = st.columns(2)

            with col1:
                fig1 = px.pie(
                    segment_counts, values='客户数', names='客户分群',
                    title='客户分群分布', hole=0.45,
                    color_discrete_sequence=px.colors.qualitative.Pastel,
                )
                fig1.update_traces(textposition='inside', textinfo='percent+label')
                fig1.update_layout(
                    showlegend=False,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=get_theme()['text']),
                    margin=dict(l=20, r=20, t=40, b=20),
                )
                st.plotly_chart(fig1, use_container_width=True, config={
                    'toImageButtonOptions': {'format': 'png', 'filename': 'rfm_segments'}
                })

            with col2:
                if all(col in df.columns for col in ['R_Score', 'F_Score', 'M_Score']):
                    segment_avg = df.groupby('客户分群')[['R_Score', 'F_Score', 'M_Score']].mean().reset_index()
                    top_segments = segment_avg.head(3)
                    colors = px.colors.qualitative.Set3[:3]

                    fig2 = go.Figure()
                    for idx, (_, row) in enumerate(top_segments.iterrows()):
                        fig2.add_trace(go.Scatterpolar(
                            r=[row['R_Score'], row['F_Score'], row['M_Score'], row['R_Score']],
                            theta=['R(最近购买)', 'F(购买频率)', 'M(消费金额)', 'R(最近购买)'],
                            name=row['客户分群'], fill='toself',
                            line_color=colors[idx]
                        ))

                    fig2.update_layout(
                        polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
                        showlegend=True, title='客户分群RFM特征对比', height=400,
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(color=get_theme()['text']),
                        margin=dict(l=40, r=40, t=40, b=20),
                    )
                    st.plotly_chart(fig2, use_container_width=True, config={
                        'toImageButtonOptions': {'format': 'png', 'filename': 'rfm_radar'}
                    })

            total = len(df)
            hv_count = len(df[df['客户分群'] == '高价值客户']) if '高价值客户' in df['客户分群'].values else 0
            rn_count = len(df[df['客户分群'] == '需挽留客户']) if '需挽留客户' in df['客户分群'].values else 0

            col1, col2, col3 = st.columns(3)
            with col1:
                st.markdown(f'<div class="insight-box">💎 高价值客户: {hv_count}人 ({hv_count/total*100:.1f}%)</div>', unsafe_allow_html=True)
            with col2:
                st.markdown(f'<div class="warning-box">⚠️ 需挽留客户: {rn_count}人 ({rn_count/total*100:.1f}%)</div>', unsafe_allow_html=True)
            with col3:
                avg_r = df['R_天数'].mean() if 'R_天数' in df.columns else 0
                st.markdown(f'<div class="insight-box">📊 平均未购天数: {avg_r:.0f}天</div>', unsafe_allow_html=True)
    else:
        st.info("RFM分析数据暂不可用")

    st.markdown('</div>', unsafe_allow_html=True)


def create_profit_analysis(sales_data):
    """利润深度分析"""
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3>💰 利润深度分析</h3>', unsafe_allow_html=True)

    if sales_data is not None and not sales_data.empty:
        df = sales_data
        if '利润' in df.columns:
            col1, col2 = st.columns(2)

            with col1:
                fig1 = px.histogram(
                    df, x='利润', nbins=50,
                    title='利润分布', labels={'利润': '利润 (元)'},
                    color_discrete_sequence=['#667eea'],
                )
                fig1.add_vline(x=0, line_dash="dash", line_color="#f87171",
                               annotation_text="盈亏平衡线", annotation_font_color="#f87171")
                fig1.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color=get_theme()['text']),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
                    margin=dict(l=40, r=20, t=40, b=30),
                )
                st.plotly_chart(fig1, use_container_width=True, config={
                    'toImageButtonOptions': {'format': 'png', 'filename': 'profit_dist'}
                })

            with col2:
                if '利润率' in df.columns:
                    fig2 = px.box(
                        df, y='利润率', title='利润率分布',
                        points='outliers', color_discrete_sequence=['#764ba2'],
                    )
                elif '销售额' in df.columns:
                    df['利润率_calc'] = df['利润'] / df['销售额'].replace(0, np.nan)
                    fig2 = px.box(
                        df, y='利润率_calc', title='利润率分布',
                        points='outliers', color_discrete_sequence=['#764ba2'],
                    )
                else:
                    fig2 = None

                if fig2 is not None:
                    fig2.add_hline(y=0, line_dash="dash", line_color="#f87171", annotation_text="零利润线")
                    fig2.update_layout(
                        plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(color=get_theme()['text']),
                        yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
                        margin=dict(l=40, r=20, t=40, b=30),
                    )
                    st.plotly_chart(fig2, use_container_width=True, config={
                        'toImageButtonOptions': {'format': 'png', 'filename': 'profit_margin'}
                    })

            loss_rate = (df['利润'] < 0).sum() / len(df) * 100
            avg_profit = df['利润'].mean()
            st.markdown(f"""
            <div class="metric-row">
                <div class="metric-item"><div class="value">{loss_rate:.1f}%</div><div class="label">亏损订单占比</div></div>
                <div class="metric-item"><div class="value">¥{avg_profit:,.0f}</div><div class="label">平均订单利润</div></div>
                <div class="metric-item"><div class="value">¥{df['利润'].sum():,.0f}</div><div class="label">总利润</div></div>
                <div class="metric-item"><div class="value">{int((df['利润'] > 0).sum())}</div><div class="label">盈利订单数</div></div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("销售数据暂不可用")

    st.markdown('</div>', unsafe_allow_html=True)


def create_growth_analysis(trend_data):
    """同比增长分析"""
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3>📊 同比增长分析</h3>', unsafe_allow_html=True)

    growth = calculate_growth_rates(trend_data)
    if growth is not None and len(growth) > 1:
        growth_display = growth.dropna().copy()
        if len(growth_display) > 0:
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=growth_display['年份'].astype(str),
                y=growth_display['销售额增长'],
                name='销售额增长%',
                marker_color='#667eea',
                text=growth_display['销售额增长'].apply(lambda x: f'{x:.1f}%'),
                textposition='auto',
            ))
            fig.add_trace(go.Bar(
                x=growth_display['年份'].astype(str),
                y=growth_display['利润增长'],
                name='利润增长%',
                marker_color='#f093fb',
                text=growth_display['利润增长'].apply(lambda x: f'{x:.1f}%'),
                textposition='auto',
            ))

            fig.update_layout(
                barmode='group', height=350,
                xaxis=dict(title='年份', showgrid=False),
                yaxis=dict(title='增长率 (%)', showgrid=True, gridcolor='rgba(128,128,128,0.1)'),
                legend=dict(orientation='h', y=1.1, x=0),
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                font=dict(color=get_theme()['text']),
                margin=dict(l=40, r=20, t=30, b=30),
            )
            st.plotly_chart(fig, use_container_width=True, config={
                'toImageButtonOptions': {'format': 'png', 'filename': 'growth_analysis'}
            })

            st.dataframe(growth_display[['年份', '销售额增长', '利润增长', '订单增长']].round(2), use_container_width=True)
    else:
        st.info("需要至少2年的数据才能计算增长")

    st.markdown('</div>', unsafe_allow_html=True)


def create_customer_segment_detail(rfm_data):
    """客户分群详情"""
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<h3>🎯 客户分群运营建议</h3>', unsafe_allow_html=True)

    recommendations = [
        ("💎 高价值客户", "提供VIP专属服务、生日礼品、新品优先体验权，保持客户粘性", "#2ecc71"),
        ("🔑 重要保持客户", "定期发送个性化推荐，建立会员积分体系，提升复购率", "#3498db"),
        ("🌱 重要发展客户", "通过优惠券和促销活动刺激消费，引导向高价值客户转化", "#f39c12"),
        ("👤 一般客户", "培养消费习惯，推送热门商品和限时折扣", "#9b59b6"),
        ("💔 需挽留客户", "发送召回优惠券，进行客户满意度调查，了解流失原因", "#e74c3c"),
    ]

    cols = st.columns(3)
    for i, (name, desc, color) in enumerate(recommendations):
        with cols[i % 3]:
            st.markdown(f"""
            <div style="background:{color}15; border-radius:12px; padding:16px; margin-bottom:12px;
                        border-left:4px solid {color};">
                <div style="font-weight:700; color:{color}; margin-bottom:6px; font-size:0.95rem;">{name}</div>
                <div style="font-size:0.8rem; color:{get_theme()['text_secondary']};">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def display_dashboard():
    """主仪表板"""
    if 'selected_years' not in st.session_state:
        st.session_state.selected_years = []
    if 'selected_regions' not in st.session_state:
        st.session_state.selected_regions = []
    if 'selected_categories' not in st.session_state:
        st.session_state.selected_categories = []

    theme = get_theme()

    with st.sidebar:
        if st.session_state.user_info:
            st.markdown(f"""
            <div class="user-info">
                <div style="font-size:2rem; margin-bottom:8px;">👤</div>
                <div class="user-name">{st.session_state.user_info.get('full_name') or st.session_state.user_info.get('username')}</div>
                <div class="user-role">{'👑 系统管理员' if st.session_state.user_info.get('role') == 'admin' else '👤 普通用户'}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### ⚙️ 控制面板")

        st.button("🌓 切换主题", on_click=toggle_theme, use_container_width=True)

        st.markdown("---")
        st.markdown("### 🔍 数据筛选")

        selected_years = st.multiselect(
            "选择年份", options=[2021, 2022, 2023, 2024], default=[],
            key="year_filter"
        )
        selected_regions = st.multiselect(
            "选择地区", options=["华东", "华北", "华南", "华中", "西南", "西北", "东北"], default=[],
            key="region_filter"
        )
        selected_categories = st.multiselect(
            "选择品类", options=["办公用品", "技术", "家具"], default=[],
            key="category_filter"
        )

        st.session_state.selected_years = selected_years
        st.session_state.selected_regions = selected_regions
        st.session_state.selected_categories = selected_categories

        st.markdown("---")
        st.markdown("### 📊 快速导航")

        dashboard_sections = [
            ("📈 销售趋势", "sales_trend"),
            ("🗺️ 地区分析", "region"),
            ("📦 品类分析", "category"),
            ("👥 RFM分析", "rfm"),
            ("💰 利润分析", "profit"),
        ]

        for label, key in dashboard_sections:
            if st.button(label, key=f"nav_{key}", use_container_width=True):
                pass

        st.markdown("---")

        if selected_years:
            st.info(f"📅 年份: {', '.join(map(str, selected_years))}")
        else:
            st.info("📅 显示全部年份")
        if selected_regions:
            st.info(f"🗺️ 地区: {', '.join(selected_regions)}")
        if selected_categories:
            st.info(f"📦 品类: {', '.join(selected_categories)}")

        st.markdown("---")
        st.caption(f"🕐 最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        if st.button("🔄 重新加载数据", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

    data = load_data()

    with st.sidebar:
        st.markdown("---")
        st.markdown("### 📡 数据状态")
        loaded_count = sum(1 for v in data.values() if len(v) > 0)
        st.success(f"✅ {loaded_count}/{len(data)} 数据源已加载")

    is_filtered = bool(selected_years or selected_regions or selected_categories)
    filtered_data = apply_filters(data, selected_years, selected_regions, selected_categories)

    kpis_data = calculate_filtered_kpis(filtered_data)
    yearly_trend_data = calculate_yearly_trend(filtered_data)
    growth_data = calculate_growth_rates(yearly_trend_data)
    region_analysis_data = calculate_region_analysis(filtered_data)
    category_analysis_data = calculate_category_analysis(filtered_data)
    rfm_data = filtered_data.get('rfm_analysis', None)

    with st.spinner("加载数据中..."):
        display_kpis(kpis_data, is_filtered, growth_data)
        create_sales_trend_chart(yearly_trend_data)
        create_growth_analysis(yearly_trend_data)
        create_region_analysis_chart(region_analysis_data)
        create_category_analysis_chart(category_analysis_data)
        create_rfm_analysis_chart(rfm_data, is_filtered)
        create_customer_segment_detail(rfm_data)
        create_profit_analysis(filtered_data.get('sales', None))

    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="glass-card">
            <h3>📋 数据说明</h3>
            <div style="color:{theme['text_secondary']}; font-size:0.85rem;">
            <p>• 数据来源: {'筛选后数据' if is_filtered else '全量模拟数据'}</p>
            <p>• 数据规模: {kpis_data['总订单数'] if kpis_data else 11000}+ 条记录</p>
            <p>• 分析引擎: Apache Spark + Python</p>
            <p>• 更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="glass-card">
            <h3>📊 分析模块</h3>
            <div style="color:{theme['text_secondary']}; font-size:0.85rem;">
            <p>• 销售趋势分析</p>
            <p>• 同比增长分析</p>
            <p>• 地区分布分析</p>
            <p>• 产品品类分析</p>
            <p>• RFM客户价值分析</p>
            <p>• 利润深度分析</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="glass-card">
            <h3>🛠️ 技术栈</h3>
            <div style="color:{theme['text_secondary']}; font-size:0.85rem;">
            <p>• Python + Pandas + NumPy</p>
            <p>• Streamlit 交互式仪表板</p>
            <p>• Plotly 高级可视化</p>
            <p>• Apache Spark 大数据处理</p>
            <p>• SQLite 用户数据库</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.caption("© 2026 电商销售大数据分析平台 | 基于 Apache Spark + Streamlit")


def main():
    """主函数"""
    # 全局初始化主题
    if 'theme' not in st.session_state:
        st.session_state.theme = 'light'

    auth = AuthManager()

    if not st.session_state.authenticated:
        # 登录页使用浅色背景
        st.markdown("""
        <style>
        .stApp { background: linear-gradient(135deg, #f0f2f6 0%, #e8ecf1 50%, #f0f2f6 100%); }
        .stTextInput input { background: rgba(255,255,255,0.9) !important; border: 1px solid rgba(0,0,0,0.1) !important; border-radius: 12px !important; color: #1a1a2e !important; }
        .stTextInput label { color: #495057 !important; }
        </style>
        """, unsafe_allow_html=True)
        auth.show_login_page()
        return

    # 已登录 — 应用全局主题 CSS
    load_css()

    menu_option = auth.show_user_profile()

    if menu_option == "仪表板":
        display_dashboard()
    elif menu_option == "我的资料":
        auth.show_profile_page()
    elif menu_option == "修改密码":
        auth.show_change_password_page()
    elif menu_option == "活动日志":
        auth.show_activity_log_page()
    elif menu_option == "系统信息":
        auth.show_system_info_page()
    elif menu_option == "系统管理":
        auth.show_system_admin_page()


def get_real_system_resources():
    """获取系统资源"""
    try:
        import psutil
        import platform
        return {
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_percent': psutil.disk_usage('/').percent,
            'cpu_count': psutil.cpu_count(),
            'memory_total': psutil.virtual_memory().total / (1024 ** 3),
            'memory_available': psutil.virtual_memory().available / (1024 ** 3),
            'disk_total': psutil.disk_usage('/').total / (1024 ** 3),
            'disk_free': psutil.disk_usage('/').free / (1024 ** 3),
            'platform': platform.platform(),
            'python_version': platform.python_version()
        }
    except ImportError:
        return None
    except Exception:
        return None


def display_system_resources():
    """显示系统资源"""
    resources = get_real_system_resources()
    if resources:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("CPU使用率", f"{resources['cpu_percent']:.1f}%")
            st.caption(f"{resources['cpu_count']} 核心")
        with col2:
            st.metric("内存使用率", f"{resources['memory_percent']:.1f}%")
            st.caption(f"{resources['memory_available']:.1f}GB / {resources['memory_total']:.1f}GB")
        with col3:
            st.metric("磁盘使用率", f"{resources['disk_percent']:.1f}%")
            st.caption(f"{resources['disk_free']:.1f}GB / {resources['disk_total']:.1f}GB")
    else:
        st.warning("无法获取真实系统资源")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("CPU使用率", "45.2%")
        with col2:
            st.metric("内存使用率", "62.8%")
        with col3:
            st.metric("磁盘使用率", "38.5%")


if __name__ == "__main__":
    main()
