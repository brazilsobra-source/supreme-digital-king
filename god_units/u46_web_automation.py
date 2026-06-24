from selenium import webdriver
from selenium.webdriver.chrome.options import Options

async def open_page(url: str, action: str = "title"):
    opts = Options()
    opts.add_argument("--headless")

    driver = webdriver.Chrome(options=opts)
    try:
        driver.get(url)
        result = {"title": driver.title, "url": url}
        if action == "screenshot":
            result["screenshot"] = driver.get_screenshot_as_base64()
        return result
    finally:
        driver.quit()
