from datetime import datetime, date
import pytz

def get_current_time(timezone_str: str = 'Asia/Kolkata') -> datetime:
    tz = pytz.timezone(timezone_str)
    return datetime.now(tz)

def parse_date(date_str: str) -> datetime | None:
    if not date_str:
        return None
    formats = [
        '%Y-%m-%d',
        '%Y-%m-%d %H:%M:%S',
        '%d/%m/%Y',
        '%d-%m-%Y',
        '%Y/%m/%d',
        '%d %b %Y',
        '%d %B %Y'
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str.strip(), fmt)
        except ValueError:
            pass
    return None

def format_date(dt: datetime | date, fmt: str = '%Y-%m-%d') -> str:
    if not dt:
        return ''
    return dt.strftime(fmt)
