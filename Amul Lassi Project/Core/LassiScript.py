import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import json, time

# ------------------ EMAIL CONFIGURATION ------------------ #
EMAIL_SENDER = "pradeep.ej0080@tpoly.in"
EMAIL_PASSWORD = "sdlf wghg dtjs sqlc"
EMAIL_RECEIVER = "pradeepbhandari0508@gmail.com"

def send_email(subject, body):
    msg = MIMEMultipart()
    msg["From"] = EMAIL_SENDER
    msg["To"] = EMAIL_RECEIVER
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.send_message(msg)
        print("Email sent successfully.")
    except Exception as e:
        print("Failed to send email:", e)

# ------------------ PINCODE SETUP ------------------ #
with open("Resources\\pincodes.json") as f:
    pincodes_data = json.load(f)
    pincode = pincodes_data["pincodes"][0]

# ------------------ SELENIUM SETUP ------------------ #
options = Options()
options.add_argument("--start-maximized")
options.add_experimental_option("detach", True)
driver = webdriver.Chrome(options=options)
wait = WebDriverWait(driver, 20)

driver.get("https://shop.amul.com/en/product/amul-high-protein-rose-lassi-200-ml-or-pack-of-30")

# Type pincode
search_input = wait.until(EC.element_to_be_clickable((By.ID, "search")))
search_input.clear()
search_input.send_keys(pincode)
print(f"Typed pincode: {pincode}")
time.sleep(2)

# Click on pincode using JavaScript
js_click_script = f"""
const elems = document.querySelectorAll('a[role="button"] p');
for (let el of elems) {{
    if (el.textContent.trim() === '{pincode}') {{
        el.click();
        break;
    }}
}}
"""
driver.execute_script(js_click_script)
print("Clicked pincode using JavaScript")

# Wait for product section refresh
time.sleep(3)

# Polling loop: check every 10 minutes
while True:
    try:
        # Check for 'Sold Out' message
        sold_out_present = False
        try:
            sold_out_element = driver.find_element(By.CSS_SELECTOR, "div.alert.alert-danger.mt-3")
            sold_out_present = True
            print("Product is SOLD OUT.")
        except:
            print("Sold Out message NOT found.")
        # Check if Add to Cart button exists
        add_to_cart_btn = driver.find_element(By.XPATH, "//a[contains(@class, 'add-to-cart') and text()='Add to Cart']")
        
        is_disabled_class = "disabled" in add_to_cart_btn.get_attribute("class")
        is_disabled_attr = add_to_cart_btn.get_attribute("disabled") is not None
        
        if not sold_out_present or (not is_disabled_class and not is_disabled_attr and add_to_cart_btn.is_enabled()):
            print("Either not sold out or Add to Cart is enabled. Sending email...")
            
            driver.execute_script("arguments[0].click();", add_to_cart_btn)

            send_email(
                subject="Amul Lassi - Now Available!",
                body=f"Bhai Rose Lassi aa gayi: {pincode}."
            )
            break

        else:
            print("Product unavailable. Checking again in 10 minutes...")

    except Exception as e:
        print("Encountered an error. Retrying in 10 minutes...", e)

    time.sleep(60)



