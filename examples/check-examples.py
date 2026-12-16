# SPDX-License-Identifier: Apache-2.0
"""Checks the example files of the FPSOT appointments specification.

Usage: python3 -I examples/check-examples.py [ROOT]

ROOT is the repository root, by default the parent of this folder. The check reads
model/appointments.yaml with its imports, profiles/, registry/events/ and examples/. It needs the
Python standard library, PyYAML and tzdata (examples/requirements.txt). It reads the zones from the
tzdata package when it is installed, and otherwise from the time zone database of the system, and
fails when a slot or a booking records another release than the one that it loaded (DAT-033).

It runs three kinds of checks, and reports every failure with the rule it breaks.

- Schema checks: each file against its class of the LinkML model, through a small reader of the
  parts of LinkML that the model uses (inheritance, class slots and slot usage, required slots,
  ranges, types, patterns, enumerations, lists and closed classes). It is not a LinkML validator;
  examples/test-examples.sh also runs linkml-validate when it is installed. Events are checked
  against the JSON Schemas of their types, with a small reader of the keywords that they use.
- Integrity: every digest is SHA-256 and matches the bytes it covers (each calendar export, the
  order of a waiting room draw); no file names MD5 or SHA-1; each admission token verifies under
  the synthetic test key of its example.
- Structural checks of the rules: profiles cite their sources, date their holidays and give each
  no-show policy a legal basis among them; service points take a zone that the law on legal time
  of their profile allows, after resolving the links of the time zone database; service types name
  profiles, policies, retention classes and authorities that exist; availability closes on every
  holiday of its calendar; slots and bookings store local times with the zone of their service
  point and the instants that the zone gives, never in a gap
  or an overlap of daylight time, inside the opening hours and outside the exceptions; bookings
  move only along the table of APT-036, take every resource they need in one booking without
  passing any capacity, keep one open booking per key, link the application they serve, keep their
  reference, calendar UID and subject across a replacement, count only the changes of the person,
  and give a manage link that opens one booking, expires in time and asks for a second factor when
  the booking is non-transferable; group slots count once against each resource; no-shows are
  recorded by a person or a rule that the service type declares, after the end and the grace
  period, and reversed with a reason code; consequences follow a policy of the profile and the
  terms of the service type, are decided by a person, wait for the excuse deadline when they must,
  count the misses and never follow a move by the body that did not reach the person; retention
  classes follow the condition of their profile; notifications and reminders name a place by its
  public name and a time, never the program of a sensitive service, never ask for payment or data,
  and link only to the domains of the body; each calendar export has a stable random UID, a
  SEQUENCE that grows by one, TZID times with a matching VTIMEZONE that the check can read, an
  ORGANIZER of the body, STATUS:CANCELLED on a cancellation, no RRULE in the event, the reference
  and the manage page in its description and never the secret manage link; body cancellations are
  notified and offered rebooking on slots that nobody else took in time; tickets carry a queue
  code and a daily number unique per place, queue and day, no personal data, a counter on each
  call, a rule for each call out of arrival order, and a history that moves only along the table
  of APT-050, and sensitive queues are called without their name; waiting-room releases publish
  their fairness rule before the pre-queue, hold one entry per pseudonym, draw a random order at
  the opening and record its digest, admit by position, and sign tokens that bind one entry, hold
  no personal data and expire as declared; re-validations cover every future booking, refer a kept
  time that no longer exists, check the resources again and export the booking again; events hold
  no personal value; the English and French features match.
"""
import base64
import glob
import hashlib
import hmac
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
import zoneinfo
from zoneinfo import ZoneInfo

import yaml

BUILTIN = {"string", "integer", "boolean", "uri", "date", "datetime", "double", "float"}
URI = re.compile(r"^(https?://|mailto:|tel:)\S+$")
CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
CHECK_SYMBOLS = CROCKFORD + "*~$=U"
WEAK_DIGEST = re.compile(r"(?i)(md5|sha-?1)(?![0-9])")
SYNTHETIC_HOST = re.compile(r"(^|\.)(example\.(org|com|net)|[a-z0-9-]+\.example)$")

# Booking states (APT-035) and moves (APT-036).
OCCUPYING = {"held", "booked", "confirmed", "checked-in", "in-service", "fulfilled", "no-show"}
OPEN = {"held", "booked", "confirmed", "checked-in", "in-service"}
CANCELLED = {"cancelled-by-person", "cancelled-by-body"}
MOVES = {None: {"held", "booked"},
         "held": {"booked", "cancelled-by-person", "entered-in-error"},
         "booked": {"confirmed", "checked-in", "fulfilled", "no-show", "cancelled-by-person", "cancelled-by-body",
                    "rescheduled", "entered-in-error"},
         "confirmed": {"checked-in", "fulfilled", "no-show", "cancelled-by-person", "cancelled-by-body",
                       "rescheduled", "entered-in-error"},
         "checked-in": {"in-service", "fulfilled", "cancelled-by-body", "entered-in-error"},
         "in-service": {"fulfilled", "entered-in-error"},
         "no-show": {"fulfilled", "cancelled-by-person", "cancelled-by-body", "entered-in-error"},
         "fulfilled": set(), "cancelled-by-person": set(), "cancelled-by-body": set(), "rescheduled": set(),
         "entered-in-error": set()}
# Ticket moves (APT-050).
TICKET_MOVES = {None: {"issued"}, "issued": {"waiting", "cancelled"},
                "waiting": {"called", "cancelled", "expired", "transferred"},
                "called": {"called", "serving", "waiting", "on-hold", "no-show", "cancelled"},
                "serving": {"on-hold", "served", "transferred"},
                "on-hold": {"called", "waiting", "serving", "cancelled", "expired"},
                "no-show": {"waiting"},
                "served": set(), "cancelled": set(), "transferred": set(), "expired": set()}
AFTER_EXCUSE = {"rebooking-block", "lower-priority", "application-abandonment"}
# Reasons that statistics of cancellations by persons leave out (APT-036).
HELD_ENDS = {"hold-expired", "person-left"}
TOKEN_CLAIMS = {"aud", "sub", "jti", "iat", "nbf", "exp", "pos"}
WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

failures = []


def loaded_release():
    """The release of the time zone database that zoneinfo reads: the pinned tzdata package when it
    is installed, otherwise the version line of tzdata.zi in the system folder of zones."""
    try:
        import tzdata
        zoneinfo.reset_tzpath(to=[])
        return tzdata.IANA_VERSION
    except ImportError:
        pass
    for folder in zoneinfo.TZPATH:
        path = os.path.join(folder, "tzdata.zi")
        if os.path.isfile(path):
            first = open(path, encoding="utf-8").readline()
            m = re.match(r"#\s*version\s+(\S+)", first)
            if m:
                return m.group(1)
    return None


TZDB = loaded_release()


def fail(where, message, rule):
    failures.append(f"FAIL: {where}: {message} ({rule})")


def load(path):
    with open(path, encoding="utf-8") as f:
        if path.endswith((".yaml", ".yml")):
            return yaml.safe_load(f)
        return json.load(f)


def instant(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)


def utc(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def duration(s):
    """The ISO 8601 durations that the fixtures use: days, hours, minutes and seconds, and months."""
    m = re.fullmatch(r"P(?:(\d+)M)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?", s or "")
    if not m:
        return None
    mo, d, h, mi, se = (int(x) if x else 0 for x in m.groups())
    return timedelta(days=d + 31 * mo, hours=h, minutes=mi, seconds=se)


def zone(name):
    try:
        return ZoneInfo(name)
    except Exception:
        return None


def zone_links():
    """The links of the time zone database that zoneinfo reads, from the L lines of its tzdata.zi:
    the pinned tzdata package when it is installed, otherwise the system folder of zones."""
    text = None
    try:
        from importlib import resources
        text = resources.files("tzdata").joinpath("zoneinfo", "tzdata.zi").read_text(encoding="utf-8")
    except Exception:
        for folder in zoneinfo.TZPATH:
            path = os.path.join(folder, "tzdata.zi")
            if os.path.isfile(path):
                text = open(path, encoding="utf-8").read()
                break
    links = {}
    for line in (text or "").splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[0] == "L":
            links[parts[2]] = parts[1]
    return links


LINKS = zone_links()


def canonical(name):
    """The canonical name of a zone: a link name of the database counts as the zone it links to
    (DAT-031, DAT-032), such as America/Blanc-Sablon for America/Puerto_Rico."""
    seen = set()
    while name in LINKS and name not in seen:
        seen.add(name)
        name = LINKS[name]
    return name


def to_instant(zl):
    """The instant of a local date-time in its zone, and whether that local time is valid: it must
    exist (no gap of daylight time) and occur once (no overlap)."""
    tz = zone(zl.get("timeZone", ""))
    if tz is None:
        return None, False
    local = datetime.fromisoformat(zl["localDateTime"])
    a, b = local.replace(tzinfo=tz, fold=0), local.replace(tzinfo=tz, fold=1)
    ok = a.utcoffset() == b.utcoffset()
    round_trip = a.astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None) == local
    return utc(a), ok and round_trip


def reference_ok(ref):
    m = re.fullmatch(r"([0-9A-HJKMNP-TV-Z]{4})-([0-9A-HJKMNP-TV-Z]{4})-(.)", ref or "")
    if not m:
        return False
    v = 0
    for c in m.group(1) + m.group(2):
        v = v * 32 + CROCKFORD.index(c)
    return CHECK_SYMBOLS[v % 37] == m.group(3)


