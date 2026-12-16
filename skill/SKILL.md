---
name: fpsot-appointments
description: Appointment, walk-in queue and waiting-room rules for FPSOT software. Use when writing or reviewing code that books people with a public body, defines service points, resources, service types or opening hours, materializes slots, holds or books them, reschedules or cancels bookings, records check-ins, outcomes or no-shows, applies a no-show policy, issues or calls walk-in tickets, runs a virtual waiting room in front of a release of slots, sends confirmations or reminders, exports iCalendar files, or emits appointment events.
---

# FPSOT appointments

Summary of the FPSOT appointments specification. It adds no rules of its own.
The spec text in `spec/` wins on any difference. Each line cites its requirement ID.
The model is `model/appointments.yaml`; profiles are in `profiles/`, event schemas in `registry/events/`; `examples/check-examples.py` checks the examples in `examples/`, calendar files included.

Each line keeps the strength of its rule: "must" and "must not" are MUST and MUST NOT, "should" and "should not" are SHOULD and SHOULD NOT, "may" is MAY.

Other specs own local times, zones and the time zone database (DAT), reference numbers, representation, notifications, channels and calendars (APP), parties and addresses (DMO), accounts (IAM), fee orders, refunds and remissions (FEE), decision records (DEC), entity tags, idempotency and events (API), business events and privacy of records (OBS), seals (LOG), time limits and status messages (ACC), languages (LOC) and scenarios (TST). Cite them; never redefine them (APT-004).

## Scope, roles and legal status

- Applies to booking, serving and recording appointments with a public body in any channel, walk-in queues and waiting rooms; rostering, CalDAV servers, iTIP negotiation, clinical scheduling, alert dispatchers and no-code builders are out of scope (APT-001).
- State your conformance classes: `service`, `front-end`, `waiting-room`, `profile`, `operator`; a rule listed in several classes binds each for its own sentences (APT-002).
- Never claim that a booking, a queue or a policy meets a law (APT-003).
- Take each part from its owner (APT-004); follow the pinned versions (APT-005); suites check output only (APT-006).

## Profiles

- Name the profiles of each service point and service type; each is an `AppointmentProfile` in `profiles/`, sources marked read (with the date in force) or `to-be-verified` (APT-010).
- Every value cites a source of its profile; dated values carry dates; profiles have their own SemVer (APT-011).
- Take calendars, legal time zones, language rules, priority classes, retention floors and no-show policies from a profile, never from code (APT-012).
- When a value is missing, such as a calendar past its end or one marked incomplete, open no slots and refer the gap to a person (APT-013).
- `core` defaults: no hold, reminder about 48 hours before, retention three months after the outcome, waitlist at most three offers and one a day, random order at a scheduled opening, one open booking per person or key, no no-show consequence (APT-014).

## Services and availability

- A `ServicePoint` gives its address or join link, its accessibility, and one IANA zone of its own place, which must be a legal zone of its profiles when they list them, a link name counting as its zone; it has a public name, which must name no program when it offers a sensitive service type (APT-020).
- A `Resource` is a staff role, room, device or interpreter with one schedule, a capacity and the adjustments it provides; labels never name staff (APT-021).
- A `ServiceType` declares as data its duration, buffers, minimum notice, horizon, capacity, resources, hold policy, cut-offs, grace period, late-arrival rule, outcome window and no-show policy (APT-022).
- It also declares who may book and through which channels, its duplicate rule, application link, personal data, retention class, non-transferable flag, and whether its name is sensitive (sensitive by default) (APT-023).
- Should publish its target lead time and walk-in wait, with where and for which share of cases (APT-024).
- `Availability` is recurring local hours of the service point zone plus dated exceptions that win; close on every holiday of its calendar; never name a calendar marked incomplete, and list the closure days of the body as exceptions instead (APT-025).
- Never create a slot in a daylight-time gap or overlap (APT-026).
- Slots and bookings store local start and end with the zone, the instants, and the tzdb release; never an instant alone or a zone-less time (APT-027).
- On a new tzdb release, check every future booking, keep the local time, recompute the instant, record the check, tell the person, recheck resources and export again when it changes; refer to a person, never pick an instant, when the kept time no longer exists or occurs twice; a booked time never rolls, a derived deadline may (APT-028).
- Materialize slots within the planning horizon; never remove a booked slot except through a cancellation by the body (APT-029).

## Slots and bookings

