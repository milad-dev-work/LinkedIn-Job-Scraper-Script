import os
import argparse
import logging
from dotenv import load_dotenv

# ایمپورت کردن ماژول‌های کمکی
from helpers.linkedin_url_builder import build_linkedin_url
from helpers.apify_client import ApifyClientWrapper
from helpers.google_sheets_client import GoogleSheetsClient
from helpers.data_processor import process_contact_data

# تنظیمات اولیه لاگ‌گیری برای نمایش بهتر خروجی
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
    """
    نقطه شروع و تابع اصلی اجرای اسکریپت.
    """
    # بارگذاری متغیرهای محیطی از فایل .env
    load_dotenv()

    # دریافت توکن‌های API و شناسه‌ها از متغیرهای محیطی
    apify_api_token = os.getenv("APIFY_API_TOKEN")
    google_sheet_id = os.getenv("GOOGLE_SHEET_ID")
    google_service_account_path = os.getenv("GOOGLE_SERVICE_ACCOUNT_PATH")

    # بررسی وجود متغیرهای ضروری
    if not all([apify_api_token, google_sheet_id, google_service_account_path]):
        logging.error("لطفاً متغیرهای محیطی را در فایل .env تنظیم کنید: APIFY_API_TOKEN, GOOGLE_SHEET_ID, GOOGLE_SERVICE_ACCOUNT_PATH")
        return

    # تنظیم پارسر آرگومان‌های خط فرمان برای گرفتن ورودی از کاربر
    parser = argparse.ArgumentParser(description="اسکریپت استخراج اطلاعات مشاغل از لینکدین و ذخیره در Google Sheets")
    parser.add_argument("--keyword", type=str, required=True, help="کلمه کلیدی برای جستجوی شغل (مثال: Django Developer)")
    parser.add_argument("--location", type=str, required=True, help="موقعیت مکانی (مثال: United States)")
    parser.add_argument("--job-type", type=str, help="نوع شغل (Full-time, Part-time, Contract, etc.)")
    parser.add_argument("--exp-level", type=str, help="سطح تجربه (Internship, Entry level, etc.)")
    parser.add_argument("--work-type", type=str, help="نوع همکاری (On-site, Remote, Hybrid)")
    # ===== آرگومان جدید برای فیلتر زمان =====
    parser.add_argument("--time-posted", type=str, help="بازه زمانی ارسال (Past 24 hours, Past week, Past month)")
    parser.add_argument("--sort-by", type=str, default="DD", help="نحوه مرتب‌سازی (DD=جدیدترین, R=مرتبط‌ترین)")
    parser.add_argument("--count", type=int, default=100, help="حداکثر تعداد مشاغل برای استخراج")

    args = parser.parse_args()

    # ۱. ساخت URL جستجوی لینکدین
    logging.info("در حال ساخت URL جستجوی لینکدین...")
    linkedin_search_url = build_linkedin_url(
        keyword=args.keyword,
        location_name=args.location,
        job_type=args.job_type,
        experience_level=args.exp_level,
        work_type=args.work_type,
        time_posted=args.time_posted, # پاس دادن آرگومان جدید
        sort_by=args.sort_by
    )
    logging.info(f"URL ساخته شده: {linkedin_search_url}")

    # ... بقیه کد بدون تغییر باقی می‌ماند ...
    
    # ۲. اجرای Apify Actor برای استخراج مشاغل
    apify_client = ApifyClientWrapper(apify_api_token)
    
    linkedin_actor_id = "hKByXkMQaC5Qt9UMN" # ID مربوط به Linkedin Jobs Scraper
    linkedin_run_input = {
        "urls": [linkedin_search_url],
        "scrapeCompany": True,
        "count": args.count
    }
    
    logging.info(f"در حال اجرای Apify Actor ({linkedin_actor_id}) برای استخراج مشاغل...")
    job_items = apify_client.run_actor(linkedin_actor_id, linkedin_run_input)
    
    if not job_items:
        logging.warning("هیچ شغلی برای پردازش یافت نشد.")
        return
        
    logging.info(f"تعداد {len(job_items)} شغل با موفقیت استخراج شد.")

    # ۳. اتصال به Google Sheets
    try:
        sheets_client = GoogleSheetsClient(google_service_account_path, google_sheet_id)
        worksheet = sheets_client.get_worksheet("Sheet1")
        # ستونی که لینک شغل در آن ذخیره می‌شود (بر اساس فایل JSON، ستون یازدهم است)
        # ایندکس در gspread از ۱ شروع می‌شود.
        LINK_COLUMN_INDEX = 11 
        existing_links = sheets_client.get_column_values(worksheet, LINK_COLUMN_INDEX)
        logging.info(f"تعداد {len(existing_links)} لینک شغل از Google Sheets خوانده شد.")
    except Exception as e:
        logging.error(f"خطا در اتصال به Google Sheets: {e}")
        return

    # ۴. پردازش هر شغل و ذخیره در شیت
    for job in job_items:
        job_link = job.get('link')
        job_title = job.get('title')

        if not job_link:
            logging.warning(f"شغل '{job_title}' لینک ندارد و نادیده گرفته می‌شود.")
            continue

        logging.info(f"در حال پردازش شغل: {job_title}")

        # اگر لینک شغل قبلاً در شیت وجود داشت، از آن عبور کن
        if job_link in existing_links:
            logging.info(f"شغل '{job_title}' قبلاً در شیت موجود است. رد می‌شود.")
            continue
            
        company_website = job.get('companyWebsite')
        contact_info = {}

        # ۵. استخراج اطلاعات تماس در صورت وجود وب‌سایت
        if company_website:
            logging.info(f"در حال استخراج اطلاعات تماس از وب‌سایت: {company_website}")
            contact_scraper_actor_id = "2RxbxbuelHKumjdS6" # ID مربوط به Contact Info Scraper
            contact_run_input = {
                "startUrls": [{"url": company_website, "method": "GET"}],
                "maxDepth": 2,
                "maxRequests": 5,
                "sameDomain": True,
                "considerChildFrames": True,
            }
            
            contact_results = apify_client.run_actor(contact_scraper_actor_id, contact_run_input)
            
            # ۶. پردازش اطلاعات تماس
            if contact_results:
                contact_info = process_contact_data(contact_results, job)
                logging.info(f"اطلاعات تماس برای '{job.get('companyName')}' پردازش شد.")
            else:
                logging.warning(f"اطلاعات تماسی برای وب‌سایت {company_website} یافت نشد.")

        # ۷. آماده‌سازی و افزودن ردیف جدید به Google Sheets
        new_row = [
            job.get('employmentType', ''),
            job.get('companyName', ''),
            job.get('companyAddress', {}).get('addressCountry', ''),
            job.get('companyWebsite', ''),
            job.get('postedAt', ''),
            contact_info.get('phones', ''),
            contact_info.get('emails', ''),
            job.get('title', ''),
            contact_info.get('linkedin', ''),
            job.get('link', ''),
            str(job.get('companyAddress', '')),
            # ستون مربوط به "email sent" خالی می‌ماند
        ]

        try:
            sheets_client.append_row(worksheet, new_row)
            logging.info(f"شغل '{job_title}' با موفقیت به Google Sheets اضافه شد.")
            # لینک جدید را به لیست محلی اضافه کن تا از پردازش مجدد در همین اجرا جلوگیری شود
            existing_links.add(job_link)
        except Exception as e:
            logging.error(f"خطا در افزودن ردیف به Google Sheets برای شغل '{job_title}': {e}")

    logging.info("پردازش تمام شد.")

if __name__ == "__main__":
    main()