class Model:
    """The parts of a LinkML schema that the check reads."""

    def __init__(self, path):
        self.types, self.classes, self.enums, self.slots = {}, {}, {}, {}
        self.seen = set()
        self._read(path)

    def _read(self, path):
        path = os.path.normpath(path)
        if path in self.seen:
            return
        self.seen.add(path)
        schema = load(path)
        for imp in schema.get("imports") or []:
            if not imp.startswith("linkml:"):
                # LinkML resolves an import against the folder of the schema that imports it.
                self._read(os.path.join(os.path.dirname(path), imp + ".yaml"))
        for key, store in (("types", self.types), ("classes", self.classes), ("enums", self.enums),
                           ("slots", self.slots)):
            for name, spec in (schema.get(key) or {}).items():
                if name in store and store[name] != spec:
                    old, new = dict(store[name] or {}), dict(spec or {})
                    old.pop("description", None)
                    new.pop("description", None)
                    # Two imports may describe the same type in their own words; only a different
                    # definition is a conflict.
                    if old != new:
                        fail(path, f"{name} is defined twice, in this schema and in an import", "APT-004")
                store.setdefault(name, spec)

    def attrs(self, cls):
        chain, c = [], cls
        while c:
            chain.append(c)
            c = self.classes[c].get("is_a")
        merged = {}
        for c in reversed(chain):
            spec = self.classes[c]
            for name in spec.get("slots") or []:
                merged[name] = dict(self.slots.get(name) or {})
            for name, slot in (spec.get("attributes") or {}).items():
                merged[name] = dict(slot or {})
            for name, usage in (spec.get("slot_usage") or {}).items():
                merged.setdefault(name, {}).update(usage or {})
        return merged

    def identifier(self, cls):
        for slot in self.attrs(cls).values():
            if slot.get("identifier"):
                return slot
        return None

    def base(self, rng):
        patterns = []
        while rng not in BUILTIN:
            t = self.types[rng]
            if t.get("pattern"):
                patterns.append(t["pattern"])
            rng = t["typeof"]
        return rng, patterns

    def check(self, obj, cls, where, rule, path="$"):
        spec = self.classes[cls]
        if spec.get("class_uri") == "linkml:Any":
            return
        if not isinstance(obj, dict):
            fail(where, f"{path} must be an object of class {cls}", rule)
            return
        attrs = self.attrs(cls)
        for key in obj:
            if key not in attrs:
                fail(where, f"{path}.{key} is not a slot of {cls}", rule)
        for name, slot in attrs.items():
            if name not in obj:
                if slot.get("required") or slot.get("identifier"):
                    fail(where, f"{path}.{name} is required in {cls}", rule)
                continue
            value = obj[name]
            if slot.get("multivalued"):
                if not isinstance(value, list) or not value:
                    fail(where, f"{path}.{name} must be a list with at least one item", rule)
                    continue
                for i, item in enumerate(value):
                    self.value(item, slot, where, rule, f"{path}.{name}[{i}]")
            else:
                self.value(value, slot, where, rule, f"{path}.{name}")

    def value(self, v, slot, where, rule, path):
        rng = slot.get("range", "string")
        if rng in self.enums:
            if v not in (self.enums[rng].get("permissible_values") or {}):
                fail(where, f"{path} has {v!r}, which is not a value of {rng}", rule)
            return
        if rng in self.classes:
            ident = self.identifier(rng)
            if slot.get("inlined") or slot.get("inlined_as_list") or ident is None:
                self.check(v, rng, where, rule, path)
            else:
                self.value(v, ident, where, rule, path)
            return
        base, patterns = self.base(rng)
        if slot.get("pattern"):
            patterns.append(slot["pattern"])
        ok = {"integer": isinstance(v, int) and not isinstance(v, bool),
              "boolean": isinstance(v, bool),
              "double": isinstance(v, (int, float)) and not isinstance(v, bool),
              "uri": isinstance(v, str) and bool(URI.match(v))}.get(base, isinstance(v, str))
        if not ok:
            fail(where, f"{path} has {v!r}, which is not a {rng}", rule)
            return
        for p in patterns:
            if isinstance(v, str) and not re.search(p, v):
                fail(where, f"{path} has {v!r}, which does not match the pattern of {rng}", rule)
        if "minimum_value" in slot and v < slot["minimum_value"]:
            fail(where, f"{path} is below {slot['minimum_value']}", rule)
        if "maximum_value" in slot and v > slot["maximum_value"]:
            fail(where, f"{path} is above {slot['maximum_value']}", rule)


def json_schema_check(value, schema, where, path, rule):
    """The keywords that the event schemas use."""
    t = schema.get("type")
    kinds = {"object": dict, "string": str, "array": list, "boolean": bool}
    if t == "integer":
        if not isinstance(value, int) or isinstance(value, bool):
            fail(where, f"{path} must be an integer", rule)
        return
    if t in kinds and not isinstance(value, kinds[t]):
        fail(where, f"{path} must be of type {t}", rule)
        return
    if "enum" in schema and value not in schema["enum"]:
        fail(where, f"{path} has {value!r}, which the schema does not allow", rule)
    if "pattern" in schema and isinstance(value, str) and not re.search(schema["pattern"], value):
        fail(where, f"{path} does not match the pattern of the schema", rule)
    if t == "object":
        for k in schema.get("required") or []:
            if k not in value:
                fail(where, f"{path}.{k} is required by the schema", rule)
        for k, v in value.items():
            if k in (schema.get("properties") or {}):
                json_schema_check(v, schema["properties"][k], where, f"{path}.{k}", rule)
            elif schema.get("additionalProperties") is False:
                fail(where, f"{path}.{k} is not allowed by the schema", rule)


# ---------------------------------------------------------------------------------------------
# Profiles


def check_profiles(model, root):
    profiles = {}
    for path in sorted(glob.glob(os.path.join(root, "profiles", "*.yaml"))):
        where = os.path.relpath(path, root)
        p = load(path)
        model.check(p, "AppointmentProfile", where, "APT-010")
        profiles[p.get("code")] = p
        ids = {s.get("id") for s in p.get("sources") or []}
        if p.get("code") != "core" and not ids:
            fail(where, "a jurisdiction profile lists its sources", "APT-010")
        for s in p.get("sources") or []:
            if s.get("verification") == "read" and not s.get("date"):
                fail(where, f"source {s.get('id')} is read, so it states the date of the text in force", "APT-010")

        def cites(sid, what):
            if sid not in ids:
                fail(where, f"{what} cites {sid}, which is not a source of the profile", "APT-011")

        for c in p.get("calendars") or []:
            for sid in c.get("sourceIds") or []:
                cites(sid, f"calendar {c.get('code')}")
            val = c.get("validity") or {}
            for h in c.get("holidays") or []:
                cites(h.get("sourceId"), f"holiday {h.get('date')}")
                if not (val.get("start", "") <= h.get("date", "") < val.get("end", "9999")):
                    fail(where, f"holiday {h.get('date')} lies outside the validity of calendar {c.get('code')}", "APT-011")
        for z in p.get("legalTimeZones") or []:
            cites(z.get("sourceId"), f"legal time zone {z.get('timeZone')}")
            tz = zone(z.get("timeZone", ""))
            if tz is None:
                fail(where, f"{z.get('timeZone')} is not a zone of the time zone database", "DAT-030")
        for key in ("languageRules", "priorityClasses"):
            for r in p.get(key) or []:
                cites(r.get("sourceId"), f"{key} {r.get('code')}")
        for r in p.get("retentionClasses") or []:
            if p.get("code") != "core":
                cites(r.get("sourceId"), f"retention class {r.get('code')}")
        for pol in p.get("noShowPolicies") or []:
            if pol.get("legalBasis") not in ids:
                fail(where, f"no-show policy {pol.get('code')} names no legal basis among the sources of the profile", "APT-043")
            if pol.get("consequence") == "fee" and not pol.get("feeItem"):
                fail(where, f"no-show policy {pol.get('code')} charges a fee without a fee item of the fees specification", "APT-043, APT-101")
            if pol.get("missesBeforeConsequence", 1) > 1 and not pol.get("countingPeriod"):
                fail(where, f"no-show policy {pol.get('code')} counts several misses without a counting period", "APT-043")
        for r in p.get("rules") or []:
            for sid in r.get("sourceIds") or []:
                cites(sid, f"rule {r.get('code')}")
        for r in p.get("presumedReceipts") or []:
            cites(r.get("sourceId"), f"presumed receipt on {r.get('channel')}")
    core = profiles.get("core")
    if not core or not core.get("defaults"):
        fail("profiles/core.yaml", "the core profile sets the defaults", "APT-014")
    else:
        d = core["defaults"]
        if d.get("holdPolicy") != "none":
            fail("profiles/core.yaml", "the default is no hold, with a re-check at confirm", "APT-014, APT-031")
        if d.get("noShowConsequence") != "none":
            fail("profiles/core.yaml", "the default no-show consequence is none", "APT-014, APT-043")
        if d.get("scheduledReleaseMode") != "random-at-opening":
            fail("profiles/core.yaml", "a scheduled release draws a random order at its opening", "APT-014, APT-061")
    for p in profiles.values():
        for z in p.get("languageRules") or []:
            pass
    return profiles


# ---------------------------------------------------------------------------------------------
# One example file


class Ctx:
    def __init__(self, where, folder, doc, profiles):
        self.where, self.folder, self.doc, self.profiles = where, folder, doc, profiles
        self.by_id = {}
        for key, items in doc.items():
            for x in items or []:
                if isinstance(x, dict) and "id" in x:
                    self.by_id[x["id"]] = x
        self.sp = {x["id"]: x for x in doc.get("servicePoints") or []}
        self.res = {x["id"]: x for x in doc.get("resources") or []}
        self.st = {x["code"]: x for x in doc.get("serviceTypes") or []}
        self.av = {x["id"]: x for x in doc.get("availabilities") or []}
        self.slots = {x["id"]: x for x in doc.get("slots") or []}
        self.bookings = {x["id"]: x for x in doc.get("bookings") or []}
        self.notes = doc.get("notifications") or []
        self.exports = doc.get("calendarExports") or []
        self.queues = {(x["servicePointId"], x["code"]): x for x in doc.get("queues") or []}

    def profile_items(self, codes, key):
        out = []
        for c in codes or []:
            p = self.profiles.get(c)
            if p is None:
                fail(self.where, f"profile {c} does not exist in profiles/", "APT-010")
                continue
            out += [(c, x) for x in p.get(key) or []]
        return out


def check_service_points(c):
    for sp in c.sp.values():
        w = f"{c.where}: service point {sp.get('code')}"
        if "core" not in (sp.get("profiles") or []):
            fail(w, "names the core profile", "APT-010")
        if sp.get("kind") == "place" and not sp.get("address"):
            fail(w, "is a place, so it gives its address", "APT-020")
        if sp.get("kind") == "virtual" and not sp.get("conferenceUri"):
            fail(w, "is virtual, so it gives where the person joins", "APT-020")
        if zone(sp.get("timeZone", "")) is None:
            fail(w, f"{sp.get('timeZone')} is not a zone of the time zone database", "APT-020, DAT-030")
        sensitive = [st for st in c.st.values() if sp["id"] in (st.get("servicePoints") or []) and st.get("sensitive", True)]
        for lang, pub in (sp.get("publicName") or {}).items():
            for st in sensitive:
                for title in (st.get("title") or {}).values():
                    if title.lower() in pub.lower():
                        fail(w, f"its public name names the program {title!r} of a sensitive service", "APT-020")
        legal = c.profile_items(sp.get("profiles"), "legalTimeZones")
        if legal and canonical(sp.get("timeZone")) not in {canonical(z["timeZone"]) for _, z in legal}:
            fail(w, f"its zone {sp.get('timeZone')} is none of the legal time zones of its profiles", "APT-012, APT-020")