- Slot states: `free`, `held`, `busy`, `blocked`, `removed`, with a reason code for the last two (APT-030).
- Holds are optional per service type, off by default with a re-check at confirm; a hold has a declared duration, ends on expiry, cancel or abandonment, warns before expiry and is extendable unless declared essential with a reason (APT-031).
- Take every resource of a booking, adjustments included, in one atomic step; overlapping slots on a resource, buffers included, never exceed its capacity, a group slot counting once; the bookings of a slot never exceed its capacity (APT-032).
- Hold, book, reschedule and cancel are idempotent; changes carry `If-Match`, with the 428 and 412 answers of API-009 extended to `POST` (APT-033).
- At confirm, recheck every slot and resource; a lost slot is named as such with the nearest alternatives (APT-034).
- Booking states: `held`, `booked`, `confirmed`, `checked-in`, `in-service`, `fulfilled`, `no-show`, `cancelled-by-person`, `cancelled-by-body`, `rescheduled`, `entered-in-error` (APT-035).
- Move only along the table; each move records instant, acting party and reason code; cancellations and no-shows carry coded reasons; `held` to `cancelled-by-person` carries `hold-expired` or `person-left`, a no-show reversed to `cancelled-by-person` carries `excused-after-no-show`, and statistics of cancellations by persons leave those out (APT-036).
- A reschedule is one operation: old booking `rescheduled`, new booking `replaces` it and keeps the reference, the calendar UID and the subject (APT-037).
- Declare a duplicate rule (default one open booking per person or key); a booking for an application carries its reference as link and key, never replacing it; should cancel when the purpose ends elsewhere (APT-038).
- The booking reference is APP-045/046 with no prefix, labeled as a booking reference, never the ticket (APT-039).

## Outcomes

- Record each arrival as a `CheckIn`; a check-in may issue a ticket; an optional short numeric check-in code is never part of the reference (APT-040).
- After the end, flag open bookings for an outcome that a person or a check-in rule declared in `checkInRules` (code, version, plain-language condition) records, naming the rule in `ruleApplied`; never record a no-show before the end and the start plus grace (APT-041).
- A no-show is a `NoShowRecord` with instant, actor, grace end and reason; staff can reverse it with a reason, which withdraws its consequences (APT-042).
- Any consequence rests on a `NoShowPolicy` of a profile with what the law sets: consequence, legal basis, cancellation window, misses and counting period, fee item; the service type gives in `noShowTerms` the excuse period and path, the notice template and the timing, matching the policy where the law sets them; default none (APT-043).
- Apply a consequence only after the no-show, under the service type policy, decided by a person; a decision record that holds it is `human-confirmed` or `human-decided`, never alone; a notice gives the path and the deadline; fees are fee orders; never after a body cancellation or on a failed reminder alone (APT-044).
- Excuse deadline = local date of the no-show + excuse period; `after-excuse-period` waits for it (required for `rebooking-block`, `lower-priority`, `application-abandonment`), `immediate-with-reversal` withdraws on a timely reason; no consequence after a body move whose notice is not `delivered` (`pending`, `sent` or `failed`); count misses within the counting period, reversed ones excluded (APT-045). A `sent` move notice counts only on a channel where the profile presumes receipt after a period that ends before the start (APT-046).

## Queues and tickets

- A walk-in or check-in visit is a `Ticket` with the states and moves of the table; queues declare recalls before a no-show; a ticket no-show has no consequence beyond the visit (APT-050).
- Ticket = queue code + three digits (four past 999 in one day, never back to 000), unique per service point, queue and local day, reset at local midnight; no personal data beyond the language; opens nothing online; not the booking reference; a display code, while its `id` stays an identifier (APT-051).
- Queue codes are one or two capitals without I and O, from a published set; announce the queue name and the number by default; a queue that serves a sensitive service type says the counter and the number only (APT-052).
- Show and announce each call with its counter together; never by color alone; no name aloud unless asked (APT-053).
- Each queue declares priority classes from its profiles, its interleave rule and an anti-starvation rule (APT-054).
- Record the rule of each call out of arrival order; a transfer creates a new ticket that names the old one; recalls count (APT-055).
- Each ticket move is a business event; waits come from events; metrics hold no ids; process-mining exports use keyed pseudonyms (APT-056).
- Published estimated waits state their method and their last update (APT-057).

## Waiting room

