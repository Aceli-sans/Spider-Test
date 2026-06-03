import io
from selenium.webdriver.common.by import By


def _find_captcha_img(driver, captcha_input_id):
    candidates = [
        f"{captcha_input_id}Img",
        f"{captcha_input_id}_img",
        "captchaImg",
        "captcha_img",
        "verifyCodeImg",
        "verifyCode_image",
    ]
    for img_id in candidates:
        imgs = driver.find_elements(By.ID, img_id)
        if imgs:
            return imgs[0]
    try:
        input_elem = driver.find_element(By.ID, captcha_input_id)
        parent = input_elem.find_element(By.XPATH, "..")
        return parent.find_element(By.TAG_NAME, "img")
    except Exception:
        pass
    return None


def input_captcha(driver, captcha_input_id, label="验证码"):
    code = input(f" 请输入{label} ({captcha_input_id}): ")
    driver.find_element(By.ID, captcha_input_id).send_keys(code)
    return code


def input_captcha_gui(driver, captcha_input_id, label="验证码"):
    import tkinter as tk
    from PIL import Image, ImageTk

    img_elem = _find_captcha_img(driver, captcha_input_id)
    root = tk.Tk()
    root.title(f"输入{label}")
    root.resizable(False, False)
    if img_elem:
        try:
            img_data = img_elem.screenshot_as_png
            pil_img = Image.open(io.BytesIO(img_data))
            tk_img = ImageTk.PhotoImage(pil_img)
            tk.Label(root, image=tk_img).pack(padx=10, pady=(10, 5))
            root.tk_img = tk_img
        except Exception:
            tk.Label(root, text=f"请输入{label}").pack(padx=10, pady=(10, 5))

    var = tk.StringVar()
    entry = tk.Entry(root, textvariable=var, width=12, font=("Arial", 14))
    entry.pack(padx=10, pady=(0, 5))
    entry.focus_set()

    def _submit():
        root.quit()
        root.destroy()

    tk.Button(root, text="确认", command=_submit, width=10).pack(pady=(0, 10))
    root.bind("<Return>", lambda e: _submit())
    root.mainloop()
    code = var.get()
    if code:
        driver.find_element(By.ID, captcha_input_id).send_keys(code)
    return code
