اسکریپت پایتون برای استخراج اطلاعات مشاغل از لینکدین
این پروژه یک اسکریپت پایتون است که گردش کار تعریف شده در یک فایل n8n JSON را برای استخراج خودکار اطلاعات مشاغل از لینکدین، یافتن اطلاعات تماس شرکت‌ها و ذخیره نتایج در Google Sheets پیاده‌سازی می‌کند.

پیش‌نیازها
برای اجرای این اسکریپت، به موارد زیر نیاز دارید:

Python 3.8 یا بالاتر

حساب کاربری Apify: برای اجرای Actorهای استخراج داده.

حساب کاربری Google Cloud: برای دسترسی به Google Sheets API.

یک Google Sheet خالی: برای ذخیره نتایج.

مراحل راه‌اندازی
۱. نصب کتابخانه‌های پایتون
ابتدا وابستگی‌های پروژه را با استفاده از pip نصب کنید. دستور زیر را در ترمینال خود اجرا کنید:

pip install python-dotenv apify-client gspread google-auth-oauthlib google-auth-httplib2

۲. تنظیم متغیرهای محیطی
یک فایل با نام .env در ریشه پروژه خود ایجاد کرده و اطلاعات زیر را در آن قرار دهید:

# توکن API خود را از تنظیمات حساب Apify دریافت کنید
APIFY_API_TOKEN="your_apify_api_token_here"

# شناسه Google Sheet خود را از URL آن کپی کنید
# مثال: [https://docs.google.com/spreadsheets/d/THIS_IS_THE_ID/edit](https://docs.google.com/spreadsheets/d/THIS_IS_THE_ID/edit)
GOOGLE_SHEET_ID="your_google_sheet_id_here"

# مسیر فایل JSON کلید حساب سرویس Google Cloud
GOOGLE_SERVICE_ACCOUNT_PATH="./path/to/your/service-account-credentials.json"

۳. راه‌اندازی دسترسی Google Sheets API
برای اینکه اسکریپت بتواند به شیت شما دسترسی داشته باشد، مراحل زیر را دنبال کنید:

به کنسول Google Cloud بروید و یک پروژه جدید ایجاد کنید (یا از یک پروژه موجود استفاده کنید).

Google Sheets API و Google Drive API را برای پروژه خود فعال کنید.

به بخش Credentials بروید و یک Service Account جدید بسازید.

برای این حساب سرویس، یک کلید (Key) از نوع JSON ایجاد و دانلود کنید. فایل دانلود شده را در پروژه خود قرار دهید و مسیر آن را در فایل .env (مقدار GOOGLE_SERVICE_ACCOUNT_PATH) وارد کنید.

ایمیل حساب سرویس را کپی کنید (چیزی شبیه به ...-compute@developer.gserviceaccount.com).

به Google Sheet خود بروید، روی دکمه Share کلیک کرده و این ایمیل را با دسترسی Editor اضافه کنید.

نحوه اجرای اسکریپت
اسکریپت از طریق خط فرمان اجرا می‌شود و آرگومان‌هایی را برای جستجو دریافت می‌کند.

مثال اجرای پایه:

python main.py --keyword "Software Engineer" --location "Germany"

مثال با پارامترهای بیشتر:

python main.py \
    --keyword "Data Scientist" \
    --location "Netherlands" \
    --exp-level "Mid-Senior" \
    --work-type "Remote" \
    --count 50

آرگومان‌های قابل استفاده:
--keyword (اجباری): کلمه کلیدی شغل.

--location (اجباری): موقعیت مکانی.

--job-type: نوع شغل (مانند Full-time, Contract).

--exp-level: سطح تجربه (مانند Entry level, Associate).

--work-type: نوع همکاری (مانند On-site, Remote, Hybrid).

--sort-by: نحوه مرتب‌سازی (DD برای جدیدترین، R برای مرتبط‌ترین). پیش‌فرض DD است.

--count: تعداد مشاغل برای استخراج. پیش‌فرض 100 است.

پس از اجرا، اسکریپت شروع به کار کرده و خروجی مراحل مختلف را در کنسول نمایش می‌دهد و نتایج نهایی را در شیت شما ذخیره می‌کند.