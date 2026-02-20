from datetime import datetime
import re
from typing import Optional
import pytz

def parse_ics(content: str) -> list[dict]:
    events = []
    current_event = None
    
    lines = _unfold_lines(content.splitlines())
    
    for line in lines:
        if line == "BEGIN:VEVENT":
            current_event = {}
        elif line == "END:VEVENT":
            if current_event and "uid" in current_event and "start_dt" in current_event:
                events.append(current_event)
            current_event = None
        elif current_event is not None:
            _parse_property(line, current_event)
    
    return events

def _unfold_lines(lines: list[str]) -> list[str]:
    result = []
    for line in lines:
        line = line.rstrip("\r\n")
        if line.startswith((" ", "\t")) and result:
            result[-1] += line[1:]
        else:
            result.append(line)
    return result

def _parse_property(line: str, event: dict):
    if ":" not in line:
        return
    
    colon_idx = line.index(":")
    prop_part = line[:colon_idx]
    value = line[colon_idx + 1:]
    
    prop_name = prop_part.split(";")[0].upper()
    params = {}
    for param in prop_part.split(";")[1:]:
        if "=" in param:
            k, v = param.split("=", 1)
            params[k.upper()] = v
    
    if prop_name == "UID":
        event["uid"] = value.strip()
    elif prop_name == "SUMMARY":
        event["title"] = _unescape(value)
    elif prop_name in ("DTSTART", "DTEND"):
        dt = _parse_dt(value, params.get("TZID"))
        if prop_name == "DTSTART":
            event["start_dt"] = dt
        else:
            event["end_dt"] = dt
    elif prop_name == "LOCATION":
        event["location"] = _unescape(value)

def _parse_dt(value: str, tzid: Optional[str] = None) -> Optional[datetime]:
    value = value.strip()
    try:
        if value.endswith("Z"):
            dt = datetime.strptime(value, "%Y%m%dT%H%M%SZ")
            return dt.replace(tzinfo=pytz.utc)
        elif "T" in value:
            dt = datetime.strptime(value, "%Y%m%dT%H%M%S")
            if tzid:
                try:
                    tz = pytz.timezone(tzid)
                    return tz.localize(dt)
                except Exception:
                    pass
            return dt
        else:
            dt = datetime.strptime(value, "%Y%m%d")
            return dt.replace(tzinfo=pytz.utc)
    except ValueError:
        return None

def _unescape(value: str) -> str:
    value = value.replace("\\n", "\n")
    value = value.replace("\\,", ",")
    value = value.replace("\\;", ";")
    value = value.replace("\\\\", "\\")
    return value