def check_service_types(c):
    for st in c.st.values():
        w = f"{c.where}: service type {st.get('code')}"
        if "core" not in (st.get("profiles") or []):
            fail(w, "names the core profile", "APT-010")
        for spid in st.get("servicePoints") or []:
            if spid not in c.sp:
                fail(w, f"names the service point {spid}, which does not exist", "APT-022")
        if st.get("holdPolicy") == "hold" and not st.get("holdDuration"):
            fail(w, "holds slots, so it declares the hold duration", "APT-031")
        if st.get("holdEssential") and not st.get("holdEssentialReason"):
            fail(w, "declares its hold limit essential, so it says why", "APT-031")
        dr = st.get("duplicateRule") or {}
        if dr.get("scope") == "deduplication-key" and not dr.get("keyKind"):
            fail(w, "counts bookings by key, so it names the kind of key", "APT-038")
        if st.get("linkedToApplication") and dr.get("keyKind") != "application-reference":
            fail(w, "serves applications, so it counts open bookings by the application reference", "APT-038")
        ret = {r["code"] for _, r in c.profile_items(st.get("profiles"), "retentionClasses")}
        if st.get("retentionClass") not in ret:
            fail(w, f"its retention class {st.get('retentionClass')} is not a class of its profiles", "APT-082")
        sources = set()
        for code in st.get("profiles") or []:
            sources |= {s["id"] for s in (c.profiles.get(code) or {}).get("sources") or []}
        for f in st.get("dataCollected") or []:
            if f.get("retentionClass") not in ret:
                fail(w, f"field {f.get('field')} names the retention class {f.get('retentionClass')}, which its profiles lack", "APT-080, APT-082")
            if f.get("authority") not in sources:
                fail(w, f"field {f.get('field')} names the authority {f.get('authority')}, which is not a source of its profiles", "APT-080")
            if f.get("category") == "program-need" and f.get("mandatory") is None:
                fail(w, f"field {f.get('field')} states whether it is mandatory", "APT-080")
        if st.get("noShowPolicy"):
            pols = {p["code"]: p for _, p in c.profile_items(st.get("profiles"), "noShowPolicies")}
            pol = pols.get(st["noShowPolicy"])
            terms = st.get("noShowTerms")
            if pol is None:
                fail(w, f"its no-show policy {st['noShowPolicy']} is not a policy of its profiles", "APT-043")
            elif not terms:
                fail(w, "names a no-show policy without the terms of its program", "APT-043")
            else:
                for k in ("excusePeriod", "excusePath", "noticeTemplate"):
                    if pol.get(k) is not None and terms.get(k) != pol[k]:
                        fail(w, f"its {k} differs from the {k} that its policy takes from the law", "APT-043")
                if pol.get("consequence") in AFTER_EXCUSE and terms.get("timing") != "after-excuse-period":
                    fail(w, f"applies a {pol.get('consequence')} before the excuse period ends", "APT-045")
        codes = [r.get("code") for r in st.get("checkInRules") or []]
        if len(codes) != len(set(codes)):
            fail(w, "declares two check-in rules with one code", "APT-041")
        page = re.sub(r"^https://([^/]+)/.*$", r"\1", st.get("managePageUri", ""))
        if page not in (st.get("manageDomains") or []):
            fail(w, "its manage page is not on a domain of the body", "APT-073")
        for d in st.get("manageDomains") or []:
            if not SYNTHETIC_HOST.search(d):
                fail(w, f"the domain {d} is not reserved for documentation", "APT-103")
        if not SYNTHETIC_HOST.search(re.sub(r"^https?://([^/]+).*$", r"\1", (st.get("serviceLevels") or {}).get("publishedUri", ""))):
            fail(w, "publishes its service levels on a domain that is not reserved for documentation", "APT-103")


def check_availability(c):
    for av in c.av.values():
        w = f"{c.where}: availability {av.get('id')}"
        sp = c.sp.get(av.get("servicePointId"))
        r = c.res.get(av.get("resourceId"))
        if sp is None or r is None:
            fail(w, "names a service point and a resource that exist", "APT-025")
            continue
        if r.get("servicePointId") != sp["id"]:
            fail(w, "names a resource of another service point", "APT-021")
        if av.get("timeZone") != sp.get("timeZone"):
            fail(w, f"uses the zone {av.get('timeZone')}, not the zone {sp.get('timeZone')} of its service point", "APT-025")
        cal = None
        if av.get("calendar"):
            for _, cr in c.profile_items(sp.get("profiles"), "calendars"):
                if cr["code"] == av["calendar"]:
                    cal = cr
            if cal is None:
                fail(w, f"names the calendar {av['calendar']}, which no profile of its service point holds", "APT-025, APP-055")
            elif cal.get("complete") is False:
                fail(w, f"closes on the calendar {av['calendar']}, which its profile marks incomplete", "APT-013, APT-025")
        if cal:
            days = {wd for rule in av.get("rules") or [] for wd in rule.get("weekdays") or []}
            closed = {e["date"] for e in av.get("exceptions") or [] if "start" not in e}
            val = av.get("validity") or {}
            for h in cal.get("holidays") or []:
                d = date.fromisoformat(h["date"])
                if val.get("start", "") <= h["date"] < val.get("end", "9999") and WEEKDAYS[d.weekday()] in days \
                        and h["date"] not in closed:
                    fail(w, f"opens on the holiday {h['date']} of its calendar", "APT-025")
            if val.get("end", "9999") > (cal.get("validity") or {}).get("end", "0000"):
                fail(w, "runs past the end of its calendar, a missing value", "APT-013")
            for wd in cal.get("weeklyHolidays") or []:
                if wd in days:
                    fail(w, f"opens on {wd}, a weekly holiday of its calendar", "APT-025")


def within_hours(c, s):
    av = c.av.get(s.get("availabilityId"))
    if not av:
        return False
    ls = datetime.fromisoformat(s["start"]["localDateTime"])
    le = datetime.fromisoformat(s["end"]["localDateTime"])
    day = ls.date().isoformat()
    val = av.get("validity") or {}
    if not (val.get("start", "") <= day < val.get("end", "9999")):
        return False
    for e in av.get("exceptions") or []:
        if e["date"] == day:
            if "start" not in e:
                return False
            es = datetime.fromisoformat(f"{day}T{e['start']}")
            ee = datetime.fromisoformat(f"{day}T{e['end']}")
            if ls < ee and es < le:
                return False
    for rule in av.get("rules") or []:
        if WEEKDAYS[ls.weekday()] in rule.get("weekdays", []):
            rs = datetime.fromisoformat(f"{day}T{rule['start']}")
            re_ = datetime.fromisoformat(f"{day}T{rule['end']}")
            if rs <= ls and le <= re_:
                return True
    return False


def check_times(c, w, x, sp, rule):
    if x.get("tzdbRelease") != TZDB:
        fail(w, f"records the release {x.get('tzdbRelease')}, but the check loaded {TZDB}, so its instants cannot be checked", "APT-027, DAT-033")
    for key, inst in (("start", "startAt"), ("end", "endAt")):
        zl = x.get(key) or {}
        if sp and zl.get("timeZone") != sp.get("timeZone"):
            fail(w, f"its {key} uses the zone {zl.get('timeZone')}, not the zone {sp.get('timeZone')} of its service point", "APT-020, APT-027")
        got, ok = to_instant(zl)
        if not ok:
            fail(w, f"its local {key} {zl.get('localDateTime')} falls in a gap or an overlap of daylight time", "APT-026")
        if got != x.get(inst):
            fail(w, f"its {inst} {x.get(inst)} is not the instant of its local {key} in {zl.get('timeZone')} ({got})", rule)


def check_slots(c):
    for s in c.slots.values():
        w = f"{c.where}: slot {s.get('id')}"
        sp = c.sp.get(s.get("servicePointId"))
        st = c.st.get(s.get("serviceType"))
        av = c.av.get(s.get("availabilityId"))
        check_times(c, w, s, sp, "APT-027")
        if st and instant(s["endAt"]) - instant(s["startAt"]) != duration(st.get("duration")):
            fail(w, f"lasts another time than the duration {st.get('duration')} of its service type", "APT-022")
        if av and av.get("resourceId") not in (s.get("resourceIds") or []):
            fail(w, "does not take the resource of its availability", "APT-029")
        for rid in s.get("resourceIds") or []:
            r = c.res.get(rid)
            if r is None or r.get("servicePointId") != s.get("servicePointId"):
                fail(w, f"takes the resource {rid}, which is not a resource of its service point", "APT-032")
        if s.get("state") not in ("removed", "blocked") and not within_hours(c, s):
            fail(w, "lies outside the opening hours of its availability, or on an exception", "APT-025")
        if st and s.get("capacity") != st.get("capacityPerSlot"):
            fail(w, f"has the capacity {s.get('capacity')}, not the capacity per slot of its service type", "APT-022, APT-032")
        if s.get("state") == "held" and not s.get("holdExpiresAt"):
            fail(w, "is held without an expiry", "APT-031")
        if s.get("state") in ("removed", "blocked") and not s.get("removedReason"):
            fail(w, f"is {s.get('state')} without a reason code", "APT-030")


def actor_ok(c, w, a, subject, rule):
    if a.get("role") in ("applicant", "representative", "staff") and not a.get("authorityCheckedAt"):
        fail(w, "records an act of a person without a check of its authority", "APT-096, APP-070")
    if a.get("role") == "applicant" and a.get("actingPartyId") != subject:
        fail(w, "records an act of someone who is neither the subject nor a recorded representative", "APT-096")
    if a.get("role") == "representative" and not a.get("representationId"):
        fail(w, "records an act of a representative without the representation it rests on", "APT-096, APP-070")
    if a.get("subjectPartyId") != subject:
        fail(w, "records an act for another subject than the booking", rule)


