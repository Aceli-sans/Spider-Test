import sys
import traceback

from selenium.webdriver.support.wait import WebDriverWait

from core import (
    load_login_info,
    init_driver,
    ensure_authenticated,
    wait_for_schedule_panel,
    parse_schedule,
    EmailSender,
    build_schedule_html,
)


def main():
    cfg = load_login_info()
    driver = init_driver(persist_session=True)
    wait = WebDriverWait(driver, 30)

    try:
        ensure_authenticated(driver, wait, cfg["username"], cfg["password"])

        schedule_panel = wait_for_schedule_panel(driver, wait)

        print("今日课表：")
        courses = parse_schedule(schedule_panel)

        if courses:
            for name, info in courses.items():
                print(f"  {name}: {', '.join(info)}")
        else:
            print("  （今日无课）")

        html_body = build_schedule_html(courses)
        with EmailSender(cfg["sender_email"], cfg["auth_code"]) as sender:
            if not sender.send_html(
                to_email=cfg["to_email"],
                subject="今日课表",
                html_content=html_body,
            ):
                print(" 课表邮件发送失败")
                sys.exit(1)

    except Exception as e:
        print(f" 运行异常: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
