import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
from html import escape
import os
from email.header import Header

SCHEDULE_DETAIL_LABELS = ("起始时间", "结束时间", "地点")


def build_schedule_html(courses: dict, schedule_date: datetime = None) -> str:
    schedule_date = schedule_date or datetime.now()
    weekday_names = "一二三四五六日"
    title_date = schedule_date.strftime(
        f"%Y年%m月%d日 星期{weekday_names[schedule_date.weekday()]}"
    )

    th_style = (
        "padding:12px 14px;border:1px solid #1d4ed8;background:#2563eb;"
        "color:#ffffff;font-size:14px;font-weight:bold;text-align:left;"
    )
    td_style = (
        "padding:10px 14px;border:1px solid #cbd5e1;font-size:14px;"
        "color:#334155;vertical-align:top;"
    )
    name_td_style = td_style + "font-weight:bold;color:#1e293b;min-width:120px;"

    if not courses:
        body_rows = (
            f'<tr><td colspan="4" style="{td_style}text-align:center;color:#64748b;">'
            "今日无课，自主安排</td></tr>"
        )
    else:
        body_rows_list = []
        for index, (course_name, details) in enumerate(courses.items()):
            row_bg = "#f8fafc" if index % 2 == 0 else "#ffffff"
            cells = [escape(course_name)]
            for i, label in enumerate(SCHEDULE_DETAIL_LABELS):
                value = escape(details[i]) if i < len(details) else "-"
                cells.append(value)
            body_rows_list.append(
                f'<tr style="background:{row_bg};">'
                f'<td style="{name_td_style}">{cells[0]}</td>'
                f'<td style="{td_style}">{cells[1]}</td>'
                f'<td style="{td_style}">{cells[2]}</td>'
                f'<td style="{td_style}">{cells[3]}</td>'
                "</tr>"
            )
        body_rows = "\n".join(body_rows_list)

    header_cells = "".join(
        f'<th style="{th_style}">{label}</th>'
        for label in ("课程名称",) + SCHEDULE_DETAIL_LABELS
    )

    return f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin:0;padding:0;background:#f1f5f9;font-family:'Microsoft YaHei',Arial,sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f1f5f9;padding:24px 0;">
    <tr>
      <td align="center">
        <table role="presentation" width="640" cellpadding="0" cellspacing="0"
               style="max-width:640px;width:100%;background:#ffffff;border:1px solid #e2e8f0;border-radius:8px;overflow:hidden;box-shadow:0 2px 8px rgba(15,23,42,0.08);">
          <tr>
            <td style="padding:20px 24px;background:linear-gradient(135deg,#1e40af 0%,#2563eb 100%);border-bottom:3px solid #1d4ed8;">
              <div style="font-size:20px;font-weight:bold;color:#ffffff;letter-spacing:0.5px;"> 今日课表</div>
              <div style="font-size:13px;color:#bfdbfe;margin-top:6px;">{escape(title_date)}</div>
            </td>
          </tr>
          <tr>
            <td style="padding:20px 24px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0"
                     style="border-collapse:collapse;width:100%;border:1px solid #94a3b8;">
                <thead>
                  <tr>{header_cells}</tr>
                </thead>
                <tbody>
                  {body_rows}
                </tbody>
              </table>
              <p style="margin:16px 0 0;font-size:12px;color:#94a3b8;text-align:center;">
                本邮件由课表助手自动发送
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


