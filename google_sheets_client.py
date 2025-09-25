import gspread
import logging

class GoogleSheetsClient:
    """یک Wrapper برای سادگی کار با gspread."""

    def __init__(self, service_account_path: str, spreadsheet_id: str):
        """
        سازنده کلاس.

        Args:
            service_account_path (str): مسیر فایل JSON کلید حساب سرویس گوگل.
            spreadsheet_id (str): شناسه اسپردشیت گوگل.
        """
        try:
            self.gc = gspread.service_account(filename=service_account_path)
            self.spreadsheet = self.gc.open_by_key(spreadsheet_id)
        except Exception as e:
            logging.error(f"Failed to authenticate/open Google Sheet: {e}")
            raise

    def get_worksheet(self, sheet_name: str) -> gspread.Worksheet:
        """
        یک ورک‌شیت مشخص را با نام آن برمی‌گرداند.

        Args:
            sheet_name (str): نام ورک‌شیت مورد نظر.

        Returns:
            gspread.Worksheet: آبجکت ورک‌شیت.
        """
        try:
            return self.spreadsheet.worksheet(sheet_name)
        except gspread.exceptions.WorksheetNotFound:
            logging.error(f"Worksheet with name '{sheet_name}' not found.")
            raise

    def get_column_values(self, worksheet: gspread.Worksheet, column_index: int) -> set:
        """
        تمام مقادیر یک ستون مشخص را به صورت یک مجموعه (set) برمی‌گرداند.

        Args:
            worksheet (gspread.Worksheet): ورک‌شیتی که ستون در آن قرار دارد.
            column_index (int): شماره ستون (شروع از ۱).

        Returns:
            set: مجموعه‌ای از مقادیر ستون برای جستجوی سریع.
        """
        try:
            values = worksheet.col_values(column_index)
            # اولین مقدار معمولاً هدر است، پس آن را حذف می‌کنیم
            return set(values[1:]) if values else set()
        except Exception as e:
            logging.error(f"Failed to get column values: {e}")
            return set()

    def append_row(self, worksheet: gspread.Worksheet, row_data: list):
        """
        یک ردیف جدید به انتهای ورک‌شیت اضافه می‌کند.

        Args:
            worksheet (gspread.Worksheet): ورک‌شیتی که ردیف به آن اضافه می‌شود.
            row_data (list): لیستی از مقادیر برای افزودن به عنوان ردیف جدید.
        """
        try:
            worksheet.append_row(row_data)
        except Exception as e:
            logging.error(f"Failed to append row: {e}")
            raise
