from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import pandas as pd
import preprocessing

# Customizable delay before starting scrolling in seconds (adjust as needed)
SCROLL_DELAY = 3

def user_like_scroll(driver):
    """Scrolls down the page by a specified amount, simulating user interaction."""
    for _ in range(15):  # Scroll multiple times to ensure visibility
        driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.PAGE_DOWN)
        time.sleep(SCROLL_DELAY)

def extract_comments(video_url):
    # Configure Chrome options to run in headless mode
    chrome_options = Options()
    chrome_options.add_argument("--headless")  # Run Chrome in headless mode
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920x1080")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-software-rasterizer")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    # Initialize the WebDriver with Chrome options
    service = Service(executable_path="chromedriver.exe")
    driver = webdriver.Chrome(service=service, options=chrome_options)

    # Open the webpage
    driver.get(video_url)

    time.sleep(6)

    for _ in range(20):
        driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ARROW_DOWN)

    # Initial wait for comments to load (adjust timeout if needed)
    try:
        WebDriverWait(driver, 5).until(
            EC.presence_of_element_located(
                (By.XPATH, "//span[contains(@class, 'style-scope ytd-comment-view-model') and contains(text(), '@')]")
            )
        )
    except (TimeoutException, NoSuchElementException):
        print("Error: Comments not found within timeout.")
        driver.quit()
        return pd.DataFrame()

    commentAuthor_list = []
    commentContent_list = []
    previous_comments = []

    # Introduce a delay before starting scrolling
    time.sleep(SCROLL_DELAY)

    while True:
        # Collect comments
        commentAuthors = driver.find_elements(By.XPATH, "//span[contains(@class, 'style-scope ytd-comment-view-model') and contains(text(), '@')]")
        commentsAuthor_text = [commentAuthor.text.strip() for commentAuthor in commentAuthors]

        commentContents = driver.find_elements(By.XPATH, "//*[@id='content-text']/span")
        commentContent_text = [commentContent.text.strip() for commentContent in commentContents]

        # Check if new comments were found
        if len(previous_comments) == len(commentsAuthor_text):
            print("No new comments detected. Scrolling may have reached the end.")
            break

        # Update text list and previous comments
        commentAuthor_list.extend(commentsAuthor_text)
        commentContent_list.extend(commentContent_text)

        # Check if we have reached 500 comments
        if len(commentAuthor_list) >= 500:
            print("Reached 500 comments.")
            break

        previous_comments = commentsAuthor_text.copy()

        # Perform user-like scrolling
        user_like_scroll(driver)

    # Print the list of comments
    df = pd.DataFrame({'Commenter': commentAuthor_list, 'commentText': commentContent_list})
    df = df.drop_duplicates()
    df.drop(0, axis=0, inplace=True)
    df['Sentiment'] = df['commentText'].apply(lambda text: preprocessing.prediction(text))
    total_count = df['Sentiment'].count()
    mood_percent = (df['Sentiment'].value_counts(normalize=True) * 100).to_dict
    driver.quit()
    print(df)
    return df
