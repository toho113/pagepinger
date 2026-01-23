from django.conf import settings
from monitor.models import Query
from ._base_checker import BaseCheckerCommand
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, WebDriverException

class Command(BaseCheckerCommand):
    help = 'Checks all active queries for regex matches using Selenium.'

    def get_queries(self):
        return Query.objects.filter(is_active=True, use_selenium=True)

    def fetch_content(self, query):
        from monitor.management.commands._base_checker import logger
        logger.info('  -> Using Selenium for dynamic content loading.')
        driver = None
        try:
            chrome_options = Options()
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--disable-dev-shm-usage")
            driver = webdriver.Remote(
                command_executor=settings.SELENIUM_URL,
                options=chrome_options
            )
            driver.get(query.url)

            try:
                logger.debug("  -> Waiting for dynamic content to load...")
                wait = WebDriverWait(driver, 10)
                class_name = getattr(query, 'dynamic_content_class', None) or "status-link"
                wait.until(EC.presence_of_element_located((By.CLASS_NAME, class_name)))
                logger.debug(f"  -> Dynamic content identified using class '{class_name}'.")
            except TimeoutException:
                logger.warning("  -> Timed out waiting for dynamic content. Page might not be fully loaded.")

            content = driver.page_source
            return content
        except WebDriverException as e:
            logger.error(f'  -> Error fetching with Selenium: {e}')
            return None
        finally:
            if driver:
                driver.quit()