def check_bookings(c):
    st_by = c.st
    # Replacement chains (APT-037, APT-095).
    replaced_by = {}
    for b in c.bookings.values():
        if b.get("replaces"):
            replaced_by[b["replaces"]] = b
    for b in c.bookings.values():
        w = f"{c.where}: booking {b.get('reference')} ({b.get('id')})"
        st = st_by.get(b.get("serviceType"))
        sp = c.sp.get(b.get("servicePointId"))
        if st is None:
            fail(w, f"names the service type {b.get('serviceType')}, which does not exist", "APT-022")
            continue
        if not reference_ok(b.get("reference")):
            fail(w, "its reference has no valid check character or is not in the form of APP-045", "APT-039, APP-045")
        check_times(c, w, b, sp, "APT-027")
        slots = [c.slots.get(sid) for sid in b.get("slotIds") or []]
        if any(s is None for s in slots):
            fail(w, "names a slot that does not exist", "APT-032")
            slots = [s for s in slots if s]
        if slots:
            if slots[0]["start"] != b.get("start") or slots[-1]["end"] != b.get("end"):
                fail(w, "starts or ends at another time than its slots", "APT-027")
        hist = b.get("stateHistory") or []
        prev = None
        for i, h in enumerate(hist):
            if h.get("state") not in MOVES.get(prev, set()):
                fail(w, f"moves from {prev} to {h.get('state')}, which the table does not allow", "APT-036")
            if i and h.get("at", "") < hist[i - 1].get("at", ""):
                fail(w, "its history is not in order", "APT-036")
            actor_ok(c, w, h.get("actor") or {}, b.get("subjectPartyId"), "APT-036")
            if prev == "held" and h.get("state") == "cancelled-by-person" and h.get("reason") not in HELD_ENDS:
                fail(w, "ends its hold as a cancellation by the person without the reason hold-expired or person-left", "APT-036")
            if prev == "no-show" and h.get("state") == "cancelled-by-person" and h.get("reason") != "excused-after-no-show":
                fail(w, "reverses its no-show to a cancellation by the person without the reason excused-after-no-show", "APT-036")
            prev = h.get("state")
        if hist and b.get("state") != hist[-1].get("state"):
            fail(w, f"its state {b.get('state')} is not the last state of its history", "APT-036")
        if b.get("channel") not in (st.get("channels") or []):
            fail(w, f"was made through {b.get('channel')}, which its service type does not offer", "APT-023")
        classes = {r.get("appliesTo"): r["code"] for _, r in c.profile_items(st.get("profiles"), "retentionClasses")}
        want = st.get("retentionClass")
        if st.get("linkedToApplication") and "linked-application" in classes:
            want = classes["linked-application"]
            if st.get("retentionClass") != want:
                fail(w, f"serves an application, yet its service type keeps it in {st.get('retentionClass')}, not in {want}", "APT-082")
        if b.get("consequences") and "consequence-applied" in classes:
            want = classes["consequence-applied"]
        if b.get("retentionClass") != want:
            fail(w, f"keeps the retention class {b.get('retentionClass')}, not the class {want} that its profiles give it", "APT-082")
        if b.get("nonTransferable") != st.get("nonTransferable"):
            fail(w, "does not copy the non-transferable flag of its service type", "APT-096")
        if st.get("checkInCode") and not b.get("checkInCode"):
            fail(w, "has no check-in code, which its service type asks for", "APT-040")
        if b.get("checkInCode") and b.get("checkInCode") in (b.get("reference") or "").replace("-", ""):
            fail(w, "its check-in code is part of its reference", "APT-040")
        # Language (APT-085).
        rules = [r for _, r in c.profile_items(st.get("profiles"), "languageRules") if r.get("appliesTo") == "any"]
        match = [r for r in rules if r["code"] == b.get("languageBasis")]
        if not match:
            fail(w, f"its language basis {b.get('languageBasis')} is not a language rule of its profiles", "APT-085")
        elif match[0]["language"] != b.get("language"):
            fail(w, f"its language {b.get('language')} is not the language of the rule {b.get('languageBasis')}", "APT-085")
        # Resources and adjustments (APT-032, APT-081).
        took = [c.res.get(rid) for rid in b.get("resourceIds") or []]
        took = [r for r in took if r]
        free = list(took)
        for req in st.get("requiredResources") or []:
            if req.get("whenAdjustment") and req["whenAdjustment"] not in (b.get("adjustments") or []):
                continue
            for _ in range(req.get("count", 1)):
                pick = [r for r in free if r["kind"] == req["kind"] and
                        (not req.get("provides") or req["provides"] in (r.get("provides") or []))]
                if not pick:
                    what = req["kind"] + (f" that provides {req['provides']}" if req.get("provides") else "")
                    fail(w, f"does not take a {what}, which its service type needs", "APT-032, APT-081")
                    break
                free.remove(pick[0])
        for adj in b.get("adjustments") or []:
            if not any(adj in (r.get("provides") or []) for r in took):
                fail(w, f"asks for the adjustment {adj}, which no resource that it takes provides", "APT-032, APT-081")
        for s in slots:
            for rid in b.get("resourceIds") or []:
                if rid not in (s.get("resourceIds") or []):
                    fail(w, f"takes the resource {rid} outside its slot", "APT-032")
            if b.get("state") in OPEN and s.get("state") not in ("busy", "held"):
                fail(w, f"is open while its slot is {s.get('state')}", "APT-030, APT-032")
        # Application link and duplicates (APT-038).
        if st.get("linkedToApplication"):
            if not b.get("applicationReference"):
                fail(w, "serves an application without its reference", "APT-038")
            elif (b.get("deduplicationKey") or {}).get("value") != b.get("applicationReference"):
                fail(w, "does not use the application reference as its key", "APT-038")
            if b.get("applicationReference") == b.get("reference"):
                fail(w, "replaces the application reference with its own", "APT-038")
        # Replacement (APT-037, APT-095).
        if b.get("replaces"):
            old = c.bookings.get(b["replaces"])
            if old is None:
                fail(w, "replaces a booking that does not exist", "APT-037")
            else:
                if old.get("state") == "rescheduled":
                    if b.get("changeCount") != old.get("changeCount", 0) + 1:
                        fail(w, "does not count the reschedule as one change of the person", "APT-096")
                elif old.get("state") == "cancelled-by-body":
                    if not b.get("priorityRebooking"):
                        fail(w, "replaces a booking that the body cancelled without the priority rebooking", "APT-095")
                    if b.get("changeCount") != old.get("changeCount", 0):
                        fail(w, "counts a change that the body made against the person", "APT-095, APT-096")
                else:
                    fail(w, f"replaces a booking in the state {old.get('state')}", "APT-037")
                if old.get("reference") != b.get("reference"):
                    fail(w, "does not keep the reference of the booking it replaces", "APT-037")
                if old.get("subjectPartyId") != b.get("subjectPartyId"):
                    fail(w, "does not keep the subject of the booking it replaces", "APT-037, APT-096")
                if old.get("calendarUid") != b.get("calendarUid"):
                    fail(w, "does not keep the calendar UID of the booking it replaces", "APT-037, APT-075")
                end_old = (old.get("stateHistory") or [{}])[-1].get("at", "")
                if old.get("manageLink", {}).get("expiresAt", "") > max(end_old, b.get("createdAt", "")):
                    fail(w, "leaves the manage link of the booking it replaces working", "APT-073")
        if st.get("maxChangesPerBooking") is not None and b.get("changeCount", 0) > st["maxChangesPerBooking"]:
            fail(w, f"has {b.get('changeCount')} changes, more than the {st['maxChangesPerBooking']} of its service type", "APT-096")
        if b.get("priorityRebooking") and not b.get("rebookingOfferId"):
            fail(w, "uses a priority rebooking without its offer", "APT-095")
        # Manage link (APT-073).
        ml = b.get("manageLink") or {}
        host = re.sub(r"^https://([^/]+)/.*$", r"\1", ml.get("uri", ""))
        if host not in (st.get("manageDomains") or []):
            fail(w, f"its manage link points to {host}, not to a domain of the body", "APT-073, APP-086")
        limit = instant(b["endAt"]) + (duration(st.get("outcomeWindow")) or timedelta())
        if ml.get("expiresAt") and instant(ml["expiresAt"]) > limit:
            fail(w, "its manage link outlives the outcome window", "APT-073")
        if b.get("nonTransferable") and ml.get("secondFactor") is not True:
            fail(w, "is non-transferable, yet its manage link changes or cancels it without a second factor", "APT-073, APT-096")
        others = [o for o in c.bookings.values() if o is not b and o.get("manageLink", {}).get("uri") == ml.get("uri")]
        if others:
            fail(w, "shares its manage link with another booking", "APT-073")
        if b.get("calendarUid") and not re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", b["calendarUid"]):
            fail(w, "its calendar UID is not a random UUID", "APT-074")
        # Check-in (APT-040).
        states = [h.get("state") for h in hist]
        if "checked-in" in states and not b.get("checkIn"):
            fail(w, "was checked in without a check-in record", "APT-040")
        # No-show (APT-041, APT-042).
        ns = b.get("noShow")
        if "no-show" in states:
            if not ns:
                fail(w, "is a no-show without a no-show record", "APT-042")
            else:
                h = hist[states.index("no-show")]
                a = ns.get("actor") or {}
                declared = {r.get("code") for r in st.get("checkInRules") or []}
                if a.get("role") == "service" and not h.get("ruleApplied"):
                    fail(w, "was recorded as a no-show by the service without a declared check-in rule", "APT-041, APT-042")
                elif a.get("role") == "service" and h.get("ruleApplied") not in declared:
                    fail(w, f"was recorded as a no-show under {h.get('ruleApplied')}, which is not a check-in rule that its service type declares", "APT-041, APT-042")
                if a.get("role") not in ("staff", "service"):
                    fail(w, "was recorded as a no-show by someone other than staff or the service", "APT-042")
                grace = instant(b["startAt"]) + (duration(st.get("gracePeriod")) or timedelta())
                if ns.get("graceEndedAt") != utc(grace):
                    fail(w, "its grace period does not end at the start plus the grace period of its service type", "APT-041")
                if ns.get("recordedAt", "") < b.get("endAt", "") or ns.get("recordedAt", "") < utc(grace):
                    fail(w, "was recorded as a no-show before its end and its grace period", "APT-041")
                if h.get("at") != ns.get("recordedAt"):
                    fail(w, "its history and its no-show record disagree on when", "APT-042")
                rev = ns.get("reversal")
                if rev:
                    if rev.get("newState") not in ("fulfilled", "cancelled-by-person", "cancelled-by-body"):
                        fail(w, f"reverses its no-show to {rev.get('newState')}", "APT-042")
                    nxt = hist[states.index("no-show") + 1] if states.index("no-show") + 1 < len(hist) else {}
                    if nxt.get("state") != rev.get("newState") or nxt.get("at") != rev.get("at"):
                        fail(w, "its history does not show the reversal of its no-show", "APT-042")
        elif ns:
            fail(w, "has a no-show record without the no-show state", "APT-042")
        check_consequences(c, w, b, st)
    # Capacity (APT-032): the bookings of one slot within its capacity, and the slots that overlap on
    # a resource, buffers included, within the capacity of the resource; a group slot counts once.
    per_slot, spans = {}, {}
    for b in c.bookings.values():
        if b.get("state") not in OCCUPYING:
            continue
        st = st_by.get(b.get("serviceType")) or {}
        s = instant(b["startAt"]) - (duration(st.get("bufferBefore")) or timedelta())
        e = instant(b["endAt"]) + (duration(st.get("bufferAfter")) or timedelta())
        key = tuple(sorted(b.get("slotIds") or [b["id"]]))
        per_slot.setdefault(key, []).append(b)
        for rid in b.get("resourceIds") or []:
            spans.setdefault(rid, {})[key] = (s, e, b)
    for key, bs in per_slot.items():
        cap = min((c.slots.get(sid) or {}).get("capacity", 1) for sid in key) if all(sid in c.slots for sid in key) else 1
        if len(bs) > cap:
            fail(f"{c.where}: slot {key[0]}", f"{len(bs)} bookings take it, more than its capacity {cap}", "APT-022, APT-032")
    for rid, by_slot in spans.items():
        cap = (c.res.get(rid) or {}).get("capacity", 1)
        items = list(by_slot.values())
        for s, e, b in items:
            overlap = [x for x in items if x[0] < e and s < x[1]]
            if len(overlap) > cap:
                fail(f"{c.where}: resource {(c.res.get(rid) or {}).get('code')}",
                     f"{len(overlap)} slots overlap with that of booking {b.get('reference')}, more than its capacity {cap}", "APT-032")
                break
    # Open bookings per key (APT-038).
    for st in st_by.values():
        dr = st.get("duplicateRule") or {}
        counts = {}
        for b in c.bookings.values():
            if b.get("serviceType") != st["code"] or b.get("state") not in OPEN:
                continue
            key = (b.get("deduplicationKey") or {}).get("value") if dr.get("scope") == "deduplication-key" \
                else b.get("subjectPartyId")
            counts[key] = counts.get(key, 0) + 1
        for key, n in counts.items():
            if n > dr.get("maxOpen", 1):
                fail(f"{c.where}: service type {st['code']}", f"{n} open bookings share one key, more than {dr.get('maxOpen', 1)}", "APT-038")
    # References are shared only along a replacement (APT-037, APT-039).
    by_ref = {}
    for b in c.bookings.values():
        by_ref.setdefault(b.get("reference"), []).append(b)
    for r, bs in by_ref.items():
        if len(bs) > 1:
            ids = {b["id"] for b in bs}
            linked = sum(1 for b in bs if b.get("replaces") in ids)
            if linked != len(bs) - 1:
                fail(f"{c.where}: reference {r}", "names two bookings that are not one chain of replacements", "APT-037, APT-039")


