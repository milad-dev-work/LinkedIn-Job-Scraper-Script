from urllib.parse import urlencode

def build_linkedin_url(keyword: str, location_name: str, job_type: str = None, 
                       experience_level: str = None, work_type: str = None, sort_by: str = "DD") -> str:
    """
    یک URL معتبر برای جستجوی مشاغل در لینکدین با پارامترهای مشخص می‌سازد.

    Args:
        keyword (str): کلمه کلیدی شغل.
        location_name (str): نام موقعیت مکانی.
        job_type (str, optional): نوع شغل.
        experience_level (str, optional): سطح تجربه.
        work_type (str, optional): نوع همکاری (حضوری/دورکار).
        sort_by (str, optional): نحوه مرتب‌سازی.

    Returns:
        str: URL نهایی برای جستجو.
    """
    base_url = "https://www.linkedin.com/jobs/search/"
    
    # پارامترهای اجباری
    params = {
        "keywords": keyword,
        "location": location_name
    }

    # نگاشت مقادیر ورودی به کدهای مورد استفاده در URL لینکدین
    job_type_map = {"Full-time": "F", "Part-time": "P", "Contract": "C", "Temporary": "T", "Internship": "I"}
    experience_map = {"Internship": "1", "Entry level": "2", "Associate": "3", "Mid-Senior": "4", "Director": "5", "Executive": "6"}
    work_type_map = {"On-site": "1", "Remote": "2", "Hybrid": "3"}

    # افزودن فیلترهای اختیاری
    if job_type and job_type in job_type_map:
        params["f_JT"] = job_type_map[job_type]
    
    if experience_level and experience_level in experience_map:
        params["f_E"] = experience_map[experience_level]

    if work_type and work_type in work_type_map:
        params["f_WT"] = work_type_map[work_type]
        
    if sort_by:
        params["sortBy"] = sort_by

    # ساخت کوئری استرینگ و اتصال به URL پایه
    query_string = urlencode(params)
    return f"{base_url}?{query_string}"
