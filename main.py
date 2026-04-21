from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

load_dotenv()
# ==============================
# CONFIG (SECURE)
# ==============================
EMAIL = os.getenv("EMAIL")
PASSWORD = os.getenv("APP_PASSWORD")

# ==============================
# SELENIUM SETUP
# ==============================
driver = webdriver.Chrome()

# ✅ Direct URL (NO SEARCH BOX)
driver.get("https://www.naukri.com/data-analyst-python-jobs")
driver.maximize_window()

wait = WebDriverWait(driver, 10)

# ==============================
# WAIT FOR JOBS
# ==============================
jobs = wait.until(
    EC.presence_of_all_elements_located(
        (By.XPATH, "//div[contains(@class,'srp-jobtuple-wrapper')]")
    )
)

print(f"Total jobs found: {len(jobs)}")

# ==============================
# EXTRACT DATA
# ==============================
job_list = []

for job in jobs:
    try:
        title = job.find_element(By.XPATH, ".//a[contains(@class,'title')]").text
    except:
        title = "N/A"

    try:
        company = job.find_element(By.XPATH, ".//a[contains(@class,'comp-name')]").text
    except:
        company = "N/A"

    try:
        location = job.find_element(By.XPATH, ".//span[contains(@class,'locWdth')]").text
    except:
        location = "N/A"

    job_list.append({
        "Title": title,
        "Company": company,
        "Location": location
    })

# ==============================
# CLEAN DATA
# ==============================
df = pd.DataFrame(job_list)
df.drop_duplicates(inplace=True)
df = df[df["Title"] != "N/A"]

# ==============================
# SAVE CSV
# ==============================
df.to_csv("jobs.csv", index=False)
print("Data saved to jobs.csv")

# ==============================
# EMAIL NOTIFICATION
# ==============================
try:
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(EMAIL, PASSWORD)

    # Create message
    msg = MIMEMultipart()
    msg["From"] = EMAIL
    msg["To"] = EMAIL
    msg["Subject"] = "Job Alert"

    # Email body
    body = f"Found {len(df)} Data Analyst jobs. See attached file."
    msg.attach(MIMEText(body, "plain"))

    # Attach CSV file
    filename = "jobs.csv"
    with open(filename, "rb") as attachment:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(attachment.read())

    encoders.encode_base64(part)
    part.add_header(
        "Content-Disposition",
        f"attachment; filename={filename}",
    )

    msg.attach(part)

    # Send email
    server.send_message(msg)
    server.quit()

    print("Email with attachment sent successfully")

except Exception as e:
    print("Email failed:", e)

# ==============================
# HOLD BROWSER
# ==============================
input("Press Enter to close browser...")
driver.quit()