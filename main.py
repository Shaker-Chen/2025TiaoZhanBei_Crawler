import schedule
import time
import logging
import json
from crawler import AuditCrawler
from pushplus import PushPlus

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('crawler.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def load_users_config():
    """加载用户配置"""
    try:
        with open('users_config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ 未找到用户配置文件 users_config.json")
        return None
    except Exception as e:
        print(f"❌ 加载用户配置失败: {e}")
        return None

def crawl_and_push_for_user(user_config):
    """为单个用户执行爬取任务并推送"""
    try:
        user_id = user_config['id']
        user_name = user_config['name']
        logger = logging.getLogger(f"{__name__}.{user_id}")
        
        logger.info(f"开始为用户 {user_name} 执行爬取任务")
        
        # 创建爬虫实例
        crawler = AuditCrawler(user_config)
        
        # 爬取审核信息
        audit_records = crawler.crawl_audit_info()
        
        if not audit_records:
            logger.info(f"用户 {user_name} 暂无审核信息")
            return
        
        # 创建推送实例
        pusher = PushPlus(user_config['pushplus_token'])
        
        # 检查是否有新信息需要推送
        new_records = crawler.get_new_records(audit_records)
        
        if new_records:
            logger.info(f"用户 {user_name} 发现 {len(new_records)} 条新审核记录，开始推送")
            success = pusher.send_audit_notification(new_records, user_name)
            if success:
                logger.info(f"用户 {user_name} 推送成功")
                # 更新已推送的记录
                crawler.update_sent_records(new_records)
            else:
                logger.error(f"用户 {user_name} 推送失败")
        else:
            logger.info(f"用户 {user_name} 没有新的审核信息，无需推送")
            
    except Exception as e:
        logger.error(f"用户 {user_config.get('name', 'unknown')} 爬取任务执行异常: {e}")

def crawl_and_push():
    """执行所有用户的爬取任务并推送"""
    try:
        logger = logging.getLogger(__name__)
        logger.info("开始执行多用户爬取任务")
        
        # 加载用户配置
        config = load_users_config()
        if not config:
            return
        
        # 遍历所有启用的用户
        for user_config in config['users']:
            if user_config.get('enabled', True):
                crawl_and_push_for_user(user_config)
            else:
                logger.info(f"用户 {user_config.get('name', 'unknown')} 已禁用，跳过")
                
    except Exception as e:
        logger.error(f"多用户爬取任务执行异常: {e}")

def initial_push_for_user(user_config):
    """为单个用户执行启动时初始推送"""
    try:
        user_id = user_config['id']
        user_name = user_config['name']
        logger = logging.getLogger(f"{__name__}.{user_id}")
        
        logger.info(f"为用户 {user_name} 执行启动时初始推送")
        
        # 创建爬虫实例
        crawler = AuditCrawler(user_config)
        
        # 爬取审核信息
        audit_records = crawler.crawl_audit_info()
        
        if not audit_records:
            logger.info(f"用户 {user_name} 暂无审核信息，跳过初始推送")
            return
        
        # 创建推送实例
        pusher = PushPlus(user_config['pushplus_token'])
        
        # 推送所有审核信息
        logger.info(f"用户 {user_name} 推送所有 {len(audit_records)} 条审核记录")
        success = pusher.send_audit_notification(audit_records, user_name)
        
        if success:
            logger.info(f"用户 {user_name} 初始推送成功")
            # 将所有记录标记为已推送
            crawler.update_sent_records(audit_records)
        else:
            logger.error(f"用户 {user_name} 初始推送失败")
            
    except Exception as e:
        logger.error(f"用户 {user_config.get('name', 'unknown')} 初始推送执行异常: {e}")

def initial_push():
    """启动时为所有用户推送一次所有审核信息"""
    try:
        logger = logging.getLogger(__name__)
        logger.info("执行启动时多用户初始推送")
        
        # 加载用户配置
        config = load_users_config()
        if not config:
            return
        
        # 遍历所有启用的用户
        for user_config in config['users']:
            if user_config.get('enabled', True):
                initial_push_for_user(user_config)
            else:
                logger.info(f"用户 {user_config.get('name', 'unknown')} 已禁用，跳过初始推送")
                
    except Exception as e:
        logger.error(f"多用户初始推送执行异常: {e}")

def main():
    """主函数"""
    logger = logging.getLogger(__name__)
    logger.info("启动多用户自动爬取系统")
    
    # 启动时立即为所有用户推送一次
    initial_push()
    
    # 设置定时任务，每30分钟执行一次
    config = load_users_config()
    if config:
        interval = config.get('settings', {}).get('crawl_interval', 30)
        schedule.every(interval).minutes.do(crawl_and_push)
        logger.info(f"定时任务已设置，每{interval}分钟执行一次")
    else:
        schedule.every(30).minutes.do(crawl_and_push)
        logger.info("定时任务已设置，每30分钟执行一次")
    
    # 运行定时任务
    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次

if __name__ == "__main__":
    main()
