# Changelog

All notable changes to this specification are listed here.
The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2026-12-16

### Changed (breaking)

- APT-051: a ticket number below 100 is padded with zeros to three digits, and only a number past 999 takes four digits. `TicketCode` now refuses a padded four-digit number such as `B0041`, which the pattern of release 0.1.0 accepted.

### Changed

- APT-045: a notice of a move by the body that is `sent`, the new delivery status of APP-087, did not reach the person either, as a `pending` or a `failed` one, so no consequence of a no-show follows it. An ordinary letter stays `sent`.
- The notifications sent by post in `examples/body-cancellation/`, `examples/multi-resource/` and `examples/no-show/` are now `sent` instead of `delivered`, since a letter has no confirmation of delivery under APP-087 of applications v0.3.0.
- APT-020: a link name of the time zone database counts as the zone that it links to, under DAT-032. The profile `ca-qc` and the example `examples/quebec-no-dst/` write the zone of Blanc-Sablon `America/Puerto_Rico`, its canonical name under DAT-031: in the default build of release 2026f, `America/Blanc-Sablon` is only a link to it. The calendar file of that example and its digest change with it.
- APT-051: past 999 tickets in one local day, the number goes on with four digits, such as `B1000`, and never starts again at `000` before midnight. `TicketCode` accepts four digits and `Ticket.number` goes up to 9999. A ticket holds no personal data beyond the language of the person, which `Ticket.language` now says.
- The profile `ca-federal` 0.1.1 cites, for Thanksgiving Day, the standing proclamation of 31 January 1957 as an order of the Yukon Commissioner of 1957 recites it, in the web archive of Library and Archives Canada, instead of the home page of the Canada Gazette. It stays to be verified.
- The profile `ca-qc` 0.2.0 adds the rule `privacy-impact-assessment` from article 63.5 of the Québec access law, which its source now lists.
- The model imports release v0.2.0 of the data types model, release v0.3.0 of the decisions model, release v0.1.2 of the party model and release v0.3.0 of the applications model; their copies replace the files in `model/imports/` unchanged. `JurisdictionCode` and `ProfileSource` now come from the shared definitions of the data types model (DAT-090 to DAT-097): the code is the same, `ProfileSource.url` is now optional and `ProfileSource.date` any non-empty text, so a profile source that was valid stays valid.
- The `examples` job of the continuous integration installs its tools with the action `setup-example-tools` of `fpsot-org/GitHub-Actions`, and `examples/test-examples.sh` validates the examples and the profiles against the LinkML model. With `FPSOT_EXAMPLE_TOOLS=required`, which that action sets, a missing LinkML, rdflib or pyshacl fails the run instead of skipping a step.
- The pages cite applications v0.3.0, data types v0.2.0, decisions v0.3.0 and data models v0.1.2.
- The model is version 0.2.0.

### Added

- The comparison rows APT-096 and APT-097, in the baseline and for France: one appointment per pre-application number at the town halls connected to the coordination service of the ANTS, and no offense of reselling a public appointment, with the administrative measures that the ministry lists.
- Checks of a ticket past 999, of a notice that is `sent`, and of a legal time zone written by its link name, with 2 broken copies and 2 accepted copies in `examples/test-examples.sh`.
- APT-046 and the slot `AppointmentProfile.presumedReceipts` with the class `PresumedReceipt`: a profile may presume, where its law does, that a person received a notice on a channel after a period. A `sent` move notice on that channel then counts as received under APT-045 when the period ends before the start of the booking. No profile of this release sets one. The checks cite the source of each presumption and accept such a notice, with one accepted copy and three broken copies, one of them a padded four-digit ticket.
- `examples/test-examples.sh` lists `tzdata` among the tools that `FPSOT_EXAMPLE_TOOLS=required` asks for, so the case of a legal time zone written by its link name no longer skips quietly in CI.

### Fixed

- The slots and bookings page no longer cites the prison visits scheduler of England and Wales, whose repository is no longer published and has no archived copy.
- The archived copy of the Act respecting access to documents held by public bodies (A-2.1) is the capture of 2026-09-18: the later capture replays as a refused page.

## [0.1.0] - 2026-12-05

### Added

