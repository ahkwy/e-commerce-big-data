import os
from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = PROJECT_ROOT / 'data'
RAW_DIR = DATA_DIR / 'raw'
PROCESSED_DIR = DATA_DIR / 'processed'
RESULTS_DIR = DATA_DIR / 'results'
OUTPUT_DIR = PROJECT_ROOT / 'outputs'
LOG_DIR = PROJECT_ROOT / 'logs'

# 数据文件路径
RAW_EXCEL = RAW_DIR / '商城详细销售数据.xlsx'
CLEANED_CSV = PROCESSED_DIR / 'sales_data_cleaned.csv'
CLEANED_PARQUET = PROCESSED_DIR / 'sales_data_cleaned.parquet'
PROCESSED_CSV = PROCESSED_DIR / 'sales_data_processed.csv'

# 结果文件路径
KPIS_CSV = RESULTS_DIR / 'kpis.csv'
YEARLY_TREND_CSV = RESULTS_DIR / 'yearly_trend.csv'
MONTHLY_TREND_CSV = RESULTS_DIR / 'monthly_trend.csv'
REGION_ANALYSIS_CSV = RESULTS_DIR / 'region_analysis.csv'
CATEGORY_ANALYSIS_CSV = RESULTS_DIR / 'category_analysis.csv'
CUSTOMER_ANALYSIS_CSV = RESULTS_DIR / 'customer_analysis.csv'
RFM_ANALYSIS_CSV = RESULTS_DIR / 'rfm_analysis.csv'
SEGMENT_COUNTS_CSV = RESULTS_DIR / 'segment_counts.csv'
SEGMENT_CONTRIBUTION_CSV = RESULTS_DIR / 'segment_contribution.csv'
SHIPPING_ANALYSIS_CSV = RESULTS_DIR / 'shipping_analysis.csv'
RFM_REPORT_JSON = RESULTS_DIR / 'rfm_report.json'
RFM_SUMMARY_TXT = RESULTS_DIR / 'rfm_summary.txt'
DATA_QUALITY_REPORT_JSON = RESULTS_DIR / 'data_quality_report.json'
DATA_SUMMARY_JSON = RESULTS_DIR / 'data_summary.json'
SYSTEM_SETTINGS_JSON = RESULTS_DIR / 'system_settings.json'

# 数据库路径
USERS_DB = DATA_DIR / 'users.db'

# 确保目录存在
for d in [RAW_DIR, PROCESSED_DIR, RESULTS_DIR, OUTPUT_DIR, LOG_DIR]:
    d.mkdir(parents=True, exist_ok=True)
