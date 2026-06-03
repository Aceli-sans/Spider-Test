import datetime
import time
from lxml import etree
from selenium.common import NoSuchElementException

from selenium.webdriver.support import expected_conditions as EC

from selenium import webdriver
from selenium.webdriver.common.by import By
import pandas as pd
from selenium.webdriver.support.wait import WebDriverWait

LoginList=[]
#得到登录信息
with open("src2/login_info", encoding='utf-8') as f:
    for line in f:
        LoginList.append(line.strip())

option = webdriver.EdgeOptions()
option.add_experimental_option("detach", True)
    # 2. 启动 Edge 驱动
driver = webdriver.Edge(options=option)
url="https://client.vpn.nuist.edu.cn/enlink/sso/login"
driver.get(url)
time.sleep(2)
try:
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "loginTitle"))
    )
    driver.find_element(By.ID, 'loginTitle').click()
    #输入账户名称
    input_account = driver.find_element(By.ID, 'account')
    input_account.send_keys(LoginList[0])
    #输入登录密码
    input_loginPass = driver.find_element(By.ID, 'loginPass')
    input_loginPass.send_keys(LoginList[1])
    #手动输入验证码
    input_verifyCode = driver.find_element(By.ID, 'verifyCode')
    CheckPass=input("请手动输入验证码:")
    input_verifyCode.send_keys(CheckPass)

    driver.find_element(By.ID, 'loginSubmit').click()
except NoSuchElementException:
    print("not found element,无法进入统一身份认证系统")
#进入系统后
driver.switch_to.window(driver.window_handles[-1])
time.sleep(2)
try:
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "visit0"))
    )
    driver.find_element(By.ID, 'visit0').click()
    #print(driver.window_handles)
    driver.switch_to.window(driver.window_handles[-1])

    time.sleep(2)
    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.ID, "username"))
    )
    # 输入账户名称
    input_account = driver.find_element(By.ID, 'username')
    input_account.send_keys(LoginList[0])
    # 输入登录密码
    input_loginPass = driver.find_element(By.ID, 'password')
    input_loginPass.send_keys(LoginList[1])
    #手动输入验证码
    input_verifyCode = driver.find_element(By.ID, 'captcha')
    CheckPass = input("请手动输入验证码:")
    input_verifyCode.send_keys(CheckPass)

    driver.find_element(By.ID, 'login_submit').click()

    driver.switch_to.window(driver.window_handles[-1])
except NoSuchElementException:
    print("not found element")
time.sleep(5)
#rightPanel__lists
try:
    wait = WebDriverWait(driver, 10)
    iframe = wait.until(EC.presence_of_element_located((By.ID, "template-container")))

    # 切换进去
    driver.switch_to.frame(iframe)

    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.XPATH, "//*[@id='template_home']/div/div[1]/div[2]/div[1]/div/div[1]/div[2]/img"))
    )
    driver.find_element(By.XPATH, "//*[@id='template_home']/div/div[1]/div[2]/div[1]/div/div[1]/div[2]/img").click()
    # print(driver.window_handles)
    driver.switch_to.window(driver.window_handles[-1])
    time.sleep(2)
except NoSuchElementException:
    print("not found element")

#对今日课程表进行爬取
time.sleep(5)
wait = WebDriverWait(driver, 10)
iframe = wait.until(EC.presence_of_element_located((By.ID, "template-container")))
# 切换进去
driver.switch_to.frame(iframe)

WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CLASS_NAME,"rightPanel"))
    )
today_s=driver.find_element(By.CLASS_NAME,"rightPanel")

today_data=today_s.text.strip()
#print(content)

# for page in range(1, 11):  # 假设抓取前10页
#     print(f"正在处理第 {page} 页...")
#
#     # --- 关键：显式等待 ---
#     # 确保这一页的数据标签已经加载出来了，再进行快照
#     WebDriverWait(driver, 10).until(
#         EC.presence_of_element_located((By.CLASS_NAME, "main"))
#     )
#     time.sleep(5)
#     # --- 降维打击：获取快照 ---
#     current_html = driver.page_source
#
#     print(current_html)
#     parse_current_page(current_html)
#
#     # --- 翻页动作 ---
#     try:
#         next_btn = driver.find_element(By.LINK_TEXT, ">")
#         next_btn.click()
#         # 稍微给浏览器一点喘息时间，等待 DOM 刷新开始
#         time.sleep(1)
#     except Exception as e:
#         print("没有下一页了或发生错误")
#         break

# column_name = ['序号', '代码','股吧','资金流','数据', '名称', '最新价', '涨跌幅', '涨跌额', '成交量(手)', '成交额', '振幅', '最高', '最低', '今开', '昨收', '量比', '换手率', '市盈率(动态)', '市净率'] # 17个
#
# data_txt= driver.find_element(By.CLASS_NAME, 'quotetable')
# txt=data_txt.find_element(By.TAG_NAME, 'tbody')
# txt_item=txt.find_elements(By.TAG_NAME, 'tr')
# for txt in txt_item:
#     data_txt=txt.find_elements(By.TAG_NAME, 'td')
#     for i in data_txt:
#         print(i.text,end=" ")
#     print()
# data_table = []
#
# for row in rows:
#     tds = row.find_elements(By.TAG_NAME, "td")
#
#     if len(tds) == len(column_name):  # 保险检查
#         row_data = [td.text for td in tds]
#         data_table.append(row_data)
#
# df = pd.DataFrame(data_table, columns=column_name)
# print(df)