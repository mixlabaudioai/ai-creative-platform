from calendar.store import CalendarStore

# Keep Python's standard-library compatibility for modules such as
# http.cookiejar while exposing Jarvis's local calendar store.
def timegm(tuple_value):
    import datetime
    return int(datetime.datetime(*tuple_value[:6], tzinfo=datetime.timezone.utc).timestamp())

__all__ = ["CalendarStore"]