def check_consequences(c, w, b, st):
    for k in b.get("consequences") or []:
        pols = {p["code"]: p for _, p in c.profile_items(st.get("profiles"), "noShowPolicies")}
        pol = pols.get(k.get("policy"))
        if pol is None or k.get("policy") != st.get("noShowPolicy"):
            fail(w, f"applies a consequence under {k.get('policy')}, which is not the no-show policy of its service type", "APT-043, APT-044")
            continue
        if k.get("kind") != pol.get("consequence") or k.get("policyVersion") != pol.get("version"):
            fail(w, "applies another consequence or version than its policy", "APT-044")
        ns = b.get("noShow")
        if not ns:
            fail(w, "has a consequence without a no-show", "APT-044")
            continue
        if any(h.get("state") == "cancelled-by-body" for h in b.get("stateHistory") or []):
            fail(w, "has a consequence after a cancellation by the body", "APT-044")
        if k.get("decidedAt", "") < ns.get("recordedAt", ""):
            fail(w, "applies its consequence before the no-show was recorded", "APT-044")
        a = k.get("actor") or {}
        if a.get("role") != "staff" or not a.get("actingPartyId"):
            # A decision record alone is not a person: its degree of automation can be fully-automated (DEC-060).
            fail(w, "applies its consequence without a person who decides it", "APT-044")
        note = next((n for n in c.notes if n["id"] == k.get("noticeId")), None)
        if note is None or note.get("kind") != "no-show-notice" or note.get("bookingId") != b["id"]:
            fail(w, "applies its consequence without a notice to the person", "APT-044")
        terms = st.get("noShowTerms") or {}
        tz = zone(b["start"]["timeZone"])
        local = instant(ns["recordedAt"]).astimezone(tz).date()
        want = (local + (duration(terms.get("excusePeriod")) or timedelta())).isoformat()
        if k.get("excuseDeadline") != want:
            fail(w, f"its excuse deadline {k.get('excuseDeadline')} is not the date of the no-show plus the excuse period ({want})", "APT-043, APT-045")
        decided = instant(k["decidedAt"]).astimezone(tz).date().isoformat()
        if (k.get("kind") in AFTER_EXCUSE or terms.get("timing") == "after-excuse-period") and decided <= k.get("excuseDeadline", ""):
            fail(w, "applies its consequence before its excuse deadline has passed", "APT-045")
        if terms.get("timing") == "after-excuse-period":
            told = [n for n in c.notes if n.get("bookingId") == b["id"] and n.get("kind") == "no-show-notice"
                    and n.get("sentAt", "") >= ns.get("recordedAt", "") and n.get("sentAt", "")[:10] <= k.get("excuseDeadline", "")]
            if not told:
                fail(w, "did not tell the person of the no-show and the excuse path before the excuse deadline", "APT-045")
        # A move by the body that did not reach the person (APT-045).
        moves = [n for n in c.notes if n.get("bookingId") == b["id"] and n.get("kind") == "time-change"]
        old = c.bookings.get(b.get("replaces")) or {}
        if old.get("state") == "cancelled-by-body":
            moves += [n for n in c.notes if n.get("bookingId") == b["id"] and n.get("kind") in ("confirmation", "change")]
        moves = [n for n in moves if n.get("sentAt", "") <= b.get("startAt", "")]
        last = max(moves, key=lambda n: n.get("sentAt", "")) if moves else None
        # A sent notice counts once a presumed receipt of the profile ends before the start (APT-046).
        presumed = last is not None and last.get("deliveryStatus") == "sent" and any(
            r.get("channel") == last.get("channel")
            and instant(last["sentAt"]) + (duration(r.get("period")) or timedelta()) <= instant(b["startAt"])
            for _, r in c.profile_items(st.get("profiles"), "presumedReceipts"))
        if last is not None and last.get("deliveryStatus") != "delivered" and not presumed:
            fail(w, "has a consequence after a move by the body whose notice did not reach the person", "APT-045, APT-046")
        # Misses within the counting period (APT-043, APT-045).
        need = pol.get("missesBeforeConsequence", 1)
        since = instant(ns["recordedAt"]) - (duration(pol.get("countingPeriod")) or timedelta())
        misses = 0
        for x in c.bookings.values():
            xn = x.get("noShow") or {}
            if x.get("subjectPartyId") != b.get("subjectPartyId") or x.get("serviceType") != b.get("serviceType") or not xn:
                continue
            rev = xn.get("reversal")
            if since <= instant(xn["recordedAt"]) <= instant(ns["recordedAt"]) and not (rev and rev.get("at", "") <= k.get("decidedAt", "")):
                misses += 1
        if misses < need:
            fail(w, f"applies its consequence after {misses} miss(es), fewer than the {need} of its policy", "APT-043, APT-045")
        if k.get("kind") == "fee" and not k.get("feeOrderId"):
            fail(w, "charges a fee without a fee order", "APT-101")
        rev = ns.get("reversal")
        if rev and (not k.get("withdrawnAt") or k["withdrawnAt"] < rev.get("at", "")):
            fail(w, "keeps its consequence after the no-show was reversed", "APT-042, APT-044")
        if k.get("withdrawnAt") and not k.get("withdrawnReason"):
            fail(w, "withdraws its consequence without a reason", "APT-044")


def check_notifications(c):
    for n in c.notes:
        w = f"{c.where}: notification {n.get('id')}"
        b = c.bookings.get(n.get("bookingId"))
        if b is None:
            fail(w, "names a booking that does not exist", "APT-070")
            continue
        st = c.st.get(b.get("serviceType")) or {}
        for link in n.get("links") or []:
            host = re.sub(r"^https://([^/]+)/.*$", r"\1", link)
            if host not in (st.get("manageDomains") or []) or "?" in link:
                fail(w, f"links to {link}, which is not a full address on a domain of the body", "APT-072, APP-086")
        if n.get("kind") == "reminder":
            if n.get("namesProgram") and st.get("sensitive", True):
                fail(w, "is a reminder that names the program of a sensitive service", "APT-071")
            text = (n.get("text") or "").lower()
            sp = c.sp.get(b.get("servicePointId")) or {}
            pub = (sp.get("publicName") or {}).get(n.get("language"), "")
            if not text:
                fail(w, "is a reminder without the text that it sent", "APT-071")
            elif st.get("sensitive", True):
                if any(t.lower() in text for t in (st.get("title") or {}).values()):
                    fail(w, "is a reminder that names the program of a sensitive service", "APT-071")
                own = (sp.get("name") or {}).get(n.get("language"), "")
                if own and own != pub and own.lower() in text:
                    fail(w, "is a reminder that names the service point by its name, not by its public name", "APT-071")
            if text and pub.lower() not in text:
                fail(w, "is a reminder that does not name the service point by its public name", "APT-071")
            if not n.get("namesServicePoint") or n.get("statesTime") != b.get("start"):
                fail(w, "is a reminder that does not name the service point and the time with its zone", "APT-071")
        if n.get("asksForPaymentOrData"):
            fail(w, "asks for payment or personal data", "APT-071")
        if n.get("kind") in ("confirmation", "change") and n.get("statesTime") != b.get("start"):
            fail(w, "states another time than the booking, or no zone", "APT-070")
        if n.get("deliveryStatus") == "failed" and not n.get("failedAt"):
            fail(w, "failed without the instant of the failure", "APT-072, APP-087")
        if n.get("language") != b.get("language"):
            fail(w, f"is in {n.get('language')}, not in the language {b.get('language')} of the booking", "APT-085")
    for b in c.bookings.values():
        w = f"{c.where}: booking {b.get('reference')} ({b.get('id')})"
        kinds = [n.get("kind") for n in c.notes if n.get("bookingId") == b["id"]]
        first = (b.get("stateHistory") or [{}])[0].get("state")
        if first == "booked" and not ({"confirmation", "change"} & set(kinds)):
            fail(w, "was booked without a confirmation", "APT-070")
        if b.get("state") in CANCELLED and "cancellation" not in kinds and b.get("noShow") is None:
            fail(w, "was cancelled without a notice of the cancellation", "APT-070, APT-095")


