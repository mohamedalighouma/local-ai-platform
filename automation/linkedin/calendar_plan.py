"""The fixed 2027 season. Each publication time is a Paris wall time."""
from datetime import date, datetime, time, timedelta, timezone
from datetime import tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class ParisFallback(tzinfo):
    """EU DST rules for this campaign when Windows has no installed IANA data."""
    @staticmethod
    def transition(year,month):
        end=datetime(year,month,31,1)
        return end-timedelta(days=(end.weekday()+1)%7)

    def dst(self,dt):
        if dt is None:
            return timedelta(0)
        local=dt.replace(tzinfo=None)
        start=self.transition(dt.year,3)+timedelta(hours=1)
        stop=self.transition(dt.year,10)+timedelta(hours=1)
        hour=timedelta(hours=1)
        if start<=local<start+hour:
            return hour if dt.fold else timedelta(0)
        if stop<=local<stop+hour:
            return timedelta(0) if dt.fold else hour
        return hour if start<=local<stop else timedelta(0)

    def utcoffset(self,dt):
        return timedelta(hours=1)+self.dst(dt)

    def tzname(self,dt):
        return "CEST" if self.dst(dt) else "CET"

    def fromutc(self,dt):
        utc=dt.replace(tzinfo=None)
        end=self.transition(dt.year,10)
        summer=self.transition(dt.year,3)<=utc<end
        fold=int(end<=utc<end+timedelta(hours=1))
        return (utc+timedelta(hours=2 if summer else 1)).replace(tzinfo=self,fold=fold)


try:
    PARIS=ZoneInfo("Europe/Paris")
except ZoneInfoNotFoundError:
    PARIS=ParisFallback()

FIRST=date(2026,12,30)
TIMES=("08:15","12:15","08:15","12:15","08:15")
COUNT=263


def agenda(posts):
    if len(posts)!=COUNT:
        raise ValueError(f"Expected {COUNT} posts")
    for n,post in enumerate(posts):
        week,day=divmod(n+FIRST.weekday(),5)
        when=FIRST+timedelta(days=week*7+day-FIRST.weekday())
        due=datetime.combine(when,time.fromisoformat(TIMES[day]),PARIS)
        yield dict(id=post["id"],lang="EN",fmt="mp4",due=due)


def zulu(due):
    return due.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")


def caption(post):
    """Use exactly the supplied words. Alt text and sources stay in the local archive."""
    return post["caption"].strip()

