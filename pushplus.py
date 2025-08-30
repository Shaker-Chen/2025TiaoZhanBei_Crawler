import requests
import json
import time

class PushPlus:
    def __init__(self, pushplus_token):
        """
        初始化PushPlus推送
        :param pushplus_token: 推送token
        """
        self.token = pushplus_token
        self.base_url = "http://www.pushplus.plus/send"
        self.channel = "wechat"  # 发送渠道：微信公众号
        self.template = "html"   # 模板：HTML格式
    
    def send_message(self, title, content):
        """发送消息到微信公众号"""
        try:
            # 准备请求数据
            data = {
                "token": self.token,
                "title": title,
                "content": content,
                "template": self.template,
                "channel": self.channel
            }
            
            # 发送POST请求
            response = requests.post(
                self.base_url,
                json=data,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('code') == 200:
                    print(f"✅ 消息推送成功！流水号: {result.get('data')}")
                    return True
                else:
                    print(f"❌ 消息推送失败: {result.get('msg')}")
                    return False
            else:
                print(f"❌ 请求失败，状态码: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ 推送异常: {e}")
            return False
    
    def format_audit_message(self, audit_records, user_name):
        """格式化审核信息为美化的HTML消息"""
        if not audit_records:
            return "暂无新的审核信息"

        # 按项目分组
        projects = {}
        for record in audit_records:
            project_name = record['project_name']
            if project_name not in projects:
                projects[project_name] = []
            projects[project_name].append(record)

        html_content = f"""
        <div style="font-family: 'Microsoft YaHei', Arial, sans-serif; max-width: 800px; margin: 0 auto; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 15px; color: white;">
            <div style="background: rgba(255, 255, 255, 0.95); padding: 25px; border-radius: 12px; color: #333; box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);">
                <h1 style="text-align: center; color: #667eea; margin-bottom: 10px; font-size: 24px; text-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    🏆 挑战杯项目审核信息更新 - {user_name}
                </h1>
                <p style="text-align: center; color: #666; margin-bottom: 25px; font-size: 16px;">
                    发现 <span style="color: #e74c3c; font-weight: bold; font-size: 18px;">{len(audit_records)}</span> 条新的审核记录
                </p>
        """

        # 为每个项目创建审核记录表格
        for i, (project_name, records) in enumerate(projects.items()):
            html_content += f"""
                <div style="margin-bottom: 30px; border: 2px solid #e8f4fd; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
                    <div style="background: linear-gradient(135deg, #667eea, #764ba2); padding: 15px; color: white;">
                        <h3 style="margin: 0; font-size: 18px; text-align: center;">
                            📋 项目 {i+1}: {project_name}
                        </h3>
                    </div>
                    <div style="padding: 20px; background: white;">
                        <table style="width: 100%; border-collapse: collapse; margin-top: 10px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
                            <thead>
                                <tr style="background: linear-gradient(135deg, #f8f9fa, #e9ecef);">
                                        <th style="padding: 12px; border: 1px solid #dee2e6; text-align: center; font-weight: bold; color: #495057; min-width: 120px;">⏰ 审核时间</th>
                                        <th style="padding: 12px; border: 1px solid #dee2e6; text-align: center; font-weight: bold; color: #495057; min-width: 100px;">👤 审核者</th>
                                        <th style="padding: 12px; border: 1px solid #dee2e6; text-align: center; font-weight: bold; color: #495057; min-width: 150px;">📝 状态变化</th>
                                        <th style="padding: 12px; border: 1px solid #dee2e6; text-align: center; font-weight: bold; color: #495057; min-width: 200px;">💬 审核原因</th>
                                    </tr>
                            </thead>
                            <tbody>
            """

            for record in records:
                # 根据审核状态设置颜色
                status_color = "#28a745" if "通过" in record['after_status'] else "#ffc107" if "预通过" in record['after_status'] else "#dc3545"

                html_content += f"""
                    <tr style="background: {('rgba(40, 167, 69, 0.1)' if "通过" in record['after_status'] else 'rgba(255, 193, 7, 0.1)' if "预通过" in record['after_status'] else 'rgba(220, 53, 69, 0.1)')};">
                        <td style="padding: 12px; border: 1px solid #dee2e6; text-align: center; font-weight: 500; color: #495057;">
                            {record['audit_time']}
                        </td>
                        <td style="padding: 12px; border: 1px solid #dee2e6; text-align: center; font-weight: 500; color: #495057;">
                            {record['auditor']}
                        </td>
                        <td style="padding: 12px; border: 1px solid #dee2e6; text-align: center; font-weight: 500;">
                            <span style="color: #6c757d; font-size: 13px;">{record['before_status']}</span>
                            <br><span style="color: #007bff; font-size: 16px;">→</span><br>
                            <span style="color: {status_color}; font-weight: bold; font-size: 14px;">{record['after_status']}</span>
                        </td>
                        <td style="padding: 12px; border: 1px solid #dee2e6; text-align: center; font-weight: 500; color: #495057;">
                            {record['reason'] if record['reason'] != '无' else '<span style="color: #6c757d; font-style: italic;">无特殊说明</span>'}
                        </td>
                    </tr>
                """

        html_content += """
                        </tbody>
                    </table>
                </div>
            </div>
        """

        # 添加统计信息和时间戳
        html_content += f"""
                <div style="background: linear-gradient(135deg, #f8f9fa, #e9ecef); padding: 20px; border-radius: 10px; text-align: center; margin-top: 20px;">
                    <div style="display: flex; justify-content: space-around; flex-wrap: wrap;">
                        <div style="text-align: center; margin: 10px;">
                            <div style="font-size: 24px; font-weight: bold; color: #667eea;">{len(projects)}</div>
                            <div style="font-size: 14px; color: #6c757d;">项目总数</div>
                        </div>
                        <div style="text-align: center; margin: 10px;">
                            <div style="font-size: 24px; font-weight: bold; color: #28a745;">{len([r for r in audit_records if '通过' in r['after_status']])}</div>
                            <div style="font-size: 14px; color: #6c757d;">已通过</div>
                        </div>
                        <div style="text-align: center; margin: 10px;">
                            <div style="font-size: 24px; font-weight: bold; color: #ffc107;">{len([r for r in audit_records if '预通过' in r['after_status']])}</div>
                            <div style="font-size: 14px; color: #6c757d;">预通过</div>
                        </div>
                        <div style="text-align: center; margin: 10px;">
                            <div style="font-size: 24px; font-weight: bold; color: #dc3545;">{len([r for r in audit_records if '通过' not in r['after_status'] and '预通过' not in r['after_status']])}</div>
                            <div style="font-size: 14px; color: #6c757d;">其他状态</div>
                        </div>
                    </div>
                </div>

                <div style="text-align: center; margin-top: 20px; padding: 15px; background: #f8f9fa; border-radius: 8px; border-left: 4px solid #667eea;">
                    <p style="margin: 0; color: #6c757d; font-size: 14px;">
                        📅 发送时间: {time.strftime('%Y年%m月%d日 %H:%M:%S')}
                    </p>
                    <p style="margin: 5px 0 0 0; color: #6c757d; font-size: 12px;">
                        自动爬取系统 | 每30分钟检查一次 | 用户: {user_name}
                    </p>
                </div>
            </div>
        </div>
        """

        return html_content

    def send_audit_notification(self, audit_records, user_name):
        """发送审核信息通知"""
        if not audit_records:
            print(f"📭 用户 {user_name} 暂无审核信息，无需推送")
            return True

        title = f"挑战杯项目审核信息 - {user_name} - {len(audit_records)}条记录"
        content = self.format_audit_message(audit_records, user_name)

        return self.send_message(title, content)