def parse_ics(data):
    text = data.decode("utf-8")
    lines = text.split("\r\n")
    raw = []
    for line in lines[:-1]:
        if line.startswith(" ") and raw:
            raw[-1] += line[1:]
        else:
            raw.append(line)
    return lines, raw


def vtimezone_offset(comps, local):
    """The TZOFFSETTO of the sub-component of a VTIMEZONE in force at a local time, for the
    yearly rules of the form BYMONTH=m;BYDAY=nSU that the examples use."""
    best = None
    for comp in comps:
        # The check reads DTSTART, TZOFFSETTO and a yearly RRULE of the form FREQ=YEARLY;BYMONTH=m;BYDAY=nSU
        # only. It reads any other form as no answer, so the file fails rather than passes by chance.
        if set(comp) - {"DTSTART", "TZOFFSETFROM", "TZOFFSETTO", "TZNAME", "RRULE"}:
            return None
        start = datetime.strptime(comp["DTSTART"], "%Y%m%dT%H%M%S")
        times = []
        if "RRULE" in comp:
            r = dict(p.split("=") for p in comp["RRULE"].split(";"))
            if set(r) != {"FREQ", "BYMONTH", "BYDAY"} or r["FREQ"] != "YEARLY" \
                    or not re.fullmatch(r"-?[1-5]SU", r["BYDAY"]):
                return None
            month, by = int(r["BYMONTH"]), r["BYDAY"]
            n = int(by[:-2])
            for year in (local.year - 1, local.year):
                first = datetime(year, month, 1, start.hour, start.minute, start.second)
                sundays = [first + timedelta(days=d) for d in range(31)
                           if (first + timedelta(days=d)).month == month and (first + timedelta(days=d)).weekday() == 6]
                times.append(sundays[n - 1] if n > 0 else sundays[n])
        else:
            times.append(start)
        for t in times:
            if t <= local and (best is None or t > best[0]):
                best = (t, comp["TZOFFSETTO"])
    return best[1] if best else None


def check_exports(c, root):
    by_uid = {}
    for e in c.exports:
        w = f"{c.where}: calendar export {e.get('file')}"
        b = c.bookings.get(e.get("bookingId"))
        path = os.path.join(c.folder, e.get("file", ""))
        if not os.path.isfile(path) or b is None:
            fail(w, "names a file or a booking that does not exist", "APT-074")
            continue
        data = open(path, "rb").read()
        dg = e.get("digest") or {}
        if dg.get("algorithm") != "sha-256":
            fail(w, "uses another digest than SHA-256", "APP-062")
        elif dg.get("value") != hashlib.sha256(data).hexdigest():
            fail(w, "does not match the SHA-256 digest of its file", "APT-074")
        by_uid.setdefault(e.get("uid"), []).append(e)
        lines, raw = parse_ics(data)
        if lines[-1] != "" or b"\n" in data.replace(b"\r\n", b""):
            fail(w, "does not end each line with CRLF", "APT-074")
        for line in lines:
            if len(line.encode("utf-8")) > 75:
                fail(w, "has a line longer than 75 octets", "APT-074")
                break
        props, comp_stack, vtz, vevents = {}, [], {}, []
        cur_tz, cur_sub = None, None
        for line in raw:
            name, _, value = line.partition(":")
            key = name.split(";")[0]
            if key == "BEGIN":
                comp_stack.append(value)
                if value == "VEVENT":
                    vevents.append({})
                elif value == "VTIMEZONE":
                    cur_tz = {"subs": []}
                elif value in ("STANDARD", "DAYLIGHT") and cur_tz is not None:
                    cur_sub = {}
                continue
            if key == "END":
                if value == "VTIMEZONE" and cur_tz is not None:
                    vtz[cur_tz.get("TZID")] = cur_tz["subs"]
                    cur_tz = None
                elif value in ("STANDARD", "DAYLIGHT") and cur_tz is not None:
                    cur_tz["subs"].append(cur_sub)
                    cur_sub = None
                comp_stack.pop()
                continue
            top = comp_stack[-1] if comp_stack else None
            if top == "VCALENDAR":
                props[key] = value
            elif top == "VTIMEZONE":
                cur_tz[key] = value
            elif top in ("STANDARD", "DAYLIGHT") and cur_sub is not None:
                cur_sub[key] = value
            elif top == "VEVENT":
                vevents[-1].setdefault(key, []).append((name, value))
        if props.get("VERSION") != "2.0" or "PRODID" not in props:
            fail(w, "lacks VERSION:2.0 or PRODID", "APT-074")
        if props.get("METHOD", "").lower() != e.get("method"):
            fail(w, f"its METHOD is not {e.get('method')}", "APT-074, APT-075")
        if len(vevents) != 1:
            fail(w, "holds another number of events than one", "APT-074")
            continue
        ev = vevents[0]
        get = lambda k: (ev.get(k) or [(None, None)])[0][1]
        for k in ("RRULE", "RDATE", "EXRULE"):
            if k in ev:
                fail(w, f"its event has {k}: a booking is exported without recurrence", "APT-074")
        if get("UID") != e.get("uid") or get("UID") != b.get("calendarUid"):
            fail(w, "its UID is not the calendar UID of its booking", "APT-074")
        if get("SEQUENCE") != str(e.get("sequence")):
            fail(w, "its SEQUENCE is not the sequence of its record", "APT-075")
        if not get("DTSTAMP") or not re.fullmatch(r"\d{8}T\d{6}Z", get("DTSTAMP") or ""):
            fail(w, "lacks a DTSTAMP in UTC", "APT-074")
        for k, field in (("DTSTART", "start"), ("DTEND", "end")):
            name, value = (ev.get(k) or [(None, None)])[0]
            m = re.fullmatch(r"(DTSTART|DTEND);TZID=([^;:]+)", name or "")
            zl = b.get(field) or {}
            if not m:
                fail(w, f"its {k} has no TZID", "APT-074")
                continue
            if m.group(2) != zl.get("timeZone"):
                fail(w, f"its {k} uses the zone {m.group(2)}, not the zone of its booking", "APT-074")
            local = zl.get("localDateTime", "").replace("-", "").replace(":", "")
            if value != local:
                fail(w, f"its {k} {value} is not the local {field} of its booking", "APT-074")
            subs = vtz.get(m.group(2))
            if not subs:
                fail(w, f"has no VTIMEZONE for the TZID {m.group(2)}", "APT-074")
                continue
            tz = zone(m.group(2))
            if e.get("tzdbRelease") != TZDB:
                # Made under another release, which the check does not hold: a later export of the
                # same UID carries the rules of the loaded release (APT-028).
                continue
            if tz and value:
                lt = datetime.strptime(value, "%Y%m%dT%H%M%S")
                off = lt.replace(tzinfo=tz).utcoffset()
                sign = "-" if off < timedelta() else "+"
                mins = abs(int(off.total_seconds())) // 60
                want = f"{sign}{mins // 60:02d}{mins % 60:02d}"
                if vtimezone_offset(subs, lt) != want:
                    fail(w, f"its VTIMEZONE {m.group(2)} gives another offset than {want} at {value}", "APT-074")
        status = (get("STATUS") or "").lower()
        if status != e.get("status"):
            fail(w, f"its STATUS is not {e.get('status')}", "APT-074, APT-075")
        if e.get("method") == "cancel" and (status != "cancelled" or "ORGANIZER" not in ev):
            fail(w, "cancels without STATUS:CANCELLED and an ORGANIZER", "APT-075")
        org_name, org = (ev.get("ORGANIZER") or [(None, None)])[0]
        if not org or not org.lower().startswith("mailto:") or ";CN=" not in (org_name or ""):
            fail(w, "has no ORGANIZER with a mailto: address and the name of the body", "APT-074")
        secret = (b.get("manageLink") or {}).get("uri")
        flat = "\n".join(f"{n}:{v}" for k in ev for n, v in ev[k]).replace("\\", "")
        if secret and secret in flat:
            fail(w, "holds the secret manage link of its booking", "APT-073, APT-074")
        st0 = c.st.get(b.get("serviceType")) or {}
        if get("URL") != st0.get("managePageUri"):
            fail(w, "its URL is not the manage page of its service type", "APT-074")
        if get("CLASS") != "PRIVATE":
            fail(w, "is not CLASS:PRIVATE", "APT-074")
        if not ((get("LOCATION") and get("GEO")) or get("CONFERENCE")):
            fail(w, "gives neither a LOCATION with a GEO nor a CONFERENCE", "APT-074")
        if b.get("reference") not in (get("DESCRIPTION") or "").replace("\\", ""):
            fail(w, "does not give the reference in its DESCRIPTION", "APT-074")
        st = c.st.get(b.get("serviceType")) or {}
        summary = (get("SUMMARY") or "").lower()
        if st.get("sensitive", True) and any(t.lower() in summary for t in (st.get("title") or {}).values()):
            fail(w, "names the program of a sensitive service in its SUMMARY", "APT-071, APT-074")
        sp = c.sp.get(b.get("servicePointId")) or {}
        pub = (sp.get("publicName") or {}).get(b.get("language"), "")
        if pub.lower() not in summary.replace("\\", ""):
            fail(w, "its SUMMARY does not name the service point by its public name", "APT-074")
        if "ATTENDEE" in ev:
            fail(w, "names an attendee", "APT-074")
    for uid, items in by_uid.items():
        items.sort(key=lambda e: (e.get("createdAt", ""), e.get("sequence", 0)))
        for i, e in enumerate(items):
            if e.get("sequence") != i:
                fail(f"{c.where}: calendar UID {uid}", "its SEQUENCE does not start at 0 and grow by one with each export", "APT-075")
                break
        last = items[-1]
        bk = c.bookings.get(last.get("bookingId")) or {}
        if bk.get("calendarSequence") != last.get("sequence"):
            fail(f"{c.where}: booking {bk.get('reference')}", "its calendar sequence is not that of its latest export", "APT-075")
        if last.get("tzdbRelease") != bk.get("tzdbRelease"):
            fail(f"{c.where}: booking {bk.get('reference')}", "its latest calendar export was not made under the release that the booking records", "APT-028, APT-074")
        for e in items:
            bb = c.bookings.get(e.get("bookingId")) or {}
            if e.get("status") == "cancelled" and bb.get("state") not in CANCELLED:
                fail(f"{c.where}: calendar export {e.get('file')}", "cancels a booking that is not cancelled", "APT-075")
        for b in c.bookings.values():
            if b.get("calendarUid") == uid and b.get("state") in CANCELLED and b.get("noShow") is None:
                mine = [e for e in items if e.get("bookingId") == b["id"]]
                if mine and mine[-1].get("status") != "cancelled":
                    fail(f"{c.where}: booking {b.get('reference')}", "was cancelled without an export with STATUS:CANCELLED", "APT-075")


