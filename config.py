import os
from dotenv import load_dotenv

load_dotenv()

# 爬取配置
LOGIN_URL = os.getenv('LOGIN_URL', 'https://2025.tiaozhanbei.net/d49/accounts/login/')
USERNAME = os.getenv('USERNAME', '')
PASSWORD = os.getenv('PASSWORD', '')
AUDIT_URL = os.getenv('AUDIT_URL', 'https://2025.tiaozhanbei.net/m424/matchflow/my_projects/')

# PushPlus配置
PUSHPLUS_TOKEN = os.getenv('PUSHPLUS_TOKEN', '')
PUSHPLUS_URL = "http://www.pushplus.plus/send"

# 爬取间隔（分钟）
CRAWL_INTERVAL = int(os.getenv('CRAWL_INTERVAL', '30'))

# 数据存储文件
DATA_FILE = 'audit_data.json'