- Scope, conformance classes, legal status, owners of the parts and conformance APT-001 to APT-006: appointments, walk-in queues and waiting rooms of a public body, in any channel; the classes `service`, `front-end`, `waiting-room`, `profile` and `operator`; no claim that a booking, a queue or a policy meets a law; each part taken from the specification that owns it; pinned versions; suites that check output only.
- Jurisdiction profiles APT-010 to APT-014: profile files with sources marked read or to be verified; dated values and profile versions; no calendar, legal time zone, language rule, priority class, retention floor or no-show policy in the core; no slots when a value is missing; core defaults of no hold, a reminder about 48 hours before, a retention of three months after the outcome, a waitlist of three offers at most and one a day, a random order at a scheduled opening, one open booking per person or key, and no no-show consequence. Profiles `core`, `ca-federal` (Interpretation Act, Directive on Service and Digital, Official Languages Act and its regulations on communications, directive on official languages, Privacy Act and its regulations, Canadian Human Rights Act, Citizenship Act, Service Fees Act) and `ca-qc` (Loi d'interprétation, Loi sur le temps légal, Charte de la langue française, Loi sur l'administration publique, law on the ministry of Employment and Social Solidarity, law on the rights of disabled persons and the policy of 2006, access law, Loi sur l'administration financière, the regulation on the fees of the Highway Safety Code with the no-show policy of the road test, SGQRI 008 3.0) in `profiles/`.
- Services and availability APT-020 to APT-029: service points with their address, accessibility, the IANA zone of their own place and a public name that names no program when they offer a sensitive service; resources with one schedule and a capacity; service types as data; published service levels; recurring availability in local time with exceptions and closures on the holidays of the calendar, never on a calendar marked incomplete; no slot in a gap or an overlap of daylight time; local time, zone, instant and time zone database release on each slot and booking; a check of every future booking on a new release, with the resources checked again, a new calendar export, and a referral to a person when the kept time no longer exists or occurs twice; slots materialized within a planning horizon.
- Slots and bookings APT-030 to APT-039: five slot states; optional holds that warn and extend; atomic booking of every resource, with group slots that count once against each resource; idempotent requests and `If-Match`, extended to the `POST` operations; a re-check at confirm; eleven booking states and their moves with coded reasons, and the reasons that statistics of cancellations by persons leave out; reschedules that keep the reference, the calendar UID and the subject; duplicate rules and the application reference as key; references under APP-045 and APP-046 with no prefix.
- Outcomes APT-040 to APT-045: check-ins and an optional short check-in code; an outcome window and a grace period; no-shows that a person or a check-in rule declared by the service type records, and their reversal; the no-show policy as data, with what the law sets in the profile, and the excuse period, path, notice and timing in the terms of the service type; consequences only under that policy and decided by a person, never by a decision record alone, never after a cancellation by the body or on a failed reminder alone; an excuse deadline from the date of the no-show, blocks and abandonments only after it, no consequence after a move by the body that did not reach the person, and misses counted within a period.
- Queues and tickets APT-050 to APT-057: ten ticket states and their moves; tickets of a queue code and three digits, unique per place, queue and day, with no personal data; published queue codes without I and O; calls shown and announced with their counter, never by name, and without the queue name when the queue serves a sensitive service; priority classes, interleave and anti-starvation rules; transfers and rules applied; business events and published waits.
- Waiting room APT-060 to APT-066: a fairness rule published before the pre-queue; a random order at a scheduled opening, with one entry per keyed pseudonym; admission by rate with a cap; signed tokens without personal data, one session per person or key; an accessible queue page; no puzzle alone; a recorded and digested draw.
- Notifications and export APT-070 to APT-077: confirmations; reminders about 48 hours before that name a place by its public name and a time, never a sensitive program; notifications under APP-086 and APP-087; manage links that open one booking, expire, ask for a second factor for a non-transferable booking and never appear in a calendar file; iCalendar files with a stable random UID, a growing SEQUENCE, TZID times with VTIMEZONE, an ORGANIZER of the body, a manage page that holds no secret, STATUS:CANCELLED on a cancellation and no RRULE; optional JSCalendar, VAVAILABILITY and schema.org; four CloudEvents types with schemas in `registry/events/`.
- Personal data and language APT-080 to APT-085: a notice per field; a contact, a key and coded adjustments only; retention classes chosen by the condition that each class of a profile states; profiling off by default; views on a need to know; the chosen language carried to every message, call and ticket.
- Channels and alternatives APT-090 to APT-097: one store for every channel; a route that is not digital; no dead end when no slot is free; capped waitlists; plain lists of slots and typed dates; priority rebooking after a cancellation by the body; caps and non-transferable bookings that keep their subject across replacements; cancellation of bookings that breach the terms.
- Interfaces, handoffs and conformance APT-100 to APT-105.
- Informative pages on the alignment with GovStack Scheduler 1.0.1, FHIR R5, the iCalendar family, schema.org, RDV Service Public, the coordination interface of the French passport service, and queue and waiting-room systems; and on questions for counsel.
- The LinkML model `model/appointments.yaml`, which imports the data types, decisions, party and applications models.
- The state diagrams of a booking and of a ticket in `diagrams/`, in English and French.
- Synthetic examples in `examples/`: a passport-style booking tied to an application reference, with its calendar files, a reschedule and a reminder; a Québec service point east of the 63rd meridian, with a booking made before the clocks changed elsewhere and the re-validation of a new release of the time zone database; one booking that takes an agent, a step-free room and an interpreter; a day of walk-in tickets through call, recall, priority, transfer and service; a scheduled release with its fairness rule, random draw and signed admission tokens; two bookings that the body cancels, with priority rebooking; a no-show under the road-test policy of the Québec profile, and its reversal; a booking in Winnipeg whose instant moved when Manitoba stopped moving its clocks; and a group session. A check, its test of 144 broken copies and 6 accepted copies, and scenarios in English and French run in the `examples` job of the continuous integration.
- Comparison data with international rows and rows for Canada, Québec and France.
- How-to guide that takes a service through the specification.

### Known gaps

- The full text of the 2006 Québec policy on access to documents and services for disabled persons was not read; its three-channel rule is to be verified.
- The French order of 1 August 2023 and article R431-2 of the code on foreigners were read only through decision n° 502860 of the Conseil d'État, and are to be verified.
- Whether the 2012 federal directive on official languages is still the operative instrument after the 2023 amendments is to be verified.
- The calendars hold 2026 only, as in the applications profiles; the next release of each profile adds 2027.
- The federal profile holds no calendar of office closures: each body lists its closure days as exceptions, and the instrument that sets them for each office is to be verified.
- Some archived copies of the federal and Québec texts predate the text in force that was read, and no newer capture existed on 2026-12-05.
- A coordination interface across booking systems, keyed on the reference of an application, is informative only.
- The generated forms of the model under DMO-014 and DMO-015, and the `model/examples/` folder of DMO-017, are deferred to the conformance suite.

[Unreleased]: https://github.com/fpsot-org/fpsot-spec-appointments/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/fpsot-org/fpsot-spec-appointments/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/fpsot-org/fpsot-spec-appointments/releases/tag/v0.1.0
