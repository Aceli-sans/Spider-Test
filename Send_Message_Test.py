#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
邮件发送小程序
支持：QQ邮箱、163邮箱、Gmail、Outlook等
"""

import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
import os
import sys
from pathlib import Path


class EmailSender:
    """邮件发送器"""

    # 常见邮箱SMTP配置
    SMTP_SERVERS = {
        'qq.com': {'host': 'smtp.qq.com', 'port': 465, 'ssl': True},
        '163.com': {'host': 'smtp.163.com', 'port': 465, 'ssl': True},
        '126.com': {'host': 'smtp.126.com', 'port': 465, 'ssl': True},
        'gmail.com': {'host': 'smtp.gmail.com', 'port': 465, 'ssl': True},
        'outlook.com': {'host': 'smtp.office365.com', 'port': 587, 'ssl': False},  # TLS
        'hotmail.com': {'host': 'smtp.office365.com', 'port': 587, 'ssl': False},
        'live.com': {'host': 'smtp.office365.com', 'port': 587, 'ssl': False},
        'yahoo.com': {'host': 'smtp.mail.yahoo.com', 'port': 465, 'ssl': True},
        'sina.com': {'host': 'smtp.sina.com', 'port': 465, 'ssl': True},
        'sohu.com': {'host': 'smtp.sohu.com', 'port': 465, 'ssl': True},
    }

    def __init__(self, sender_email: str, auth_code: str, smtp_host: str = None, smtp_port: int = None,
                 use_ssl: bool = True):
        """
        初始化邮件发送器

        Args:
            sender_email: 发件人邮箱地址
            auth_code: 邮箱授权码（不是登录密码！）
            smtp_host: SMTP服务器地址，自动识别时可不填
            smtp_port: SMTP端口，自动识别时可不填
            use_ssl: 是否使用SSL加密
        """
        self.sender_email = sender_email
        self.auth_code = auth_code

        # 自动识别SMTP配置
        if smtp_host is None:
            config = self._auto_detect_config(sender_email)
            self.smtp_host = config['host']
            self.smtp_port = config['port']
            self.use_ssl = config['ssl']
        else:
            self.smtp_host = smtp_host
            self.smtp_port = smtp_port
            self.use_ssl = use_ssl

        self.server = None

    def _auto_detect_config(self, email: str) -> dict:
        """根据邮箱后缀自动识别SMTP配置"""
        domain = email.split('@')[-1].lower()
        if domain in self.SMTP_SERVERS:
            return self.SMTP_SERVERS[domain]
        else:
            # 默认配置（建议手动指定）
            print(f"⚠️ 未识别的邮箱域名 '{domain}'，使用默认SSL配置")
            return {'host': f'smtp.{domain}', 'port': 465, 'ssl': True}

    def _connect(self):
        """建立SMTP连接"""
        try:
            if self.use_ssl:
                context = ssl.create_default_context()
                self.server = smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=context, timeout=10)
            else:
                self.server = smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=10)
                self.server.starttls()  # TLS加密

            self.server.login(self.sender_email, self.auth_code)
            print(f"✅ 成功连接到 {self.smtp_host}")
            return True

        except Exception as e:
            print(f"❌ 连接失败: {e}")
            return False

    def send_text(self, to_email: str, subject: str, content: str, cc: list = None) -> bool:
        """
        发送纯文本邮件

        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            content: 邮件正文
            cc: 抄送列表，如 ['cc1@qq.com', 'cc2@163.com']
        """
        msg = MIMEText(content, 'plain', 'utf-8')
        msg['From'] = self.sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        msg['Date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S %z')

        if cc:
            msg['Cc'] = ', '.join(cc)
            to_addrs = [to_email] + cc
        else:
            to_addrs = [to_email]

        return self._send(msg, to_addrs)

    def send_html(self, to_email: str, subject: str, html_content: str, cc: list = None) -> bool:
        """
        发送HTML邮件（支持富文本、图片、链接等）

        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            html_content: HTML格式正文
            cc: 抄送列表
        """
        msg = MIMEMultipart('alternative')
        msg['From'] = self.sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        msg['Date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S %z')

        # 同时添加纯文本和HTML版本
        text_part = MIMEText("您的邮箱不支持HTML显示，请使用支持HTML的邮箱客户端。", 'plain', 'utf-8')
        html_part = MIMEText(html_content, 'html', 'utf-8')

        msg.attach(text_part)
        msg.attach(html_part)

        if cc:
            msg['Cc'] = ', '.join(cc)
            to_addrs = [to_email] + cc
        else:
            to_addrs = [to_email]

        return self._send(msg, to_addrs)

    def send_with_attachment(self, to_email: str, subject: str, content: str,
                             attachments: list, is_html: bool = False, cc: list = None) -> bool:
        """
        发送带附件的邮件

        Args:
            to_email: 收件人邮箱
            subject: 邮件主题
            content: 邮件正文
            attachments: 附件路径列表，如 ['/path/to/file.pdf', '/path/to/image.jpg']
            is_html: 正文是否为HTML格式
            cc: 抄送列表
        """
        msg = MIMEMultipart()
        msg['From'] = self.sender_email
        msg['To'] = to_email
        msg['Subject'] = subject
        msg['Date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S %z')

        if cc:
            msg['Cc'] = ', '.join(cc)
            to_addrs = [to_email] + cc
        else:
            to_addrs = [to_email]

        # 正文
        content_type = 'html' if is_html else 'plain'
        msg.attach(MIMEText(content, content_type, 'utf-8'))

        # 附件
        for file_path in attachments:
            if not os.path.exists(file_path):
                print(f"⚠️ 附件不存在: {file_path}")
                continue

            filename = os.path.basename(file_path)
            try:
                with open(file_path, 'rb') as f:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(f.read())

                encoders.encode_base64(part)
                # 处理中文文件名
                from email.header import Header
                part.add_header(
                    'Content-Disposition',
                    f'attachment; filename="{Header(filename, "utf-8").encode()}"'
                )
                msg.attach(part)
                print(f"📎 已添加附件: {filename}")
            except Exception as e:
                print(f"❌ 添加附件失败 {filename}: {e}")

        return self._send(msg, to_addrs)

    def _send(self, msg, to_addrs: list) -> bool:
        """执行发送"""
        if not self.server and not self._connect():
            return False

        try:
            self.server.sendmail(self.sender_email, to_addrs, msg.as_string())
            print(f"✅ 邮件发送成功！收件人: {', '.join(to_addrs)}")
            return True
        except Exception as e:
            print(f"❌ 发送失败: {e}")
            return False

    def close(self):
        """关闭连接"""
        if self.server:
            self.server.quit()
            print("🔒 连接已关闭")

    def __enter__(self):
        self._connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False


# ==================== 使用示例 ====================

def load_email_config():
    """从 login_info 读取邮箱与授权码（第 3、4 行），勿在代码中写明文密钥。"""
    candidates = [
        Path(__file__).parent / "src2" / "login_info",
        Path(__file__).parent / "login_info",
    ]
    for path in candidates:
        if not path.is_file():
            continue
        lines = [
            line.strip()
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        if len(lines) >= 4:
            sender = lines[2]
            to_addr = lines[4] if len(lines) >= 5 else lines[2]
            return sender, lines[3], to_addr
    return None, None, None


def demo():
    """演示如何发送邮件"""

    SENDER_EMAIL, AUTH_CODE, TO_EMAIL = load_email_config()

    print("=" * 50)
    print("📧 Python邮件发送小程序")
    print("=" * 50)

    if not SENDER_EMAIL or not AUTH_CODE:
        print("\n⚠️ 未找到邮箱配置。请创建 src2/login_info（可参考 src2/login_info.example）")
        print("  第 3 行：发件邮箱")
        print("  第 4 行：SMTP 授权码（不是登录密码）")
        print("\n如何获取授权码：")
        print("  • QQ邮箱: 设置 → 账户 → 开启SMTP服务 → 生成授权码")
        print("  • 163邮箱: 设置 → POP3/SMTP/IMAP → 开启服务 → 授权码管理")
        print("  • Gmail: 需要开启'不够安全的应用访问'或使用应用专用密码")
        sys.exit(1)

    # 示例1：发送纯文本邮件
    print("\n【示例1】发送纯文本邮件...")
    with EmailSender(SENDER_EMAIL, AUTH_CODE) as sender:
        sender.send_text(
            to_email=TO_EMAIL,
            subject="测试邮件 - 纯文本",
            content="""你好！

