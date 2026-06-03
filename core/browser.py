import subprocess
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from core.config import get_profile_dir


def _kill_edge_processes():
    try:
        subprocess.run(
            ["taskkill", "/F", "/IM", "msedge.exe"],
            capture_output=True,
            timeout=10,
        )
        time.sleep(2)
    except Exception:
        pass


def init_driver(persist_session: bool = True):
    if persist_session:
        print(" 正在关闭已有的 Edge 进程以避免 Profile 冲突...")
        _kill_edge_processes()
    option = webdriver.EdgeOptions()
    if persist_session:
        profile_dir = str(get_profile_dir())
        option.add_argument(f"--user-data-dir={profile_dir}")
    option.add_experimental_option("detach", True)
    option.add_experimental_option("excludeSwitches", ["enable-automation"])
    option.add_experimental_option("useAutomationExtension", False)
    prefs = {
        "profile.default_content_setting_values.notifications": 2,
        "profile.default_content_setting_values.protocol_handlers": 2,
        "credentials_enable_service": False,
    }
    option.add_experimental_option("prefs", prefs)
    return webdriver.Edge(options=option)


def robust_click(driver, wait, locator):
    _clean_annoying_dialog(driver)
    element = wait.until(EC.presence_of_element_located(locator))
    driver.execute_script("arguments[0].click();", element)


def safe_switch_window(driver):
    time.sleep(2)
    if len(driver.window_handles) > 0:
        driver.switch_to.window(driver.window_handles[-1])


def switch_to_template_frame(driver, wait):
    driver.switch_to.default_content()
    wait.until(EC.frame_to_be_available_and_switch_to_it((By.ID, "template-container")))


def _clean_annoying_dialog(driver):
    try:
        for btn_id in ("allow-button", "just-once-button", "close-button"):
            btns = driver.find_elements(By.ID, btn_id)
            if btns:
                driver.execute_script("arguments[0].click();", btns[0])
                print(f" 已清理弹窗按钮: {btn_id}")
                time.sleep(1)
                break
        safe_switch_window(driver)
    except Exception:
        pass
