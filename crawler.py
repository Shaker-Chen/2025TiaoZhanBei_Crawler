import requests
import json
import time
import logging
import urllib3
from bs4 import BeautifulSoup
from fake_useragent import UserAgent
import os

# 抑制SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class AuditCrawler:
    def __init__(self, user_config):
        """
        初始化爬虫
        :param user_config: 用户配置字典
        """
        self.user_config = user_config
        self.username = user_config['username']
        self.password = user_config['password']
        self.user_id = user_config['id']
        self.user_name = user_config['name']
        
        # 从配置文件读取URL
        self.login_url = user_config.get('login_url', "https://2025.tiaozhanbei.net/d49/accounts/login/")
        self.audit_url = user_config.get('audit_url', "https://2025.tiaozhanbei.net/m424/matchflow/my_projects/")
        
        # 数据文件按用户ID命名
        self.data_file = f"audit_data_{self.user_id}.json"
        
        # 初始化日志
        self.logger = logging.getLogger(f"{__name__}.{self.user_id}")
        
        # 创建session
        self.session = requests.Session()
        self.session.proxies = {}
        self.session.verify = False
        
        # 设置User-Agent
        try:
            ua = UserAgent()
            self.session.headers.update({'User-Agent': ua.random})
        except:
            self.session.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
        
        # 加载现有数据
        self.existing_data = self.load_data()
    
    def load_data(self):
        """加载已存储的数据"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.existing_data = json.load(f)
        except FileNotFoundError:
            self.existing_data = []
    
    def save_data(self):
        """保存数据到文件"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.existing_data, f, ensure_ascii=False, indent=2)
    
    def login(self):
        """登录系统"""
        try:
            # 先获取登录页面，获取CSRF token
            response = self.session.get(self.login_url, headers=self.session.headers)
            if response.status_code != 200:
                self.logger.error(f"获取登录页面失败，状态码: {response.status_code}")
                return False
            
            # 解析CSRF token
            soup = BeautifulSoup(response.text, 'html.parser')
            csrf_token = soup.find('input', {'name': 'csrfmiddlewaretoken'})
            if not csrf_token:
                self.logger.error("未找到CSRF token")
                return False
            
            csrf_value = csrf_token.get('value')
            self.logger.info(f"获取到CSRF token: {csrf_value}")
            
            # 准备登录数据
            login_data = {
                'csrfmiddlewaretoken': csrf_value,
                'username': self.username,
                'password': self.password
            }
            
            # 设置登录请求的headers
            login_headers = {
                'Content-Type': 'application/x-www-form-urlencoded',
                'Origin': 'https://2025.tiaozhanbei.net',
                'Referer': self.login_url,
                'Upgrade-Insecure-Requests': '1',
                'User-Agent': self.session.headers['User-Agent']
            }
            
            # 发送登录请求
            response = self.session.post(
                self.login_url,
                data=login_data,
                headers=login_headers,
                allow_redirects=False
            )
            
            self.logger.info(f"登录响应状态码: {response.status_code}")
            
            # 检查登录结果
            if response.status_code == 302:
                # 302重定向通常表示登录成功
                self.logger.info("登录成功（302重定向）")
                return True
            elif response.status_code == 200:
                # 200状态码需要检查响应内容
                self.logger.info("收到200响应，检查登录状态...")
                
                # 保存响应内容用于调试
                debug_file = f'debug_login_response_{self.user_id}.html'
                with open(debug_file, 'w', encoding='utf-8') as f:
                    f.write(response.text)
                self.logger.info(f"已保存登录响应到 {debug_file}")
                
                # 检查响应内容中是否包含登录成功的标识
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # 检查是否包含登录失败的错误信息
                error_msg = soup.find(text=lambda text: text and '请输入正确的用户名和密码' in text)
                if error_msg:
                    self.logger.error("登录失败：用户名或密码错误")
                    print(f"❌ 用户 {self.user_name} 登录失败：用户名或密码错误")
                    return False
                
                # 检查是否包含登录成功的标识（如用户信息、退出链接等）
                success_indicators = [
                    '退出',
                    'logout',
                    '个人中心',
                    '我的项目'
                ]
                
                for indicator in success_indicators:
                    if indicator in response.text:
                        self.logger.info(f"登录成功，找到标识: {indicator}")
                        return True
                
                # 如果没有找到明确的成功标识，但也没有错误信息，可能是登录成功
                self.logger.warning("无法确定登录状态，但可能已成功")
                return True
            else:
                self.logger.error(f"登录失败，状态码: {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"登录过程中发生错误: {e}")
            return False
    
    def crawl_audit_info(self):
        """爬取审核信息"""
        try:
            # 先登录
            if not self.login():
                self.logger.error("登录失败，无法爬取信息")
                print(f"❌ 用户 {self.user_name} 登录失败，无法爬取信息")
                return []
            
            # 获取项目列表页面
            response = self.session.get(self.audit_url, timeout=10)
            if response.status_code != 200:
                self.logger.error(f"获取项目列表失败，状态码: {response.status_code}")
                return []
            
            # 保存页面内容用于调试
            debug_file = f'debug_projects_page_{self.user_id}.html'
            with open(debug_file, 'w', encoding='utf-8') as f:
                f.write(response.text)
            self.logger.info(f"已保存项目列表页面到 {debug_file}")
            
            # 解析项目列表
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # 查找项目链接（根据实际页面结构调整选择器）
            project_links = soup.find_all('a', href=True)
            
            # 过滤出项目详情链接
            project_links = [link for link in project_links if '/examine_detail/' in link.get('href', '')]
            
            if not project_links:
                self.logger.warning("未找到项目链接")
                print(f"❌ 用户 {self.user_name} 未找到项目链接")
                return []
            
            print(f"✅ 用户 {self.user_name} 登录成功！找到 {len(project_links)} 个项目")
            
            audit_records = []
            
            # 遍历每个项目获取详细信息
            max_projects = self.user_config.get('max_projects_per_user', 10)
            for i, link in enumerate(project_links[:max_projects]):
                project_name = link.get_text(strip=True)
                project_url = link['href']
                
                if not project_name:
                    project_name = f"项目{i+1}"
                
                print(f"📋 项目 {i+1}: {project_name}")
                
                # 获取项目详情页面
                if not project_url.startswith('http'):
                    project_url = f"https://2025.tiaozhanbei.net{project_url}"
                
                try:
                    detail_response = self.session.get(project_url, timeout=10)
                    if detail_response.status_code == 200:
                        detail_soup = BeautifulSoup(detail_response.content, 'html.parser')
                        
                        # 解析审核记录表格
                        audit_table = detail_soup.find('table', class_='h_table')
                        if audit_table:
                            rows = audit_table.find_all('tr')[1:]  # 跳过表头
                            
                            print(f"   📊 审核记录数量: {len(rows)}")
                            
                            for row in rows:
                                cells = row.find_all(['td', 'th'])
                                if len(cells) >= 5:
                                    audit_time = cells[0].get_text(strip=True)
                                    auditor = cells[1].get_text(strip=True)
                                    before_status = cells[2].get_text(strip=True)
                                    after_status = cells[3].get_text(strip=True)
                                    reason = cells[4].get_text(strip=True)
                                    
                                    print(f"   ⏰ {audit_time} | 👤 {auditor} | 📝 {before_status} → {after_status} | 💬 {reason}")
                                    
                                    # 保存审核记录
                                    record = {
                                        'project_name': project_name,
                                        'audit_time': audit_time,
                                        'auditor': auditor,
                                        'before_status': before_status,
                                        'after_status': after_status,
                                        'reason': reason,
                                        'user_id': self.user_id,
                                        'user_name': self.user_name
                                    }
                                    audit_records.append(record)
                        else:
                            print(f"   ❌ 未找到审核记录表格")
                            
                except Exception as e:
                    self.logger.error(f"获取项目 {project_name} 详情失败: {e}")
                    print(f"   ❌ 获取详情失败: {e}")
                    continue
            
            return audit_records
            
        except Exception as e:
            self.logger.error(f"爬取异常: {e}")
            print(f"❌ 用户 {self.user_name} 爬取异常: {e}")
            return []
    
    def get_new_records(self, current_records):
        """获取新的审核记录"""
        try:
            # 加载已推送的记录
            sent_records = self.load_sent_records()
            
            # 找出新记录
            new_records = []
            for record in current_records:
                # 创建唯一标识符
                record_key = f"{record['project_name']}_{record['audit_time']}_{record['auditor']}"
                
                if record_key not in sent_records:
                    new_records.append(record)
            
            return new_records
            
        except Exception as e:
            self.logger.error(f"获取新记录失败: {e}")
            return current_records  # 如果出错，返回所有记录
    
    def update_sent_records(self, new_records):
        """更新已推送的记录"""
        try:
            # 加载现有记录
            sent_records = self.load_sent_records()
            
            # 添加新记录
            for record in new_records:
                record_key = f"{record['project_name']}_{record['audit_time']}_{record['auditor']}"
                sent_records[record_key] = {
                    'project_name': record['project_name'],
                    'audit_time': record['audit_time'],
                    'auditor': record['auditor'],
                    'before_status': record['before_status'],
                    'after_status': record['after_status'],
                    'reason': record['reason'],
                    'user_id': record.get('user_id', self.user_id),
                    'user_name': record.get('user_name', self.user_name),
                    'sent_time': time.strftime('%Y-%m-%d %H:%M:%S')
                }
            
            # 保存到文件
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(sent_records, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"已更新 {len(new_records)} 条推送记录")
            
        except Exception as e:
            self.logger.error(f"更新推送记录失败: {e}")
    
    def load_sent_records(self):
        """加载已推送的记录"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    # 确保返回的是字典格式
                    if isinstance(data, dict):
                        return data
                    else:
                        # 如果是列表格式，转换为字典格式
                        self.logger.warning("检测到旧格式数据，正在转换...")
                        return self._convert_list_to_dict(data)
            return {}
        except Exception as e:
            self.logger.error(f"加载推送记录失败: {e}")
            return {}
    
    def _convert_list_to_dict(self, data_list):
        """将列表格式的数据转换为字典格式"""
        try:
            converted = {}
            for item in data_list:
                if isinstance(item, dict):
                    record_key = f"{item.get('project_name', '')}_{item.get('audit_time', '')}_{item.get('auditor', '')}"
                    converted[record_key] = item
            return converted
        except Exception as e:
            self.logger.error(f"数据格式转换失败: {e}")
            return {}