def check_offers(c):
    offers = c.doc.get("rebookingOffers") or []
    offered = {o.get("bookingId") for o in offers}
    for b in c.bookings.values():
        if b.get("state") == "cancelled-by-body":
            if b["id"] not in offered:
                fail(f"{c.where}: booking {b.get('reference')}", "was cancelled by the body without an offer of rebooking", "APT-095")
            last = (b.get("stateHistory") or [{}])[-1]
            if (last.get("actor") or {}).get("role") not in ("staff", "service"):
                fail(f"{c.where}: booking {b.get('reference')}", "was cancelled by the body on the act of someone else", "APT-095")
    for o in offers:
        w = f"{c.where}: rebooking offer {o.get('id')}"
        b = c.bookings.get(o.get("bookingId"))
        if b is None or b.get("state") != "cancelled-by-body":
            fail(w, "offers rebooking for a booking that the body did not cancel", "APT-095")
        n = next((n for n in c.notes if n["id"] == o.get("notificationId")), None)
        if n is None or n.get("kind") != "rebooking-offer":
            fail(w, "was not sent to the person", "APT-095")
        for sid in o.get("slotIds") or []:
            s = c.slots.get(sid)
            if s is None or s.get("reservedForOfferId") != o["id"]:
                fail(w, f"names the slot {sid}, which it does not withhold", "APT-095")
            for x in c.bookings.values():
                if sid in (x.get("slotIds") or []) and x["id"] != o.get("acceptedBookingId") \
                        and x.get("createdAt", "") < o.get("reservedUntil", ""):
                    fail(w, f"let the booking {x.get('reference')} take a withheld slot before {o.get('reservedUntil')}", "APT-095")
        if o.get("acceptedBookingId"):
            x = c.bookings.get(o["acceptedBookingId"])
            if x is None or x.get("replaces") != o.get("bookingId") or x.get("rebookingOfferId") != o["id"]:
                fail(w, "its accepted booking does not replace the cancelled one through the offer", "APT-095")


def check_tickets(c):
    for (spid, qc), q in c.queues.items():
        if q.get("sensitive") and q.get("announcesQueueName"):
            fail(f"{c.where}: queue {qc}", "serves a sensitive service, yet its calls say the name of the queue", "APT-052")
    tickets = {t["id"]: t for t in c.doc.get("tickets") or []}
    seen = {}
    for t in tickets.values():
        w = f"{c.where}: ticket {t.get('code')}"
        sp = c.sp.get(t.get("servicePointId"))
        q = c.queues.get((t.get("servicePointId"), t.get("queueCode")))
        if sp is None or q is None:
            fail(w, "names a service point and a queue that exist", "APT-051, APT-052")
            continue
        if t.get("code") != f"{t.get('queueCode')}{t.get('number', 0):03d}":
            fail(w, "is not its queue code and its daily number on three digits, or on four past 999", "APT-051")
        local_day = instant(t["issuedAt"]).astimezone(zone(sp["timeZone"])).date().isoformat()
        if t.get("serviceDay") != local_day:
            fail(w, f"its service day {t.get('serviceDay')} is not the local day {local_day} of its issue", "APT-051")
        key = (t.get("servicePointId"), t.get("queueCode"), t.get("serviceDay"), t.get("number"))
        if key in seen:
            fail(w, "reuses a number of its place, queue and day", "APT-051")
        seen[key] = t
        if t.get("priorityClass") and t["priorityClass"] not in (q.get("priorityClasses") or []):
            fail(w, f"has the priority class {t['priorityClass']}, which its queue does not declare", "APT-054")
        prev, calls = None, 0
        hist = t.get("history") or []
        for i, h in enumerate(hist):
            if h.get("state") not in TICKET_MOVES.get(prev, set()):
                fail(w, f"moves from {prev} to {h.get('state')}, which the table does not allow", "APT-050")
            if i and h.get("at", "") < hist[i - 1].get("at", ""):
                fail(w, "its history is not in order", "APT-050")
            if h.get("state") in ("called", "serving") and not h.get("counter"):
                fail(w, f"is {h.get('state')} without a counter", "APT-053")
            if h.get("state") == "called":
                calls += 1
                if not h.get("announced"):
                    fail(w, "is called without being shown and announced", "APT-053")
            if h.get("state") == "waiting":
                calls = 0
            if h.get("state") == "no-show" and calls > q.get("recallLimit", 0) + 1:
                fail(w, f"was called {calls} times, more than its queue allows before a no-show", "APT-050")
            prev = h.get("state")
        if hist and t.get("state") != hist[-1].get("state"):
            fail(w, "its state is not the last state of its history", "APT-050")
        if t.get("state") == "transferred":
            to = tickets.get(t.get("transferredTo"))
            if to is None or to.get("transferredFrom") != t["id"]:
                fail(w, "was transferred without a ticket that names it", "APT-055")
    # Calls out of arrival order record their rule (APT-055), and starvation stops (APT-054).
    for (spid, qc), q in c.queues.items():
        qt = [t for t in tickets.values() if t.get("servicePointId") == spid and t.get("queueCode") == qc]
        calls = sorted([(h["at"], t, h) for t in qt for h in t.get("history") or [] if h.get("state") == "called"],
                       key=lambda x: x[0])
        streak = 0
        first_call = {}
        for at_, t, h in calls:
            first_call.setdefault(t["id"], at_)
        for at_, t, h in calls:
            if first_call[t["id"]] != at_:
                continue
            ahead = []
            for o in qt:
                if o is t or o.get("issuedAt", "") >= t.get("issuedAt", ""):
                    continue
                waiting = None
                for x in o.get("history") or []:
                    if x["at"] <= at_:
                        waiting = x["state"] in ("waiting", "issued")
                if waiting:
                    ahead.append(o)
            if ahead:
                streak += 1
                if not h.get("ruleApplied"):
                    fail(f"{c.where}: ticket {t.get('code')}", "was called before a ticket that waited longer, without the rule applied", "APT-055")
                if streak > q.get("antiStarvationAfter", 1):
                    fail(f"{c.where}: queue {qc}", "calls out of arrival order more times in a row than its anti-starvation rule allows", "APT-054")
            else:
                streak = 0
    for t in tickets.values():
        for k in t:
            if k.lower() in ("name", "subjectpartyid", "email", "phone", "reference"):
                fail(f"{c.where}: ticket {t.get('code')}", f"holds {k}: a ticket holds no personal data", "APT-051")