这是一封来自Python程序的测试邮件。

发送时间：{}
""".format(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        )

    # 示例2：发送HTML邮件
    print("\n【示例2】发送HTML邮件...")
    with EmailSender(SENDER_EMAIL, AUTH_CODE) as sender:
        html_body = """
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6;">
            <h2 style="color: #2c3e50;">🎉 HTML邮件测试</h2>
            <p>这是一封<strong>HTML格式</strong>的邮件，支持：</p>
            <ul>
                <li>✅ 富文本样式</li>
                <li>✅ 颜色和高亮</li>
                <li>✅ 图片和链接</li>
            </ul>
            <p style="color: #e74c3c;">发送时间：{}</p>
            <hr>
            <p style="font-size: 12px; color: #95a5a6;">本邮件由Python自动发送</p>
        </body>
        </html>
        """.format(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

        sender.send_html(
            to_email=TO_EMAIL,
            subject="测试邮件 - HTML格式",
            html_content=html_body
        )

    # 示例3：发送带附件的邮件（如果有文件的话）
    print("\n【示例3】发送带附件的邮件...")
    # 创建一个临时测试文件
    test_file = "Test.txt"
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write("这是一个测试附件文件。\n生成时间：{}\n".format(datetime.now()))

    with EmailSender(SENDER_EMAIL, AUTH_CODE) as sender:
        sender.send_with_attachment(
            to_email=TO_EMAIL,
            subject="测试邮件 - 带附件",
            content="这是一封带附件的测试邮件，请查收附件。",
            attachments=[test_file],
            is_html=False
        )

    # 清理临时文件
    os.remove(test_file)

    print("\n" + "=" * 50)
    print("✨ 所有测试完成！请检查你的邮箱。")
    print("=" * 50)


if __name__ == "__main__":
    demo()