class EmailSender:
    SMTP_SERVERS = {
        "qq.com": {"host": "smtp.qq.com", "port": 465, "ssl": True},
        "163.com": {"host": "smtp.163.com", "port": 465, "ssl": True},
        "126.com": {"host": "smtp.126.com", "port": 465, "ssl": True},
        "gmail.com": {"host": "smtp.gmail.com", "port": 465, "ssl": True},
        "outlook.com": {"host": "smtp.office365.com", "port": 587, "ssl": False},
        "hotmail.com": {"host": "smtp.office365.com", "port": 587, "ssl": False},
        "live.com": {"host": "smtp.office365.com", "port": 587, "ssl": False},
        "yahoo.com": {"host": "smtp.mail.yahoo.com", "port": 465, "ssl": True},
        "sina.com": {"host": "smtp.sina.com", "port": 465, "ssl": True},
        "sohu.com": {"host": "smtp.sohu.com", "port": 465, "ssl": True},
    }

    def __init__(self, sender_email: str, auth_code: str,
                 smtp_host: str = None, smtp_port: int = None, use_ssl: bool = True):
        self.sender_email = sender_email
        self.auth_code = auth_code
        if smtp_host is None:
            config = self._auto_detect_config(sender_email)
            self.smtp_host = config["host"]
            self.smtp_port = config["port"]
            self.use_ssl = config["ssl"]
        else:
            self.smtp_host = smtp_host
            self.smtp_port = smtp_port
            self.use_ssl = use_ssl
        self.server = None

    def _auto_detect_config(self, email: str) -> dict:
        domain = email.split("@")[-1].lower()
        if domain in self.SMTP_SERVERS:
            return self.SMTP_SERVERS[domain]
        print(f" 未识别的邮箱域名 '{domain}'，使用默认SSL配置")
        return {"host": f"smtp.{domain}", "port": 465, "ssl": True}

    def _connect(self):
        try:
            if self.use_ssl:
                ctx = ssl.create_default_context()
                self.server = smtplib.SMTP_SSL(self.smtp_host, self.smtp_port, context=ctx, timeout=10)
            else:
                self.server = smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=10)
                self.server.starttls()
            self.server.login(self.sender_email, self.auth_code)
            print(f" 成功连接到 {self.smtp_host}")
            return True
        except Exception as e:
            print(f" 连接失败: {e}")
            return False

    def send_html(self, to_email: str, subject: str, html_content: str, cc: list = None) -> bool:
        msg = MIMEMultipart("alternative")
        msg["From"] = self.sender_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg["Date"] = datetime.now().strftime("%a, %d %b %Y %H:%M:%S %z")
        msg.attach(MIMEText("您的邮箱不支持HTML显示，请使用支持HTML的邮箱客户端。", "plain", "utf-8"))
        msg.attach(MIMEText(html_content, "html", "utf-8"))
        to_addrs = [to_email] + (cc if cc else [])
        return self._send(msg, to_addrs)

    def send_text(self, to_email: str, subject: str, content: str, cc: list = None) -> bool:
        msg = MIMEText(content, "plain", "utf-8")
        msg["From"] = self.sender_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg["Date"] = datetime.now().strftime("%a, %d %b %Y %H:%M:%S %z")
        to_addrs = [to_email] + (cc if cc else [])
        return self._send(msg, to_addrs)

    def send_with_attachment(self, to_email: str, subject: str, content: str,
                             attachments: list, is_html: bool = False, cc: list = None) -> bool:
        msg = MIMEMultipart()
        msg["From"] = self.sender_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg["Date"] = datetime.now().strftime("%a, %d %b %Y %H:%M:%S %z")
        to_addrs = [to_email] + (cc if cc else [])
        content_type = "html" if is_html else "plain"
        msg.attach(MIMEText(content, content_type, "utf-8"))
        for file_path in attachments:
            if not os.path.exists(file_path):
                print(f" 附件不存在: {file_path}")
                continue
            try:
                with open(file_path, "rb") as f:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(f.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f'attachment; filename="{Header(os.path.basename(file_path), "utf-8").encode()}"',
                )
                msg.attach(part)
                print(f" 已添加附件: {os.path.basename(file_path)}")
            except Exception as e:
                print(f" 添加附件失败 {file_path}: {e}")
        return self._send(msg, to_addrs)

    def _send(self, msg, to_addrs: list) -> bool:
        if not self.server and not self._connect():
            return False
        try:
            self.server.sendmail(self.sender_email, to_addrs, msg.as_string())
            print(f" 邮件发送成功！收件人: {', '.join(to_addrs)}")
            return True
        except Exception as e:
            print(f" 发送失败: {e}")
            return False

    def close(self):
        if self.server:
            self.server.quit()
            print(" 连接已关闭")

    def __enter__(self):
        self._connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
        return False
