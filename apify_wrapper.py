import logging
from apify_client import ApifyClient

class ApifyClientWrapper:
    """یک Wrapper برای سادگی کار با ApifyClient."""

    def __init__(self, api_token):
        """
        سازنده کلاس.

        Args:
            api_token (str): توکن API برای احراز هویت در Apify.
        """
        if not api_token:
            raise ValueError("Apify API token is required.")
        self.client = ApifyClient(api_token)

    def run_actor(self, actor_id: str, run_input: dict) -> list:
        """
        یک Actor مشخص را با ورودی داده شده اجرا کرده و منتظر نتیجه می‌ماند.

        Args:
            actor_id (str): شناسه Actor مورد نظر در Apify.
            run_input (dict): ورودی مورد نیاز برای اجرای Actor.

        Returns:
            list: لیستی از آیتم‌های موجود در دیتاست خروجی Actor.
                  در صورت بروز خطا یا عدم وجود نتیجه، لیست خالی برمی‌گرداند.
        """
        try:
            logging.info(f"Starting actor run for {actor_id}...")
            
            # ===== تغییر اصلی اینجاست =====
            # متد صحیح .call() است
            actor_run = self.client.actor(actor_id).call(run_input=run_input)
            
            # دریافت آیتم‌ها از دیتاست
            logging.info(f"Fetching dataset items for run {actor_run['id']}...")
            items = list(self.client.dataset(actor_run['defaultDatasetId']).iterate_items())
            logging.info(f"Successfully retrieved {len(items)} items.")
            return items
            
        except Exception as e:
            logging.error(f"An error occurred while running actor {actor_id}: {e}")
            return []