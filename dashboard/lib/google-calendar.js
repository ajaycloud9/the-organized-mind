'use strict';

// Parses a Google Calendar ICS secret feed.
// Returns: { events: [{title, time, day, is_next}] } — up to 5 upcoming events
// No OAuth required — uses the private ICS URL passed in directly.

const ical = require('node-ical');

// Format a Date to "9:30 AM" in the given timezone
function fmtTime(date, tz) {
  return date.toLocaleTimeString('en-US', {
    hour: 'numeric', minute: '2-digit', hour12: true, timeZone: tz
  });
}

// Return "Today", "Tomorrow", or short weekday "Mon" for a given date
function dayLabel(date, tz) {
  const now = new Date();
  // Use YYYY-MM-DD in the display timezone for comparison
  const fmt = d => d.toLocaleDateString('en-CA', { timeZone: tz }); // gives YYYY-MM-DD
  if (fmt(date) === fmt(now)) return 'Today';
  const tom = new Date(now.getTime() + 24 * 60 * 60 * 1000);
  if (fmt(date) === fmt(tom)) return 'Tomorrow';
  return date.toLocaleDateString('en-US', { weekday: 'short', timeZone: tz });
}

// Fetch and parse a Google Calendar ICS feed.
// icsUrl: the full private/secret ICS URL for one calendar
// Returns: { events } — up to 5 upcoming non-all-day events within 7 days
async function fetchCalendar(icsUrl) {
  const tz = process.env.DISPLAY_TIMEZONE || 'America/Los_Angeles';

  if (!icsUrl) throw new Error('No ICS URL provided to fetchCalendar()');

  const rawEvents = await ical.async.fromURL(icsUrl);

  const now       = new Date();
  const windowEnd = new Date(now.getTime() + 7 * 24 * 60 * 60 * 1000); // 7 days ahead

  const upcoming = [];

  for (const key of Object.keys(rawEvents)) {
    const ev = rawEvents[key];
    if (ev.type !== 'VEVENT') continue;

    const occurrences = [];

    if (ev.rrule) {
      // Expand recurring events into concrete occurrences within the window
      const dates = ev.rrule.between(now, windowEnd, true);
      for (const d of dates) {
        const duration = (ev.end - ev.start) || 0;
        occurrences.push({
          start:   d,
          end:     new Date(d.getTime() + duration),
          summary: ev.summary || '',
          allDay:  ev.datetype === 'date'
        });
      }
    } else {
      const start = ev.start instanceof Date ? ev.start : new Date(ev.start);
      occurrences.push({
        start,
        end:    ev.end instanceof Date ? ev.end : new Date(ev.end),
        summary: ev.summary || '',
        allDay:  ev.datetype === 'date'
      });
    }

    for (const occ of occurrences) {
      if (occ.allDay) continue;
      if (occ.start < now || occ.start > windowEnd) continue;
      upcoming.push(occ);
    }
  }

  upcoming.sort((a, b) => a.start - b.start);

  const events = upcoming.slice(0, 5).map((ev, i) => ({
    title:   ev.summary,
    time:    fmtTime(ev.start, tz),
    day:     dayLabel(ev.start, tz),
    is_next: i === 0
  }));

  return { events };
}

module.exports = { fetchCalendar };
