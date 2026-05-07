"""邮件发送 - 对应原'发送邮件.vi'和'准备发送邮件.vi'"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional


class EmailSender:
    """邮件发送工具"""

    def __init__(self, smtp_server: str = "", smtp_port: int = 587,
                 username: str = "", password: str = ""):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password

    def prepare_message(self, subject: str, body: str,
                        to_addrs: list, attachments: list = None) -> MIMEMultipart:
        """准备邮件 - 对应原'准备发送邮件.vi'"""
        msg = MIMEMultipart()
        msg['From'] = self.username
        msg['To'] = ', '.join(to_addrs)
        msg['Subject'] = subject

        # 邮件正文
        msg.attach(MIMEText(body, 'plain', 'utf-8'))

        # 附件
        if attachments:
            for filepath in attachments:
                try:
                    with open(filepath, 'rb') as f:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(f.read())
                    encoders.encode_base64(part)
                    import os
                    filename = os.path.basename(filepath)
                    part.add_header('Content-Disposition',
                                   f'attachment; filename="{filename}"')
                    msg.attach(part)
                except Exception:
                    continue

        return msg

    def send(self, subject: str, body: str, to_addrs: list,
             attachments: list = None) -> bool:
        """发送邮件"""
        try:
            msg = self.prepare_message(subject, body, to_addrs, attachments)

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            return True
        except Exception:
            return False

    def send_test_report(self, product_name: str, test_type: str,
                         report_path: str, to_addrs: list) -> bool:
        """发送测试报告邮件"""
        subject = f"测试报告 - {product_name} {test_type}"
        body = (f"产品名称: {product_name}\n"
                f"测试类型: {test_type}\n"
                f"详细报告见附件。")
        return self.send(subject, body, to_addrs, [report_path])
