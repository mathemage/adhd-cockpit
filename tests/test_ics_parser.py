import pytest
from core.logic.ics_parser import parse_ics, _parse_dt

VALID_ICS = """BEGIN:VCALENDAR
VERSION:2.0
BEGIN:VEVENT
UID:test-event-001@example.com
SUMMARY:Team Meeting
DTSTART:20240115T090000Z
DTEND:20240115T100000Z
LOCATION:Conference Room
END:VEVENT
END:VCALENDAR"""

MALFORMED_ICS = "this is not an ics file at all"

def test_parse_ics_valid():
    events = parse_ics(VALID_ICS)
    assert len(events) == 1
    event = events[0]
    assert event["uid"] == "test-event-001@example.com"
    assert event["title"] == "Team Meeting"
    assert event["location"] == "Conference Room"
    assert event["start_dt"] is not None

def test_parse_ics_malformed():
    events = parse_ics(MALFORMED_ICS)
    assert events == []

def test_parse_dt_utc():
    dt = _parse_dt("20240115T090000Z")
    assert dt is not None
    assert dt.tzinfo is not None
    assert dt.hour == 9

def test_parse_dt_date_only():
    dt = _parse_dt("20240115")
    assert dt is not None
    assert dt.year == 2024
    assert dt.month == 1
    assert dt.day == 15