- Declare waiting rooms per service type; publish the fairness rule before the pre-queue opens (APT-060).
- At a scheduled release, randomize the pre-queue at the opening; later arrivals follow in order; bind each entry to a keyed pseudonym when it joins and hold at most one entry per pseudonym in the draw; never FIFO for a scheduled release, may for steady traffic (APT-061).
- Admit at a declared rate in position order, with a cap on active sessions as a guard (APT-062).
- Signed, expiring tokens bind release, entry and id, hold no personal data, are verified by the booking back end, and open at most one session per person or key, kept as a keyed pseudonym (APT-063).
- The queue page announces position or wait as a status message, keeps focus, survives a hidden tab, states lifetimes up front and gives a proof of arrival (APT-064).
- Never a puzzle alone; offer an alternative that needs no puzzle; monitor real people blocked (APT-065).
- Draw the order from a cryptographic random source at the opening, record it with its SHA-256 digest, should seal it (APT-066).

## Notifications and export

- Confirm on booking and on every change or cancellation: reference, date, time with zone, place, what to bring, cut-offs, how to change and a non-digital contact (APT-070).
- Should remind about 48 hours before with a release prompt; reminders name the service point by its public name and the time, never the program of a sensitive service, never ask for payment or data; keep the text sent (APT-071).
- Everything else follows APP-086 and APP-087; a failed reminder alone never justifies a consequence (APT-072).
- A manage link is on the body's domain, opens one booking only, and stops at a replacement and at the end of the outcome window; for a non-transferable booking it asks for a second factor before a change or cancel; never put it in a calendar file (APT-073).
- One `.ics` per booking: `METHOD:PUBLISH`, one `VEVENT`, random stable `UID`, `DTSTAMP`, `SEQUENCE`, `DTSTART`/`DTEND` with `TZID` and matching `VTIMEZONE`, `SUMMARY` with the public name and without a sensitive program, `LOCATION`+`GEO` or `CONFERENCE`, `DESCRIPTION` with reference and the manage page that holds no secret, `URL` with that page, `ORGANIZER` with a no-reply `mailto:` and `CN` of the body, `STATUS`, `CLASS:PRIVATE`, optional `VALARM`, no `RRULE`, no `ATTENDEE` (APT-074).
- `SEQUENCE` starts at 0 and grows by one per change across replacements; a cancellation keeps the `UID` with a higher `SEQUENCE` and `STATUS:CANCELLED`, and `METHOD:CANCEL` with an `ORGANIZER` when emailed (APT-075).
- JSCalendar, `VAVAILABILITY` and schema.org `Reservation` are optional (APT-076).
- Send the four CloudEvents types of `registry/events/` with ids, codes and instants only (APT-077).

## Personal data and language

- A collection notice per field: purpose, mandatory or not, source, hosting, retention class (APT-080).
- Collect only a contact, a key and coded adjustments unless a profile source allows a program need; adjustments drive resources; should ask after the time is chosen (APT-081).
- Each booking falls in a retention class of its profiles by the `appliesTo` condition (`consequence-applied`, then `linked-application`), otherwise the short class of `core`; purge and record it (APT-082).
- No-show scores, presence detection and location are off by default and need the person's choice after notice (APT-083).
- Staff views show only what the work needs; public displays show tickets and counters only; waiting rooms keep only the pseudonym (APT-084).
- Record the chosen language and its rule, and carry it to every message, check-in, call and ticket (APT-085).

## Channels and alternatives

- Online, telephone and counter bookings share one store and lifecycle; walk-ins share the queue model; record the channel (APT-090).
- Offer a non-digital route under APP-093, unless the profile cites a law that allows digital only; honor confirmed bookings during an outage (APT-091).
- "No slot available" always offers a walk-in, a waitlist, the telephone or the next release time (APT-092).
- Waitlists cap their offers, never move a booking without the person, and stop at a cut-off (APT-093).
- Offer the next slots as a plain list, accept typed dates, need no script or drag (APT-094).
- When the body cancels or moves, notify each person with a coded reason, withhold slots for priority rebooking, replace the booking, never count it against the person (APT-095).
- Caps per person or key and per booking; a non-transferable booking keeps its subject across its replacements, and nobody but the subject, a recorded representative or staff acting for the subject or the body books, changes or cancels it; body changes never count (APT-096).
- May cancel bookings that breach the terms with a recorded reason and notice; bot controls follow APT-065 and are monitored (APT-097).

## Interfaces and conformance

- Create every operation with `POST` and an `Idempotency-Key`; changes carry `If-Match`; cancellation is a state, never `DELETE`; ask the authorization engine on every request (APT-100).
- Payments and no-show fees are fee orders; decisions are decision records; link the application by reference and file (APT-101).
- Suites hold service points, service types, slots, bookings, tickets, releases, tokens, calendar files and EN/FR scenarios (APT-102).
- Synthetic data only, reserved domains, fictional numbers (APT-103).
- A GovStack Scheduler adapter is optional and maps each claimed requirement (APT-104).
- A replacement passes the same suite (APT-105).
