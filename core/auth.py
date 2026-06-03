from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait

from core.browser import robust_click, safe_switch_window
from core.captcha import input_captcha
from core.scraper import navigate_to_schedule

VPN_LOGIN_URL = "https://client.vpn.nuist.edu.cn/enlink/sso/login"


def vpn_login(driver, username: str, password: str):
    wait = WebDriverWait(driver, 30)
    driver.get(VPN_LOGIN_URL)
    robust_click(driver, wait, (By.ID, "loginTitle"))

    driver.find_element(By.ID, "account").send_keys(username)
    driver.find_element(By.ID, "loginPass").send_keys(password)
    input_captcha(driver, "verifyCode", label="VPN验证码")
    driver.find_element(By.ID, "loginSubmit").click()
    print(" VPN 登录完成")


def enter_system_portal(driver):
    wait = WebDriverWait(driver, 30)
    print(" 正在跳转并处理可能出现的通知弹窗...")
    safe_switch_window(driver)
    robust_click(driver, wait, (By.ID, "visit0"))
    print(" 系统入口点击完成")


def internal_login(driver, username: str, password: str):
    wait = WebDriverWait(driver, 30)
    safe_switch_window(driver)
    robust_click(driver, wait, (By.ID, "username"))

    driver.find_element(By.ID, "username").send_keys(username)
    driver.find_element(By.ID, "password").send_keys(password)
    input_captcha(driver, "captcha", label="内部系统验证码")
    driver.find_element(By.ID, "login_submit").click()
    print(" 内部系统认证完成")


def full_login(driver, username: str, password: str):
    vpn_login(driver, username, password)
    enter_system_portal(driver)
    internal_login(driver, username, password)


def ensure_authenticated(driver, wait, username: str, password: str):
    """尝试直接进入课表（利用已持久化的浏览器 Profile），失败则走完整登录"""
    try:
        navigate_to_schedule(driver, wait)
        print(" Session 有效，已跳过所有登录步骤")
    except Exception:
        print(" Session 无效或已过期，执行完整登录流程")
        full_login(driver, username, password)
        navigate_to_schedule(driver, wait)
