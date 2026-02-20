from datetime import datetime
import pytz
from django.utils import timezone

def now_in_tz(tz_name: str = "Europe/Prague") -> datetime:
    tz = pytz.timezone(tz_name)
    return timezone.now().astimezone(tz)

def format_time(dt: datetime, fmt: str = "%H:%M") -> str:
    return dt.strftime(fmt)
