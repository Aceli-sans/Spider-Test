import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from core.browser import safe_switch_window, switch_to_template_frame

COURSE_FIELDS_PER_ROW = 5
COURSE_DETAIL_OFFSET = 2
COURSE_DETAIL_COUNT = 3
SCHEDULE_LOAD_TIMEOUT = 90


def wait_for_schedule_panel(driver, wait):
    """
    等待课表面板加载完成。
    页面框架先渲染，课程数据通过 AJAX 异步加载，
    因此需要轮询等待文本内容稳定后才返回。
    """
    panel = wait.until(EC.presence_of_element_located((By.CLASS_NAME, "rightPanel")))

    last_text = ""
    stable_count = 0
    deadline = time.time() + SCHEDULE_LOAD_TIMEOUT

    while time.time() < deadline:
        current_text = panel.text.strip()
        if current_text and current_text == last_text and len(current_text) > 20:
            stable_count += 1
            if stable_count >= 2:
                return panel
        else:
            stable_count = 0
        last_text = current_text
        time.sleep(2)

    if panel.text.strip():
        print(" 课表加载超时，使用已有数据")
        return panel
    raise TimeoutError("课表面板内容在限定时间内未加载")


def navigate_to_schedule(driver, wait):
    wait.until(lambda d: len(d.window_handles) > 0)
    driver.switch_to.window(driver.window_handles[-1])
    print(f" 窗口已锁定: {driver.title}")

    wait.until(EC.frame_to_be_available_and_switch_to_it((By.ID, "template-container")))
    print(" 已成功切入 iframe")

    img_xpath = "//*[@id='template_home']/div/div[1]/div[2]/div[1]/div/div[1]/div[2]/img"
    target_img = wait.until(EC.element_to_be_clickable((By.XPATH, img_xpath)))
    driver.execute_script("arguments[0].click();", target_img)
    print(" 进入课程列表")

    safe_switch_window(driver)
    switch_to_template_frame(driver, wait)


def parse_schedule(panel) -> dict:
    text = panel.text.strip()
    lines = text.split("\n")
    course_dict = {}

    if len(lines) <= 2:
        print("今日无课，自主安排")
        return course_dict

    data_rows = lines[2:]
    for i in range(0, len(data_rows), COURSE_FIELDS_PER_ROW):
        chunk = data_rows[i : i + COURSE_FIELDS_PER_ROW]
        if len(chunk) < COURSE_FIELDS_PER_ROW:
            print(f" 跳过不完整课表行 ({len(chunk)}/{COURSE_FIELDS_PER_ROW} 列): {chunk}")
            continue
        course_name = chunk[0]
        details = chunk[COURSE_DETAIL_OFFSET : COURSE_DETAIL_OFFSET + COURSE_DETAIL_COUNT]
        course_dict[course_name] = details

    return course_dict
