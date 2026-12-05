# Changelog

All notable changes to this specification are listed here.
The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

The first version, 0.1.0, will take the date of its release.

### Added

- Scope, conformance classes, legal status, owners of the parts and conformance APT-001 to APT-006: appointments, walk-in queues and waiting rooms of a public body, in any channel; the classes `service`, `front-end`, `waiting-room`, `profile` and `operator`; no claim that a booking, a queue or a policy meets a law; each part taken from the specification that owns it; pinned versions; suites that check output only.
- Jurisdiction profiles APT-010 to APT-014: profile files with sources marked read or to be verified; dated values and profile versions; no calendar, legal time zone, language rule, priority class, retention floor or no-show policy in the core; no slots when a value is missing; core defaults of no hold, a reminder about 48 hours before, a retention of three months after the outcome, a waitlist of three offers at most and one a day, a random order at a scheduled opening, one open booking per person or key, and no no-show consequence. Profiles `core`, `ca-federal` (Interpretation Act, Directive on Service and Digital, Official Languages Act and its regulations on communications, directive on official languages, Privacy Act and its regulations, Canadian Human Rights Act, Citizenship Act, Service Fees Act) and `ca-qc` (Loi d'interprétation, Loi sur le temps légal, Charte de la langue française, Loi sur l'administration publique, law on the ministry of Employment and Social Solidarity, law on the rights of disabled persons and the policy of 2006, access law, Loi sur l'administration financière, the regulation on the fees of the Highway Safety Code with the no-show policy of the road test, SGQRI 008 3.0) in `profiles/`.
- Services and availability APT-020 to APT-029: service points with their address, accessibility and the IANA zone of their own place; resources with one schedule and a capacity; service types as data; published service levels; recurring availability in local time with exceptions and closures on the holidays of the calendar; no slot in a gap or an overlap of daylight time; local time, zone, instant and time zone database release on each slot and booking; a check of every future booking on a new release; slots materialized within a planning horizon.
- Slots and bookings APT-030 to APT-039: five slot states; optional holds that warn and extend; atomic booking of every resource; idempotent requests and `If-Match`; a re-check at confirm; eleven booking states and their moves with coded reasons; reschedules that keep the reference and the calendar UID; duplicate rules and the application reference as key; references under APP-045 and APP-046 with no prefix.
- Outcomes APT-040 to APT-044: check-ins and an optional short check-in code; an outcome window and a grace period; no-shows that a person or a declared rule records, and their reversal; the no-show policy as data, with a legal basis, a cancellation window, an excuse path and a notice; consequences only under that policy, never after a cancellation by the body or on a failed reminder alone.
- Queues and tickets APT-050 to APT-057: ten ticket states and their moves; tickets of a queue code and three digits, unique per place, queue and day, with no personal data; published queue codes without I and O; calls shown and announced with their counter, never by name; priority classes, interleave and anti-starvation rules; transfers and rules applied; business events and published waits.
- Waiting room APT-060 to APT-066: a fairness rule published before the pre-queue; a random order at a scheduled opening; admission by rate with a cap; signed tokens without personal data, one session per person or key; an accessible queue page; no puzzle alone; a recorded and digested draw.
- Notifications and export APT-070 to APT-077: confirmations; reminders about 48 hours before that name a place and a time, never a sensitive program; notifications under APP-084 to APP-088; manage links that open one booking and expire; iCalendar files with a stable random UID, a growing SEQUENCE, TZID times with VTIMEZONE, STATUS:CANCELLED on a cancellation and no RRULE; optional JSCalendar, VAVAILABILITY and schema.org; four CloudEvents types with schemas in `registry/events/`.
- Personal data and language APT-080 to APT-085: a notice per field; a contact, a key and coded adjustments only; retention classes; profiling off by default; views on a need to know; the chosen language carried to every message, call and ticket.
- Channels and alternatives APT-090 to APT-097: one store for every channel; a route that is not digital; no dead end when no slot is free; capped waitlists; plain lists of slots and typed dates; priority rebooking after a cancellation by the body; caps and non-transferable bookings; cancellation of bookings that breach the terms.
- Interfaces, handoffs and conformance APT-100 to APT-105.
- Informative pages on the alignment with GovStack Scheduler 1.0.1, FHIR R5, the iCalendar family, schema.org, RDV Service Public, the coordination interface of the French passport service, and queue and waiting-room systems; and on questions for counsel.
- The LinkML model `model/appointments.yaml`, which imports the data types, decisions, party and applications models.
- The state diagrams of a booking and of a ticket in `diagrams/`, in English and French.
- Synthetic examples in `examples/`: a passport-style booking tied to an application reference, with its calendar files, a reschedule and a reminder; a Québec service point east of the 63rd meridian, with a booking made before the clocks changed elsewhere and the re-validation of a new release of the time zone database; one booking that takes an agent, a step-free room and an interpreter; a day of walk-in tickets through call, recall, priority, transfer and service; a scheduled release with its fairness rule, random draw and signed admission tokens; two bookings that the body cancels, with priority rebooking; a no-show under the road-test policy of the Québec profile, and its reversal. A check, its test of 112 broken copies and 4 accepted copies, and scenarios in English and French run in the `examples` job of the continuous integration.
- Comparison data with international rows and rows for Canada, Québec and France.
- How-to guide that takes a service through the specification.

### Known gaps

- The full text of the 2006 Québec policy on access to documents and services for disabled persons was not read; its three-channel rule is to be verified.
- The French order of 1 August 2023 and article R431-2 of the code on foreigners were read only through decision n° 502860 of the Conseil d'État, and are to be verified.
- Whether the 2012 federal directive on official languages is still the operative instrument after the 2023 amendments is to be verified.
- The calendars hold 2026 only, as in the applications profiles; the next release of each profile adds 2027.
- The excuse period of the road-test policy of the `ca-qc` profile is a choice of the example program, not a value of the regulation.
- A coordination interface across booking systems, keyed on the reference of an application, is informative only.
- The generated forms of the model under DMO-014 and DMO-015, and the `model/examples/` folder of DMO-017, are deferred to the conformance suite.

[Unreleased]: https://github.com/fpsot-org/fpsot-spec-appointments/commits/main
