# calendar

<p>
  <a href="CHANGELOG.md"><img alt="version 0.1.0" src="https://img.shields.io/badge/calendar-v0.1.0-9fbab4?style=flat-square"></a>
  <img alt="written in" src="https://img.shields.io/badge/written%20in-pure%20suraes-0e1512?style=flat-square">
  <img alt="format" src="https://img.shields.io/badge/format-iCalendar%20(RFC%205545)-0e1512?style=flat-square">
  <a href="../LICENSE"><img alt="license" src="https://img.shields.io/badge/license-Apache%202.0-0e1512?style=flat-square"></a>
</p>

**"Every last Friday at 9 in Berlin", also after the clocks change:** repeating events, time zones and calendar files (`.ics`), read and written. What takes place this week, when somebody is free, and invitations for a mail. No C library, no other package.

```sh
suraes add calendar         # or calendar@0.1.0
```

Needs Suraes 0.7.

## Events that repeat

```suraes
import pkg.calendar
import pkg.calendar.{Calendar, Event, Weekday}

fun main() fails {
    let start = calendar.at("2027-03-26 09:00", "Europe/Berlin")?
    let review = Event(id: calendar.newId(), title: "Review", start: start, end: some(start.plus(3600)), repeats: [calendar.monthly([Weekday.friday.nth(-1)])])
    let team = Calendar(name: "Team", events: [review])

    for o in team.between(start, start.plusDays(100))? {
        print("{o.start}: {o.event.title}")
    }
    team.write("team.ics")?
}
```

It stays at 9 in Berlin in summer and winter, also for somebody who looks at it from Jakarta: `o.start.inZone(calendar.zone("Asia/Jakarta")?)`.

| | |
|---|---|
| `calendar.weekly([.monday, .friday], step: 2)` | every other week, on both days |
| `calendar.monthly([Weekday.friday.nth(-1)])` | the last Friday of the month |
| `Rule(every: .month, monthDays: [-1])` | the last day of the month |
| `calendar.rule("FREQ=YEARLY;BYDAY=2SU;BYMONTH=5")?` | the text that calendar files have for a rule |
| `r.moments(start, most: 10)?` | the first ten times of a rule, without an event |

`times` and `until` end a rule. An event can leave times out (`except`) or have more (`also`). One time that was moved is an event with the same `id` and `replaces`.

## Files

`calendar.open(path)` or `calendar.parse(text)`, then `between` for what takes place in a range and `free` for the gaps in it. Real files have mistakes: with `lenient: true` what cannot be read is left out and named in `problems`, instead of one error for the whole file.

What the package does not know (`others`, `parts`) is kept, and is there again in what `toString()` and `write` give. The zone names of Windows, which Outlook writes, are known; a zone that a file describes itself is used when the computer does not know its name.

A file of a stranger can hold a rule for every second until the year 9999: `between` and `moments` stop with an error after `most` times.

## Invitations

`calendar.invite(event)?` is the text of a mail part of the type `text/calendar; method=REQUEST`, `calendar.cancel(event)?` takes it back, and `calendar.reply(event, "bo@example.com", .accepted)?` is the answer of a guest. Send them with [smtp](../smtp/). For a change, send the event again with the same `id` and a higher `version`.

## Times

- `calendar.at("2027-03-28 09:00", "Europe/Berlin")` is a time in a zone, without a zone a time on the wall wherever one is, and `calendar.day("2027-03-28")` a whole day.
- On the day the clocks go forward 02:30 does not exist. `clock()` tells: `.once`, `.skipped` or `.twice`. A repeated event leaves out a time that is skipped, as RFC 5545 says.
- `plusDays(1)` is the same time tomorrow, `plus(86400)` is 24 hours later. That is not always the same.
- Zones come from the computer's own table, so its updates count. Small container images have none (install `tzdata`), and Windows has none: there only `UTC` and the zones that a file describes are known.

## Not there

- Tasks and journals (`VTODO`, `VJOURNAL`) are kept, but not read. Rules of other calendars than the usual one (`RSCALE`).
- CalDAV, and the calendars of Google and Microsoft over their APIs.

## How it was checked

- **1,500 random rules** in 10 zones give the same times as Python's dateutil.
- **libical's own list** of 174 rules: 169 are as it expects. Two of the others follow dateutil (`BYMONTHDAY` in a yearly rule without a month counts for every month), two concern week 53 with an interval, and one libical itself does not support.
- **156 real files** out of the tests of recurring-ical-events: in 143 the same events take place from 2005 to 2030. The 13 others are broken, or the standard leaves open what they mean.
- **All 599 time zones** of a Mac, written into a file and read back, have the same clocks from 2005 to 2045.
- **Speed**, on one laptop that was not idle: a file of 1.6 MB is read in about 50 ms (Python's icalendar: 471 ms), a year of its events is found in 10 ms (recurring-ical-events: 184 ms), and one week of a daily event that began in 1990 in 15 µs (10,346 µs), since the years before are not gone through.
- The tests passed on ARM and Intel processors.
- **Not tried:** a real calendar app (Outlook, Google Calendar, Apple Calendar), and an invitation in a real mailbox.