def b64d(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def check_waiting_rooms(c):
    rels = {r["id"]: r for r in c.doc.get("releases") or []}
    entries = c.doc.get("queueEntries") or []
    tokens = c.doc.get("admissionTokens") or []
    key = None
    kp = os.path.join(c.folder, "test-key.txt")
    if os.path.isfile(kp):
        key = bytes.fromhex([l for l in open(kp).read().splitlines() if l and not l.startswith("#")][0].strip())
    for r in rels.values():
        w = f"{c.where}: release {r.get('id')}"
        st = c.st.get(r.get("serviceType"))
        if st is None or not st.get("waitingRoom"):
            fail(w, "releases a service type that does not declare a waiting room", "APT-060")
        if r.get("mode") != "random-at-opening":
            fail(w, "admits a scheduled release first come, first served, instead of drawing at the opening", "APT-061")
        if not (r.get("fairnessRulePublishedAt", "") < r.get("prequeueOpensAt", "") < r.get("releaseAt", "")):
            fail(w, "did not publish its fairness rule before the pre-queue, and open the pre-queue before the release", "APT-060, APT-061")
        got, ok = to_instant(r.get("releaseLocal") or {})
        if got != r.get("releaseAt"):
            fail(w, "its local release time does not match its instant", "APT-027, APT-060")
        mine = sorted([e for e in entries if e.get("releaseId") == r["id"]], key=lambda e: e.get("position", 0))
        if [e.get("position") for e in mine] != list(range(1, len(mine) + 1)):
            fail(w, "its positions are not 1 to n", "APT-061")
        pre = [e for e in mine if e.get("prequeue")]
        seen_ps = [e.get("bindingPseudonym") for e in mine]
        if len(seen_ps) != len(set(seen_ps)):
            fail(w, "holds more than one entry for one pseudonym", "APT-061")
        for e in mine:
            if e.get("prequeue") != (e.get("arrivedAt", "") < r.get("releaseAt", "")):
                fail(w, f"entry {e.get('position')} is marked in the pre-queue against its arrival", "APT-061")
        if pre and max(e["position"] for e in pre) != len(pre):
            fail(w, "places an entry that arrived after the opening ahead of the pre-queue", "APT-061")
        later = [e for e in mine if not e.get("prequeue")]
        if [e["arrivedAt"] for e in later] != sorted(e["arrivedAt"] for e in later):
            fail(w, "does not place the entries that arrived after the opening in arrival order", "APT-061")
        if r.get("mode") == "random-at-opening":
            order = "\n".join(e["id"] for e in pre)
            if r.get("drawnAt") != r.get("releaseAt"):
                fail(w, "did not draw its order at the opening", "APT-061, APT-066")
            if (r.get("orderDigest") or {}).get("value") != hashlib.sha256(order.encode()).hexdigest():
                fail(w, "its order digest does not match the drawn order", "APT-066")
        adm = [e for e in mine if e.get("admittedAt")]
        if [e["admittedAt"] for e in adm] != sorted(e["admittedAt"] for e in adm):
            fail(w, "admits entries out of the order of their positions", "APT-062")
        if any(e.get("state") == "waiting" and e.get("admittedAt") for e in mine):
            fail(w, "marks an admitted entry as waiting", "APT-061")
        used = {}
        life = duration(r.get("tokenLifetime"))
        for t in [t for t in tokens if t.get("releaseId") == r["id"]]:
            tw = f"{c.where}: admission token {t.get('id')}"
            e = next((x for x in mine if x["id"] == t.get("queueEntryId")), None)
            if e is None or not e.get("admittedAt") or t.get("issuedAt", "") < e["admittedAt"]:
                fail(tw, "was issued to an entry that was not admitted", "APT-062, APT-063")
                continue
            parts = (t.get("token") or "..").split(".")
            try:
                hdr, claims = json.loads(b64d(parts[0])), json.loads(b64d(parts[1]))
            except Exception:
                fail(tw, "is not a compact JWS", "APT-063")
                continue
            if hdr.get("alg") != r.get("tokenAlgorithm") or hdr.get("kid") != r.get("tokenKeyId"):
                fail(tw, "is signed with another algorithm or key than its release declares", "APT-063")
            if key and hdr.get("alg") == "HS256":
                sig = hmac.new(key, f"{parts[0]}.{parts[1]}".encode(), hashlib.sha256).digest()
                if not hmac.compare_digest(sig, b64d(parts[2])):
                    fail(tw, "does not verify under the key of its release", "APT-063")
            extra = set(claims) - TOKEN_CLAIMS
            if extra:
                fail(tw, f"holds the claims {sorted(extra)}: a token holds no personal data", "APT-063")
            if claims.get("aud") != r["id"] or claims.get("sub") != e["id"] or claims.get("jti") != t["id"]:
                fail(tw, "does not bind its release, its entry and its own id", "APT-063")
            iat = datetime.fromtimestamp(claims.get("iat", 0), timezone.utc)
            exp = datetime.fromtimestamp(claims.get("exp", 0), timezone.utc)
            if utc(iat) != t.get("issuedAt") or utc(exp) != t.get("expiresAt") or exp - iat != life:
                fail(tw, "does not expire after the token lifetime of its release", "APT-063")
            if t.get("usedAt") and t["usedAt"] > t.get("expiresAt", ""):
                fail(tw, "was used after it expired", "APT-063")
            if t.get("usedAt"):
                if e.get("bindingPseudonym") in used:
                    fail(tw, "opens a second booking session for one person or key", "APT-063")
                used[e.get("bindingPseudonym")] = t
            if t.get("bookingId") and t["bookingId"] not in c.bookings:
                fail(tw, "names a booking that does not exist", "APT-063")


def check_revalidations(c):
    for r in c.doc.get("tzRevalidations") or []:
        w = f"{c.where}: re-validation {r.get('id')}"
        done = {x.get("bookingId"): x for x in r.get("results") or []}
        for b in c.bookings.values():
            created = b.get("createdAt", "")
            if b.get("startAt", "") > r.get("at", "") and created <= r.get("at", ""):
                state_then = None
                for h in b.get("stateHistory") or []:
                    if h["at"] <= r["at"]:
                        state_then = h["state"]
                if state_then in OPEN and b["id"] not in done:
                    fail(w, f"leaves the future booking {b.get('reference')} unchecked", "APT-028")
        for x in r.get("results") or []:
            b = c.bookings.get(x.get("bookingId")) or {}
            if x.get("start") != b.get("start"):
                fail(w, "does not keep the local start of the booking", "APT-028")
            got, ok = to_instant(x.get("start") or {})
            if not ok:
                if x.get("outcome") != "referred":
                    fail(w, "kept a local time that no longer exists or occurs twice, and picked an instant instead of referring the booking to a person", "APT-028")
                continue
            if x.get("outcome") == "referred":
                continue
            if x.get("instantAfter") != got:
                fail(w, "its instant after the re-validation is not the instant of the local start", "APT-028")
            changed = x.get("instantAfter") != x.get("instantBefore")
            if changed != (x.get("outcome") == "instant-changed"):
                fail(w, "its outcome does not say whether the instant changed", "APT-028")
            if changed:
                n = next((n for n in c.notes if n["id"] == x.get("notificationId")), None)
                if n is None or n.get("kind") != "time-change":
                    fail(w, "changed the instant of a booking without telling the person", "APT-028")
                if not x.get("resourcesRecheckedAt") or x["resourcesRecheckedAt"] < r.get("at", ""):
                    fail(w, "changed the instant of a booking without checking its resources again", "APT-028")
                if b.get("startAt") != got:
                    fail(w, "changed the instant of a booking that still records the old one", "APT-028")
        for b in c.bookings.values():
            if b["id"] in done and b.get("tzdbRelease") != r.get("toRelease"):
                fail(w, f"booking {b.get('reference')} does not record the release that checked it", "APT-027, APT-028")


def check_events(root):
    schemas = {}
    for path in sorted(glob.glob(os.path.join(root, "registry", "events", "*.schema.json"))):
        s = load(path)
        schemas[s.get("title")] = s
        if not re.fullmatch(r"org\.fpsot\.appointments\.[a-z0-9-]+\.[a-z0-9-]+", s.get("title", "")):
            fail(os.path.relpath(path, root), "its type is not of the form org.fpsot.appointments.<resource>.<event>", "NAM-050")
    for path in sorted(glob.glob(os.path.join(root, "examples", "*", "events", "*.json"))):
        where = os.path.relpath(path, root)
        e = load(path)
        s = schemas.get(e.get("type"))
        if s is None:
            fail(where, f"the type {e.get('type')} has no schema in registry/events/", "API-103, APT-077")
            continue
        for k in ("specversion", "id", "source", "type", "time", "subject", "dataschema"):
            if k not in e:
                fail(where, f"lacks the attribute {k}", "API-101")
        json_schema_check(e.get("data"), s, where, "$.data", "APT-077")
        for k, v in (e.get("data") or {}).items():
            if isinstance(v, str) and re.fullmatch(r"[0-9A-HJKMNP-TV-Z]{4}-[0-9A-HJKMNP-TV-Z]{4}-.", v):
                fail(where, f"$.data.{k} holds a reference number: events hold no personal value", "APT-077")


def check_features(root):
    en = sorted(glob.glob(os.path.join(root, "examples", "features", "en", "*.feature")))
    fr = sorted(glob.glob(os.path.join(root, "examples", "features", "fr", "*.feature")))
    if [os.path.basename(p) for p in en] != [os.path.basename(p) for p in fr] or not en:
        fail("examples/features", "the English and French features are not the same files", "APT-102")
        return
    for a, b in zip(en, fr):
        ta, tb = open(a, encoding="utf-8").read(), open(b, encoding="utf-8").read()
        tags = lambda t: re.findall(r"^\s*(@\S.*)$", t, re.M)
        quoted = lambda t: re.findall(r'"([^"]*)"', t)
        if tags(ta) != tags(tb):
            fail(os.path.relpath(b, root), "its tags differ from the English feature", "APT-102")
        if quoted(ta) != quoted(tb):
            fail(os.path.relpath(b, root), "its quoted values differ from the English feature", "APT-102")
        if len(re.findall(r"^\s*Scenario:", ta, re.M)) != len(re.findall(r"^\s*Scénario\s*:", tb, re.M)):
            fail(os.path.relpath(b, root), "has another number of scenarios than the English feature", "APT-102")


def check_weak_digests_and_domains(root):
    for pattern in ("profiles/*.yaml", "registry/events/*.json", "model/appointments.yaml", "examples/*/*.json",
                    "examples/*/*/*.json", "examples/*/calendar/*.ics", "examples/features/*/*.feature"):
        for path in sorted(glob.glob(os.path.join(root, pattern))):
            text = open(path, encoding="utf-8").read()
            if WEAK_DIGEST.search(text):
                fail(os.path.relpath(path, root), "names a weak digest: MD5 and SHA-1 are not used at all", "APP-062")
    for path in sorted(glob.glob(os.path.join(root, "examples", "*", "*.json")) +
                       glob.glob(os.path.join(root, "examples", "*", "calendar", "*.ics"))):
        text = open(path, encoding="utf-8", newline="").read().replace("\r\n ", "")
        for host in re.findall(r"https?://([^/\s\"\\]+)", text):
            if not SYNTHETIC_HOST.search(host):
                fail(os.path.relpath(path, root), f"links to {host}, which is not a domain reserved for documentation", "APT-103")
        for tel in re.findall(r"tel:(\+[0-9-]+)", text):
            if not re.search(r"555-01[0-9]{2}$", tel):
                fail(os.path.relpath(path, root), f"gives the number {tel}, which is not a fictional number", "APT-103")


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
    model = Model(os.path.join(root, "model", "appointments.yaml"))
    profiles = check_profiles(model, root)
    folders = sorted(glob.glob(os.path.join(root, "examples", "*", "appointments.json")))
    if len(folders) < 8:
        fail("examples", f"holds {len(folders)} examples, fewer than the eight of the conformance suite", "APT-102")
    if TZDB is None:
        fail("examples", "no release of the time zone database could be loaded", "DAT-033")
    for path in folders:
        where = os.path.relpath(path, root)
        doc = load(path)
        model.check(doc, "AppointmentsContainer", where, "APT-006")
        c = Ctx(where, os.path.dirname(path), doc, profiles)
        check_service_points(c)
        check_service_types(c)
        check_availability(c)
        check_slots(c)
        check_bookings(c)
        check_notifications(c)
        check_exports(c, root)
        check_offers(c)
        check_tickets(c)
        check_waiting_rooms(c)
        check_revalidations(c)
    check_events(root)
    check_features(root)
    check_weak_digests_and_domains(root)
    for f in failures:
        print(f)
    if failures:
        print(f"{len(failures)} failure(s)")
        return 1
    print(f"ok: {len(folders)} examples, {len(profiles)} profiles")
    return 0


if __name__ == "__main__":
    sys.exit(main())
