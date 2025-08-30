# 2025挑战杯比赛项目审核信息自动爬取系统

自动登录爬取2025挑战杯比赛项目审核信息，每半小时执行一次，并通过PushPlus推送给用户。

## 功能特性

- 自动登录2025挑战杯系统
- 智能爬取项目审核详情页面
- 解析完整的审核记录（时间、审核者、状态变化、原因）
- 数据去重和存储
- PushPlus消息推送
- 完整的日志记录

## 爬取逻辑

系统会：
1. 登录2025挑战杯系统
2. 获取项目列表页面
3. 遍历每个项目的审核详情链接
4. 解析审核记录表格，提取：
   - 项目名称
   - 审核时间
   - 审核者
   - 审核前状态
   - 审核后状态
   - 审核原因
5. 对比历史数据，推送新的审核记录

## 安装依赖

```bash
pip install -r requirements.txt
```

## 配置说明

1. 修改 `user_config.json` 文件中的配置信息：

```bash
{
    "users": [
      {
        "id": "1",
        "name": "用户1",
        "username": "登录账号1",
        "password": "登录密码1",
        "pushplus_token": "pushplus推送的token1",
        "enabled": true
      },
      {
        "id": "2",
        "name": "备注的名称",
        "username": "登录账号2",
        "password": "登录密码2",
        "pushplus_token": "pushplus推送的token2",
        "enabled": true
      }
    ],

# 爬取配置（已预设为2025挑战杯）
    "settings": {
      "login_url": "https://2025.tiaozhanbei.net/d49/accounts/login/",
      "audit_url": "https://2025.tiaozhanbei.net/m424/matchflow/my_projects/",
      "crawl_interval": 30, #每次间隔多久检查一次状态
      "max_projects_per_user": 10 #最大用户数量
    }
  }
```

## 使用方法

### 命令行运行
```bash
python main.py
```

### 后台运行
```bash
nohup python main.py > output.log 2>&1 &
```

## 系统特点

- **智能登录**：自动获取CSRF token，模拟真实浏览器登录
- **深度爬取**：获取每个项目的详细审核记录，不只是基本信息
- **灵活解析**：支持多种页面结构，自动适应不同格式
- **调试友好**：爬取失败时自动保存页面内容用于分析
- **数据去重**：基于项目名称、审核时间和审核者避免重复推送
- **请求控制**：限制并发请求数量，避免对服务器造成压力

## 注意事项

1. 确保用户名密码正确
2. 确保PushPlus Token有效
3. 首次运行会生成数据文件和日志文件
4. 如果爬取失败，查看 `debug_projects_page.html` 文件分析页面结构
5. 系统会限制同时爬取的项目数量，避免请求过多

## 文件结构

- `main.py` - 主程序入口
- `crawler.py` - 爬虫核心模块（已适配2025挑战杯审核详情）
- `pushplus.py` - PushPlus推送模块
- `config.py` - 配置文件
- `requirements.txt` - 依赖包列表
- `user_config.json` - 配置文件信息
- `audit_data.json` - 数据存储文件（运行时自动生成）
- `crawler.log` - 日志文件（运行时自动生成）
- `debug_projects_page.html` - 项目列表调试页面（爬取失败时生成）
