#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Tests examples/check-examples.py: the repository passes, and each broken copy fails
# for the reason that its case names. Each case copies the files that the check reads,
# breaks one rule, and expects the check to report that rule. When linkml-validate is on
# the PATH, the examples and the profiles are also validated against the LinkML model.
#
# FPSOT_EXAMPLE_TOOLS=required, which the action setup-example-tools of fpsot-org/GitHub-Actions
# sets in CI, makes a missing LinkML, rdflib, pyshacl or tzdata fail the run. Without it, as on a
# workstation, the steps that need a missing tool are skipped with a note.
set -uo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
check="$here/examples/check-examples.py"
fail=0
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

missing=""
command -v linkml-validate >/dev/null 2>&1 || missing="$missing linkml-validate"
python3 -c 'import tzdata' >/dev/null 2>&1 || missing="$missing tzdata"
python3 -c 'import rdflib' >/dev/null 2>&1 || missing="$missing rdflib"
python3 -c 'import pyshacl' >/dev/null 2>&1 || missing="$missing pyshacl"
if [ -n "$missing" ] && [ "${FPSOT_EXAMPLE_TOOLS:-}" = required ]; then
  echo "FAIL: FPSOT_EXAMPLE_TOOLS=required, but these tools are missing:$missing"
  echo "Install them with the action setup-example-tools of fpsot-org/GitHub-Actions, or unset the variable."
  exit 1
fi

if ! python3 -I "$check" "$here"; then
  echo "FAIL: the repository itself does not pass"; fail=1
fi

# LinkML validation against the model.
if command -v linkml-validate >/dev/null 2>&1; then
  lfail=0
  lv() {
    local out
    if ! out=$(linkml-validate -s "$here/model/appointments.yaml" -C "$1" "$2" 2>&1); then
      echo "FAIL: linkml-validate $1 ${2#"$here"/}:"; echo "$out" | head -5; lfail=1
    fi
  }
  for f in "$here"/examples/*/appointments.json; do lv AppointmentsContainer "$f"; done
  for f in "$here"/profiles/*.yaml; do lv AppointmentProfile "$f"; done
  if [ $lfail -eq 0 ]; then echo "ok: linkml-validate accepts the examples and the profiles"; else fail=1; fi
else
  echo "note: linkml-validate is not installed, so only the structural check runs"
fi

# setup_case NAME PYTHON: the script runs in a copy of the repository.
setup_case() {
  local name=$1 script=$2 dir="$tmp/$1"
  mkdir -p "$dir"
  cp -r "$here/model" "$here/profiles" "$here/registry" "$here/examples" "$dir/"
  (cd "$dir" && python3 -I -c "import json, yaml, hashlib, hmac, base64, copy
def rj(p): return json.load(open(p, encoding='utf-8'))
def wj(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
def ry(p): return yaml.safe_load(open(p, encoding='utf-8'))
def wy(p, d): yaml.safe_dump(d, open(p, 'w', encoding='utf-8'), allow_unicode=True, sort_keys=False)
def ics(doc, i, change):
    d = rj(doc); e = d['calendarExports'][i]; p = doc.rsplit('/', 1)[0] + '/' + e['file']
    data = change(open(p, 'rb').read()); open(p, 'wb').write(data)
    e['digest']['value'] = hashlib.sha256(data).hexdigest(); wj(doc, d); return d
def b64u(b): return base64.urlsafe_b64encode(b).rstrip(b'=').decode()
def sign(claims):
    key = bytes.fromhex(open('examples/waiting-room/test-key.txt').read().splitlines()[-1])
    s = b64u(json.dumps({'alg': 'HS256', 'typ': 'JWT', 'kid': 'example-test-key-1'}, separators=(',', ':')).encode()) + '.' + b64u(json.dumps(claims, separators=(',', ':')).encode())
    return s + '.' + b64u(hmac.new(key, s.encode(), hashlib.sha256).digest())
def claims(t): return json.loads(base64.urlsafe_b64decode(t.split('.')[1] + '=='))
PB, QN, MR = 'examples/passport-booking/appointments.json', 'examples/quebec-no-dst/appointments.json', 'examples/multi-resource/appointments.json'
WT, WR, BC = 'examples/walk-in-tickets/appointments.json', 'examples/waiting-room/appointments.json', 'examples/body-cancellation/appointments.json'
NS, ZR = 'examples/no-show/appointments.json', 'examples/zone-rule-change/appointments.json'
QC, CF, CORE = 'profiles/ca-qc.yaml', 'profiles/ca-federal.yaml', 'profiles/core.yaml'
$script") || { echo "FAIL: case $name: the setup script failed"; fail=1; return 1; }
}

# case_fails NAME EXPECTED-REGEX PYTHON: the broken copy fails for the rule that the regex names.
case_fails() {
  local name=$1 want=$2 out
  setup_case "$name" "$3" || return
  if out=$(python3 -I "$check" "$tmp/$name" 2>&1); then
    echo "FAIL: case $name passed but should fail"; fail=1
  elif ! grep -qE -- "$want" <<<"$out"; then
    echo "FAIL: case $name failed for another reason:"; echo "$out" | head -5; fail=1
  else
    echo "ok: case $name fails"
  fi
}

# case_passes NAME PYTHON: the changed copy still passes, which shows that the check accepts it.
case_passes() {
  local name=$1 out
  setup_case "$name" "$2" || return
  if ! out=$(python3 -I "$check" "$tmp/$name" 2>&1); then
    echo "FAIL: case $name should pass:"; echo "$out" | head -5; fail=1
  else
    echo "ok: case $name passes"
  fi
}

# Time: local time with the zone of the place, the instant, gaps, holidays, re-validation (APT-020 to APT-029).
case_fails instant-alone 'start is required in Booking' \
  'd = rj(PB); del d["bookings"][1]["start"]; wj(PB, d)'
case_fails zone-of-the-jurisdiction 'not the zone America/Puerto_Rico of its service point \(APT-020, APT-027\)' \
  'd = rj(QN); b = d["bookings"][0]; b["start"]["timeZone"] = b["end"]["timeZone"] = "America/Toronto"; wj(QN, d)'
case_fails instant-does-not-match 'is not the instant of its local start' \
  'd = rj(QN); d["bookings"][0]["startAt"] = "2026-11-03T15:00:00Z"; wj(QN, d)'
case_fails slot-in-a-gap 'gap or an overlap of daylight time \(APT-026\)' \
  'd = rj(PB); s = d["slots"][1]; s["start"]["localDateTime"] = "2026-03-08T02:30:00"; s["end"]["localDateTime"] = "2026-03-08T02:50:00"; s["startAt"] = "2026-03-08T07:30:00Z"; s["endAt"] = "2026-03-08T07:50:00Z"; wj(PB, d)'
case_fails zone-not-legal 'none of the legal time zones of its profiles \(APT-012, APT-020\)' \
  'd = rj(QN); d["servicePoints"][0]["timeZone"] = "America/Vancouver"; wj(QN, d)'
case_fails open-on-a-holiday 'opens on the holiday 2026-12-25 of its calendar \(APT-025\)' \
  'd = rj(MR); a = d["availabilities"][0]; a["exceptions"] = [e for e in a["exceptions"] if e["date"] != "2026-12-25"]; wj(MR, d)'
case_fails slot-on-a-closure 'outside the opening hours of its availability, or on an exception \(APT-025\)' \
  'd = rj(PB); d["availabilities"][0]["exceptions"].append({"date": "2026-11-26", "kind": "closure", "reason": "flood"}); wj(PB, d)'
case_fails revalidation-skips-a-booking 'leaves the future booking .* unchecked \(APT-028\)' \
  'd = rj(QN); d["tzRevalidations"][0]["results"][0]["bookingId"] = "019c7a00-0500-7000-8000-0000000000ff"; wj(QN, d)'
case_fails revalidation-change-not-told 'changed the instant of a booking without telling the person \(APT-028\)' \
  'd = rj(QN); x = d["tzRevalidations"][0]["results"][0]; x["instantBefore"] = "2026-11-03T15:00:00Z"; x["outcome"] = "instant-changed"; wj(QN, d)'
case_fails release-not-recorded 'does not record the release that checked it \(APT-027, APT-028\)' \
  'd = rj(QN); d["bookings"][0]["tzdbRelease"] = "2026e"; wj(QN, d)'

# Slots and bookings: atomic, multi-resource, holds, moves, replacements (APT-030 to APT-039).
case_fails double-booking 'more than its capacity 1 \(APT-032\)' \
  'd = rj(MR); b, s = d["bookings"][1], d["slots"][1]; b["resourceIds"][0] = s["resourceIds"][0] = d["bookings"][0]["resourceIds"][0]; wj(MR, d)'
case_fails booking-taken-in-parts 'does not take a interpreter that provides interpretation-lsq' \
  'd = rj(MR); b = d["bookings"][0]; b["resourceIds"] = b["resourceIds"][:2]; d["slots"][0]["resourceIds"] = d["slots"][0]["resourceIds"][:2]; wj(MR, d)'
case_fails adjustment-not-provided 'asks for the adjustment step-free-room, which no resource that it takes provides' \
  'd = rj(MR); room_b = d["resources"][3]["id"]; b = d["bookings"][0]; b["resourceIds"][1] = room_b; d["slots"][0]["resourceIds"][1] = room_b; d["bookings"][1]["resourceIds"][1] = d["slots"][1]["resourceIds"][1] = d["resources"][2]["id"]; wj(MR, d)'
case_fails hold-without-duration 'declares the hold duration \(APT-031\)' \
  'd = rj(PB); d["serviceTypes"][0]["holdPolicy"] = "hold"; wj(PB, d)'
case_fails hold-essential-without-reason 'declares its hold limit essential, so it says why \(APT-031\)' \
  'd = rj(PB); st = d["serviceTypes"][0]; st["holdPolicy"] = "hold"; st["holdDuration"] = "PT10M"; st["holdEssential"] = True; wj(PB, d)'
case_fails hold-that-never-expires 'is held without an expiry \(APT-031\)' \
  'd = rj(PB); d["slots"][0]["state"] = "held"; wj(PB, d)'
case_fails confirm-on-a-free-slot 'is open while its slot is free' \
  'd = rj(MR); d["slots"][0]["state"] = "free"; wj(MR, d)'
case_fails move-not-in-the-table 'moves from None to fulfilled, which the table does not allow \(APT-036\)' \
  'd = rj(PB); d["bookings"][0]["stateHistory"][0]["state"] = "fulfilled"; wj(PB, d)'
case_fails state-not-last 'is not the last state of its history \(APT-036\)' \
  'd = rj(PB); d["bookings"][1]["state"] = "booked"; wj(PB, d)'
case_fails reschedule-new-reference 'does not keep the reference of the booking it replaces \(APT-037\)' \
  'd = rj(PB); d["bookings"][1]["reference"] = "D4KW-8N2Q-Q"; wj(PB, d)'
case_fails reschedule-new-calendar-uid 'does not keep the calendar UID of the booking it replaces' \
  'd = rj(PB); d["bookings"][1]["calendarUid"] = "0d3f7b2e-8a1c-4c5d-9e6f-1a2b3c4d5e6f"; wj(PB, d)'
case_fails reschedule-not-counted 'does not count the reschedule as one change of the person \(APT-096\)' \
  'd = rj(PB); d["bookings"][1]["changeCount"] = 0; wj(PB, d)'
case_fails too-many-changes 'more than the 0 of its service type \(APT-096\)' \
  'd = rj(PB); d["serviceTypes"][0]["maxChangesPerBooking"] = 0; wj(PB, d)'
case_fails duplicate-open-booking '2 open bookings share one key, more than 1 \(APT-038\)' \
  'd = rj(MR); d["bookings"][1]["subjectPartyId"] = d["bookings"][0]["subjectPartyId"]
for h in d["bookings"][1]["stateHistory"]: h["actor"]["subjectPartyId"] = d["bookings"][0]["subjectPartyId"]
wj(MR, d)'
case_fails no-application-reference 'serves an application without its reference \(APT-038\)' \
  'd = rj(PB); del d["bookings"][1]["applicationReference"]; wj(PB, d)'
case_fails application-not-the-key 'does not use the application reference as its key \(APT-038\)' \
  'd = rj(PB); d["bookings"][1]["deduplicationKey"]["value"] = "another-key"; wj(PB, d)'
case_fails reference-wrong-check-character 'no valid check character .* \(APT-039, APP-045\)' \
  'd = rj(QN); d["bookings"][0]["reference"] = "H2V9-QX5E-A"; wj(QN, d)'
case_fails reference-with-prefix 'does not match the pattern of ReferenceNumber' \
  'd = rj(QN); d["bookings"][0]["reference"] = "R-H2V9-QX5E-M"; wj(QN, d)'
case_fails one-reference-two-bookings 'names two bookings that are not one chain of replacements' \
  'd = rj(MR); d["bookings"][1]["reference"] = d["bookings"][0]["reference"]; wj(MR, d)'

# Who may act (APT-096, APP-070).
case_fails booked-by-a-stranger 'neither the subject nor a recorded representative \(APT-096\)' \
  'd = rj(PB); d["bookings"][0]["stateHistory"][0]["actor"]["actingPartyId"] = "019c7a00-0003-7000-8000-0000000009ff"; wj(PB, d)'
case_fails representative-without-representation 'without the representation it rests on' \
  'd = rj(PB); a = d["bookings"][0]["stateHistory"][0]["actor"]; a["role"] = "representative"; a["actingPartyId"] = "019c7a00-0003-7000-8000-0000000009ff"; wj(PB, d)'
case_fails act-without-authority-check 'without a check of its authority' \
  'd = rj(PB); del d["bookings"][1]["stateHistory"][1]["actor"]["authorityCheckedAt"]; wj(PB, d)'

# Manage links (APT-073).
case_fails replaced-link-still-works 'leaves the manage link of the booking it replaces working \(APT-073\)' \
  'd = rj(PB); d["bookings"][0]["manageLink"]["expiresAt"] = "2026-11-24T16:20:00Z"; wj(PB, d)'
case_fails link-outlives-the-outcome-window 'its manage link outlives the outcome window \(APT-073\)' \
  'd = rj(QN); d["bookings"][0]["manageLink"]["expiresAt"] = "2026-11-10T00:00:00Z"; wj(QN, d)'
case_fails link-to-another-domain 'not to a domain of the body \(APT-073, APP-086\)' \
  'd = rj(QN); d["bookings"][0]["manageLink"]["uri"] = "https://links.example.net/abc"; wj(QN, d)'
case_fails one-link-two-bookings 'shares its manage link with another booking \(APT-073\)' \
  'd = rj(MR); d["bookings"][1]["manageLink"]["uri"] = d["bookings"][0]["manageLink"]["uri"]; wj(MR, d)'

# Language (APT-085).
case_fails language-without-basis 'is not a language rule of its profiles \(APT-085\)' \
  'd = rj(QN); d["bookings"][0]["languageBasis"] = "official-languages-choice-fr"; wj(QN, d)'
case_fails language-not-of-its-basis 'is not the language of the rule french-default \(APT-085\)' \
  'd = rj(QN); d["bookings"][0]["language"] = "en"; wj(QN, d)'
case_fails reminder-in-another-language 'not in the language fr of the booking \(APT-085\)' \
  'd = rj(QN); d["notifications"][1]["language"] = "en"; wj(QN, d)'

# Outcomes: check-in, no-show, policies and consequences (APT-040 to APT-044).
case_fails no-show-recorded-automatically 'by the service without a declared check-in rule \(APT-041, APT-042\)' \
  'd = rj(NS); b = d["bookings"][0]; a = {"actorId": "svc-booking", "role": "service", "subjectPartyId": b["subjectPartyId"], "assurance": "verified"}
b["noShow"]["actor"] = a; b["stateHistory"][1]["actor"] = a; wj(NS, d)'
case_fails no-show-before-the-grace-period 'before its end and its grace period \(APT-041\)' \
  'd = rj(NS); b = d["bookings"][0]; b["noShow"]["recordedAt"] = b["stateHistory"][1]["at"] = "2026-11-17T14:05:00Z"; b["stateHistory"][1]["actor"]["authorityCheckedAt"] = "2026-11-17T14:05:00Z"; wj(NS, d)'
case_fails grace-period-not-declared 'grace period does not end at the start plus the grace period' \
  'd = rj(NS); d["bookings"][0]["noShow"]["graceEndedAt"] = "2026-11-17T14:30:00Z"; wj(NS, d)'
case_fails no-show-without-record 'is a no-show without a no-show record \(APT-042\)' \
  'd = rj(NS); b = d["bookings"][0]; del b["noShow"]; del b["consequences"]; wj(NS, d)'
case_fails no-show-reversed-to-booked 'reverses its no-show to booked \(APT-042\)' \
  'd = rj(NS); d["bookings"][0]["noShow"]["reversal"]["newState"] = "booked"; wj(NS, d)'
case_fails checked-in-without-record 'was checked in without a check-in record \(APT-040\)' \
  'd = rj(QN); del d["bookings"][0]["checkIn"]; wj(QN, d)'
case_fails check-in-code-missing 'has no check-in code, which its service type asks for \(APT-040\)' \
  'd = rj(QN); del d["bookings"][0]["checkInCode"]; wj(QN, d)'
case_fails consequence-without-policy 'which is not the no-show policy of its service type \(APT-043, APT-044\)' \
  'd = rj(NS); del d["serviceTypes"][0]["noShowPolicy"]; wj(NS, d)'
case_fails policy-without-legal-basis 'names no legal basis among the sources of the profile \(APT-043\)' \
  'p = ry(QC); p["noShowPolicies"][0]["legalBasis"] = "custom-practice"; wy(QC, p)'
case_fails fee-policy-without-fee-item 'charges a fee without a fee item' \
  'p = ry(QC); del p["noShowPolicies"][0]["feeItem"]; wy(QC, p)'
case_fails consequence-without-notice 'applies its consequence without a notice to the person \(APT-044\)' \
  'd = rj(NS); d["bookings"][0]["consequences"][0]["noticeId"] = d["notifications"][1]["id"]; wj(NS, d)'
case_fails consequence-kept-after-reversal 'keeps its consequence after the no-show was reversed \(APT-042, APT-044\)' \
  'd = rj(NS); k = d["bookings"][0]["consequences"][0]; del k["withdrawnAt"]; del k["withdrawnReason"]; wj(NS, d)'
case_fails excuse-deadline-shortened 'its excuse deadline 2026-12-01 is not the date of the no-show plus the excuse period' \
  'd = rj(NS); d["bookings"][0]["consequences"][0]["excuseDeadline"] = "2026-12-01"; wj(NS, d)'
case_fails fee-without-fee-order 'charges a fee without a fee order \(APT-101\)' \
  'd = rj(NS); del d["bookings"][0]["consequences"][0]["feeOrderId"]; wj(NS, d)'
case_fails consequence-by-the-machine 'without a person who decides it \(APT-044\)' \
  'd = rj(NS); k = d["bookings"][0]["consequences"][0]; k["actor"] = {"actorId": "svc-booking", "role": "service", "subjectPartyId": k["actor"]["subjectPartyId"], "assurance": "verified"}; wj(NS, d)'
case_fails core-default-penalty 'the default no-show consequence is none \(APT-014, APT-043\)' \
  'p = ry(CORE); p["defaults"]["noShowConsequence"] = "fee"; wy(CORE, p)'
case_fails core-default-hold 'the default is no hold' \
  'p = ry(CORE); p["defaults"]["holdPolicy"] = "hold"; wy(CORE, p)'

# Tickets and queues (APT-050 to APT-057).
case_fails ticket-with-a-name 'name is not a slot of Ticket' \
  'd = rj(WT); d["tickets"][0]["name"] = "Alex Example"; wj(WT, d)'
case_fails queue-code-look-alike 'does not match the pattern of QueueCode' \
  'd = rj(WT); t = d["tickets"][0]; t["queueCode"] = "O"; t["code"] = "O041"; wj(WT, d)'
case_fails ticket-number-reused 'reuses a number of its place, queue and day \(APT-051\)' \
  'd = rj(WT); t = d["tickets"][3]; t["number"] = 41; t["code"] = "B041"; wj(WT, d)'
case_fails ticket-code-not-its-number 'is not its queue code and its daily number on three digits, or on four past 999 \(APT-051\)' \
  'd = rj(WT); d["tickets"][0]["code"] = "B014"; wj(WT, d)'
case_fails ticket-past-999-starts-again 'is not its queue code and its daily number on three digits, or on four past 999 \(APT-051\)' \
  'd = rj(WT); t = d["tickets"][3]; t["number"] = 1000; t["code"] = "B000"; wj(WT, d)'
case_fails ticket-day-not-local 'is not the local day 2026-11-20 of its issue \(APT-051\)' \
  'd = rj(WT); d["tickets"][0]["serviceDay"] = "2026-11-21"; wj(WT, d)'
case_fails call-without-counter 'is called without a counter \(APT-053\)' \
  'd = rj(WT); del d["tickets"][0]["history"][2]["counter"]; wj(WT, d)'
case_fails call-not-announced 'without being shown and announced \(APT-053\)' \
  'd = rj(WT); d["tickets"][0]["history"][2]["announced"] = False; wj(WT, d)'
case_fails out-of-order-without-rule 'without the rule applied \(APT-055\)' \
  'd = rj(WT); del d["tickets"][2]["history"][2]["ruleApplied"]; wj(WT, d)'
case_fails starvation 'more times in a row than its anti-starvation rule allows \(APT-054\)' \
  'd = rj(WT); d["queues"][0]["antiStarvationAfter"] = 1
t = d["tickets"][3]; t["issuedAt"] = t["history"][0]["at"] = t["history"][1]["at"] = "2026-11-20T14:07:30Z"
b41 = d["tickets"][0]; b41["history"][2]["at"] = "2026-11-20T14:16:00Z"; b41["history"][3]["at"] = "2026-11-20T14:16:30Z"; b41["history"][4]["at"] = "2026-11-20T14:16:45Z"
t["history"][2]["ruleApplied"] = "priority-accommodation"; wj(WT, d)'
case_fails too-many-recalls 'more than its queue allows before a no-show \(APT-050\)' \
  'd = rj(WT); d["queues"][0]["recallLimit"] = 1; wj(WT, d)'
case_fails transfer-without-target 'transferred without a ticket that names it \(APT-055\)' \
  'd = rj(WT); del d["tickets"][0]["transferredTo"]; wj(WT, d)'
case_fails ticket-move-not-in-the-table 'moves from waiting to served, which the table does not allow \(APT-050\)' \
  'd = rj(WT); h = d["tickets"][1]["history"]; del h[2:4]; wj(WT, d)'
case_fails priority-class-not-declared 'which its queue does not declare \(APT-054\)' \
  'd = rj(WT); d["queues"][0]["priorityClasses"] = ["urgent"]; wj(WT, d)'

# Waiting room (APT-060 to APT-066).
case_fails first-come-at-a-scheduled-opening 'first come, first served, instead of drawing at the opening \(APT-061\)' \
  'd = rj(WR); d["releases"][0]["mode"] = "fifo"; wj(WR, d)'
case_fails fairness-rule-published-late 'did not publish its fairness rule before the pre-queue' \
  'd = rj(WR); d["releases"][0]["fairnessRulePublishedAt"] = "2026-11-02T12:45:00Z"; wj(WR, d)'
case_fails token-with-personal-data 'holds the claims \[.email.\]: a token holds no personal data \(APT-063\)' \
  'd = rj(WR); t = d["admissionTokens"][0]; c = claims(t["token"]); c["email"] = "person@example.org"; t["token"] = sign(c); wj(WR, d)'
case_fails token-forged 'does not verify under the key of its release \(APT-063\)' \
  'd = rj(WR); t = d["admissionTokens"][0]; t["token"] = t["token"][:-4] + ("AAAA" if not t["token"].endswith("AAAA") else "BBBB"); wj(WR, d)'
case_fails token-lifetime-not-declared 'does not expire after the token lifetime of its release \(APT-063\)' \
  'd = rj(WR); d["releases"][0]["tokenLifetime"] = "PT60M"; wj(WR, d)'
case_fails token-used-after-expiry 'was used after it expired \(APT-063\)' \
  'd = rj(WR); d["admissionTokens"][0]["usedAt"] = "2026-11-02T14:00:00Z"; wj(WR, d)'
case_fails two-sessions-for-one-person 'opens a second booking session for one person or key \(APT-063\)' \
  'd = rj(WR); e = sorted(d["queueEntries"], key=lambda e: e["position"]); e[1]["bindingPseudonym"] = e[0]["bindingPseudonym"]; wj(WR, d)'
case_fails draw-not-recorded 'its order digest does not match the drawn order \(APT-066\)' \
  'd = rj(WR); d["releases"][0]["orderDigest"]["value"] = hashlib.sha256(b"another order").hexdigest(); wj(WR, d)'
case_fails later-arrival-ahead-of-the-pre-queue 'places an entry that arrived after the opening ahead of the pre-queue \(APT-061\)' \
  'd = rj(WR); e = {x["position"]: x for x in d["queueEntries"]}; e[4]["position"], e[5]["position"] = 5, 4; wj(WR, d)'
case_fails admitted-out-of-order 'admits entries out of the order of their positions \(APT-062\)' \
  'd = rj(WR); e = {x["position"]: x for x in d["queueEntries"]}; e[5]["admittedAt"] = "2026-11-02T12:59:00Z"; wj(WR, d)'
case_fails waiting-room-not-declared 'does not declare a waiting room \(APT-060\)' \
  'd = rj(WR); d["serviceTypes"][0]["waitingRoom"] = False; wj(WR, d)'

# Notifications (APT-070 to APT-072).
case_fails reminder-names-the-program 'is a reminder that names the program of a sensitive service \(APT-071\)' \
  'd = rj(PB); d["notifications"][2]["namesProgram"] = True; wj(PB, d)'
case_fails reminder-asks-for-payment 'asks for payment or personal data \(APT-071\)' \
  'd = rj(PB); d["notifications"][2]["asksForPaymentOrData"] = True; wj(PB, d)'
case_fails reminder-with-the-old-time 'does not name the service point and the time with its zone \(APT-071\)' \
  'd = rj(PB); d["notifications"][2]["statesTime"] = d["bookings"][0]["start"]; wj(PB, d)'
case_fails link-with-tracking 'is not a full address on a domain of the body \(APT-072, APP-086\)' \
  'd = rj(PB); n = d["notifications"][2]; n["links"][0] += "?utm_source=sms"; wj(PB, d)'
case_fails booking-without-confirmation 'was booked without a confirmation \(APT-070\)' \
  'd = rj(QN); d["notifications"] = d["notifications"][1:]; wj(QN, d)'

# Calendar exports (APT-074, APT-075).
case_fails ics-file-changed 'does not match the SHA-256 digest of its file \(APT-074\)' \
  'open("examples/passport-booking/calendar/booking-k7wd-1.ics", "ab").write(b"X")'
case_fails ics-sequence-not-incremented 'SEQUENCE does not start at 0 and grow by one with each export \(APT-075\)' \
  'd = ics(PB, 1, lambda b: b.replace(b"SEQUENCE:1", b"SEQUENCE:0")); d["calendarExports"][1]["sequence"] = 0; d["bookings"][1]["calendarSequence"] = 0; wj(PB, d)'
case_fails ics-with-recurrence 'its event has RRULE: a booking is exported without recurrence \(APT-074\)' \
  'ics(PB, 1, lambda b: b.replace(b"SEQUENCE:1\r\n", b"SEQUENCE:1\r\nRRULE:FREQ=WEEKLY\r\n"))'
case_fails ics-without-vtimezone 'has no VTIMEZONE for the TZID America/Toronto \(APT-074\)' \
  'ics(PB, 1, lambda b: b[:b.index(b"BEGIN:VTIMEZONE")] + b[b.index(b"END:VTIMEZONE\r\n") + 15:])'
case_fails ics-floating-time 'its DTSTART has no TZID \(APT-074\)' \
  'ics(PB, 1, lambda b: b.replace(b"DTSTART;TZID=America/Toronto:", b"DTSTART:"))'
case_fails ics-wrong-vtimezone 'its VTIMEZONE America/Puerto_Rico gives another offset than -0400' \
  'ics(QN, 0, lambda b: b.replace(b"TZOFFSETTO:-0400", b"TZOFFSETTO:-0500"))'
case_fails ics-cancel-still-confirmed 'was cancelled without an export with STATUS:CANCELLED \(APT-075\)' \
  'd = ics(BC, 3, lambda b: b.replace(b"STATUS:CANCELLED", b"STATUS:CONFIRMED")); d["calendarExports"][3]["status"] = "confirmed"; wj(BC, d)'
case_fails ics-cancel-without-organizer 'cancels without STATUS:CANCELLED and an ORGANIZER \(APT-075\)' \
  'ics(BC, 2, lambda b: b.replace(b"ORGANIZER;CN=Example Federal Body:mailto:no-reply@booking.example.org\r\n", b""))'
case_fails ics-names-the-program 'names the program of a sensitive service in its SUMMARY' \
  'ics(PB, 1, lambda b: b.replace(b"SUMMARY:Appointment at Example Service Centre", b"SUMMARY:Passport application in person"))'
case_fails ics-without-reference 'does not give the reference in its DESCRIPTION \(APT-074\)' \
  'ics(QN, 0, lambda b: b.replace(b"H2V9-QX5E-M", b"see the site"))'
case_fails ics-weak-digest 'not a value of DigestAlgorithm|names a weak digest' \
  'd = rj(PB); d["calendarExports"][0]["digest"]["algorithm"] = "sha-1"; wj(PB, d)'

# The body cancels (APT-095).
case_fails body-cancel-without-offer 'was cancelled by the body without an offer of rebooking \(APT-095\)' \
  'd = rj(BC); d["rebookingOffers"] = d["rebookingOffers"][:1]; wj(BC, d)'
case_fails withheld-slot-taken 'take a withheld slot before 2026-11-28T23:00:00Z \(APT-095\)' \
  'd = rj(BC); b = copy.deepcopy(d["bookings"][1]); s = d["slots"][3]; s["state"] = "busy"
b.update(id="019c7a00-0500-7000-8000-0000000000f4", reference="MZ6C-1T8R-7", slotIds=[s["id"]], start=s["start"], end=s["end"], startAt=s["startAt"], endAt=s["endAt"], state="booked", createdAt="2026-11-27T10:00:00Z", updatedAt="2026-11-27T10:00:00Z", calendarUid="1f2e3d4c-5b6a-4978-8a1b-2c3d4e5f6a7b", calendarSequence=0, subjectPartyId="019c7a00-0003-7000-8000-000000000603")
b["stateHistory"] = [dict(b["stateHistory"][0], at="2026-11-27T10:00:00Z", actor=dict(b["stateHistory"][0]["actor"], actingPartyId=b["subjectPartyId"], subjectPartyId=b["subjectPartyId"], authorityCheckedAt="2026-11-27T10:00:00Z"))]
b["manageLink"] = {"uri": "https://booking.example.org/manage/new-demand", "expiresAt": "2026-11-30T19:50:00Z"}
d["bookings"].append(b); wj(BC, d)'
case_fails body-change-counted 'counts a change that the body made against the person \(APT-095, APT-096\)' \
  'd = rj(BC); d["bookings"][2]["changeCount"] = 1; wj(BC, d)'
case_fails body-cancel-not-told 'was cancelled without a notice of the cancellation' \
  'd = rj(BC); d["notifications"] = [n for n in d["notifications"] if not (n["kind"] == "cancellation" and n["language"] == "fr")]; wj(BC, d)'

# Profiles and service types (APT-010 to APT-014, APT-022, APT-023, APT-080, APT-082).
case_fails profile-rule-without-source 'cites nowhere, which is not a source of the profile \(APT-011\)' \
  'p = ry(CF); p["rules"][0]["sourceIds"] = ["nowhere"]; wy(CF, p)'
case_fails read-source-without-date 'is read, so it states the date of the text in force \(APT-010\)' \
  'p = ry(QC); del p["sources"][0]["date"]; wy(QC, p)'
case_fails weak-digest-in-a-profile 'names a weak digest' \
  'p = ry(QC); p["rules"][0]["code"] = "md5-check-of-bookings"; wy(QC, p)'
case_fails retention-class-unknown 'is not a class of its profiles \(APT-082\)' \
  'd = rj(PB); d["serviceTypes"][0]["retentionClass"] = "forever"; wj(PB, d)'
case_fails field-without-authority 'which is not a source of its profiles \(APT-080\)' \
  'd = rj(QN); d["serviceTypes"][0]["dataCollected"][0]["authority"] = "privacy-act"; wj(QN, d)'
case_fails service-point-without-core 'names the core profile \(APT-010\)' \
  'd = rj(QN); d["servicePoints"][0]["profiles"] = ["ca-qc"]; wj(QN, d)'
case_fails booking-on-an-unoffered-channel 'which its service type does not offer \(APT-023\)' \
  'd = rj(QN); d["bookings"][0]["channel"] = "paper"; wj(QN, d)'

# Synthetic data only (APT-103), events (APT-077) and scenarios (APT-102).
case_fails real-domain 'which is not a domain reserved for documentation \(APT-103\)' \
  'd = rj(PB); d["serviceTypes"][0]["serviceLevels"]["publishedUri"] = "https://www.canada.ca/en/service-standards.html"; wj(PB, d)'
case_fails real-phone-number 'which is not a fictional number \(APT-103\)' \
  'd = rj(PB); d["servicePoints"][0]["nonDigitalContact"] = "tel:+1-613-992-4793"; wj(PB, d)'
case_fails event-with-a-reference 'holds a reference number: events hold no personal value' \
  'p = "examples/passport-booking/events/booking-rescheduled.json"; e = rj(p); e["data"]["reason"] = "K7WD-3NP0-R"; wj(p, e)'
case_fails event-with-extra-data 'is not allowed by the schema' \
  'p = "examples/walk-in-tickets/events/ticket-called.json"; e = rj(p); e["data"]["ticketCode"] = "B042"; wj(p, e)'
case_fails features-differ 'its quoted values differ from the English feature \(APT-102\)' \
  'p = "examples/features/fr/appointments.feature"; t = open(p, encoding="utf-8").read().replace("\"B041\"", "\"B044\"", 1); open(p, "w", encoding="utf-8").write(t)'

# Fix pass of the review: a penalty with no person (C1), a transfer through a reschedule (C2),
# many entries per key (I9).
case_fails no-show-by-an-undeclared-rule 'which is not a check-in rule that its service type declares \(APT-041, APT-042\)' \
  'd = rj(NS); b = d["bookings"][0]; a = {"actorId": "svc-booking", "role": "service", "subjectPartyId": b["subjectPartyId"], "assurance": "verified"}
b["noShow"]["actor"] = a; b["stateHistory"][1]["actor"] = a; b["stateHistory"][1]["ruleApplied"] = "whatever-the-job-says"; wj(NS, d)'
case_fails consequence-by-a-decision-record-alone 'applies its consequence without a person who decides it \(APT-044\)' \
  'd = rj(NS); k = d["bookings"][0]["consequences"][0]; k["actor"] = {"actorId": "svc-rules", "role": "service", "subjectPartyId": k["actor"]["subjectPartyId"], "assurance": "verified"}; k["decisionRecordId"] = "019c7a00-0e00-7000-8000-0000000000ee"; wj(NS, d)'
case_fails penalty-with-no-person 'applies its consequence without a person who decides it \(APT-044\)' \
  'd = rj(NS); b = d["bookings"][0]; a = {"actorId": "svc-booking", "role": "service", "subjectPartyId": b["subjectPartyId"], "assurance": "verified"}
b["noShow"]["actor"] = a; b["stateHistory"][1]["actor"] = a; b["stateHistory"][1]["ruleApplied"] = "whatever-the-job-says"
del b["noShow"]["reversal"]; b["stateHistory"] = b["stateHistory"][:2]; b["state"] = "no-show"
k = b["consequences"][0]; k["actor"] = dict(a, actorId="svc-rules"); k["decisionRecordId"] = "019c7a00-0e00-7000-8000-0000000000ee"; del k["withdrawnAt"]; del k["withdrawnReason"]; wj(NS, d)'
case_fails reschedule-to-another-subject 'does not keep the subject of the booking it replaces \(APT-037, APT-096\)' \
  'd = rj(PB); b = d["bookings"][1]; other = "019c7a00-0003-7000-8000-0000000009ff"; b["subjectPartyId"] = other
for h in b["stateHistory"]: h["actor"]["subjectPartyId"] = other
for h in b["stateHistory"]:
  if h["actor"]["role"] == "applicant": h["actor"]["actingPartyId"] = other
if b.get("checkIn"): b["checkIn"]["actor"]["subjectPartyId"] = other
wj(PB, d)'
case_fails two-entries-one-pseudonym 'holds more than one entry for one pseudonym \(APT-061\)' \
  'd = rj(WR); e = {x["position"]: x for x in d["queueEntries"]}; e[4]["bindingPseudonym"] = e[3]["bindingPseudonym"]; wj(WR, d)'

# Leaks through names (I1) and the calendar file (I2, I4).
case_fails public-name-names-the-program 'its public name names the program .* of a sensitive service \(APT-020\)' \
  'd = rj(PB); d["servicePoints"][0]["publicName"]["en"] = "Passport application in person, Maple Street"; wj(PB, d)'
case_fails reminder-text-names-the-program 'is a reminder that names the program of a sensitive service \(APT-071\)' \
  'd = rj(PB); d["notifications"][2]["text"] += " Passport application in person."; wj(PB, d)'
case_fails reminder-uses-the-own-name 'names the service point by its name, not by its public name \(APT-071\)' \
  'd = rj(PB); d["servicePoints"][0]["name"]["en"] = "Example Addiction Services, Maple Street"; d["notifications"][2]["text"] += " Example Addiction Services, Maple Street."; wj(PB, d)'
case_fails sensitive-queue-says-its-name 'serves a sensitive service, yet its calls say the name of the queue \(APT-052\)' \
  'd = rj(WT); d["queues"][1]["announcesQueueName"] = True; wj(WT, d)'
case_fails ics-summary-not-the-public-name 'its SUMMARY does not name the service point by its public name \(APT-074\)' \
  'd = rj(QN); d["servicePoints"][0]["publicName"]["fr"] = "Bureau neutre"; wj(QN, d)'
case_fails ics-holds-the-secret-link 'holds the secret manage link of its booking \(APT-073, APT-074\)' \
  'd = rj(PB); u = d["bookings"][1]["manageLink"]["uri"].encode(); ics(PB, 1, lambda b: b.replace(b"URL:https://booking.example.org/manage\r\n", b"URL:" + u + b"\r\n"))'
case_fails link-without-second-factor 'its manage link changes or cancels it without a second factor \(APT-073, APT-096\)' \
  'd = rj(PB); d["bookings"][1]["manageLink"]["secondFactor"] = False; wj(PB, d)'
case_fails ics-publish-without-organizer 'has no ORGANIZER with a mailto: address and the name of the body \(APT-074\)' \
  'ics(PB, 1, lambda b: b.replace(b"ORGANIZER;CN=Example Federal Body:mailto:no-reply@booking.example.org\r\n", b""))'
case_fails ics-vtimezone-form-not-read 'its VTIMEZONE America/Toronto gives another offset than -0500' \
  'ics(PB, 1, lambda b: b.replace(b"BYMONTH=11;BYDAY=1SU", b"BYMONTH=11;BYDAY=1SU;UNTIL=20061029T060000Z"))'

# The person is heard before a consequence (I3), and the program terms stay out of the profile (I7).
case_fails rebooking-block-before-the-excuse-period 'applies a rebooking-block before the excuse period ends \(APT-045\)' \
  'p = ry(QC); pol = p["noShowPolicies"][0]; pol["consequence"] = "rebooking-block"; del pol["feeItem"]; wy(QC, p)
d = rj(NS); d["bookings"][0]["consequences"][0]["kind"] = "rebooking-block"; wj(NS, d)'
case_fails consequence-before-the-excuse-deadline 'applies its consequence before its excuse deadline has passed \(APT-045\)' \
  'd = rj(NS); d["serviceTypes"][0]["noShowTerms"]["timing"] = "after-excuse-period"; wj(NS, d)'
case_fails consequence-after-a-failed-move 'after a move by the body whose notice did not reach the person \(APT-045, APT-046\)' \
  'd = rj(NS); n = dict(d["notifications"][0], id="019c7a00-0d00-7000-8000-0000000000ab", kind="time-change", template="changement-heure", sentAt="2026-11-10T14:00:00Z", deliveryStatus="failed", failedAt="2026-11-10T14:00:20Z"); d["notifications"].append(n); wj(NS, d)'
case_fails consequence-after-a-sent-move 'after a move by the body whose notice did not reach the person \(APT-045, APT-046\)' \
  'd = rj(NS); n = dict(d["notifications"][0], id="019c7a00-0d00-7000-8000-0000000000ab", kind="time-change", template="changement-heure", sentAt="2026-11-10T14:00:00Z", deliveryStatus="sent"); d["notifications"].append(n); wj(NS, d)'
case_fails consequence-before-enough-misses 'fewer than the 2 of its policy \(APT-043, APT-045\)' \
  'p = ry(QC); pol = p["noShowPolicies"][0]; pol["missesBeforeConsequence"] = 2; pol["countingPeriod"] = "P12M"; wy(QC, p)'
case_fails misses-without-counting-period 'counts several misses without a counting period \(APT-043\)' \
  'p = ry(QC); p["noShowPolicies"][0]["missesBeforeConsequence"] = 2; wy(QC, p)'
case_fails policy-without-program-terms 'names a no-show policy without the terms of its program \(APT-043\)' \
  'd = rj(NS); del d["serviceTypes"][0]["noShowTerms"]; wj(NS, d)'
case_fails program-terms-relax-the-law 'its excusePeriod differs from the excusePeriod that its policy takes from the law \(APT-043\)' \
  'p = ry(QC); p["noShowPolicies"][0]["excusePeriod"] = "P60D"; wy(QC, p)'

# Calendars of deadlines are not closure calendars (I5), retention by its trigger (I6), time zone data (I8).
case_fails closes-on-an-incomplete-calendar 'which its profile marks incomplete \(APT-013, APT-025\)' \
  'd = rj(PB); d["availabilities"][0]["calendar"] = "ca-federal-national"; wj(PB, d)'
case_fails linked-booking-kept-short 'serves an application, yet its service type keeps it in booking-short' \
  'd = rj(PB); d["serviceTypes"][0]["retentionClass"] = "booking-short"
for b in d["bookings"]: b["retentionClass"] = "booking-short"
wj(PB, d)'
case_fails slot-under-another-release 'so its instants cannot be checked \(APT-027, DAT-033\)' \
  'd = rj(PB); d["slots"][0]["tzdbRelease"] = "2026e"; wj(PB, d)'
case_fails kept-time-in-a-gap-not-referred 'picked an instant instead of referring the booking to a person \(APT-028\)' \
  'd = rj(QN); d["tzRevalidations"][0]["results"][0]["start"] = {"localDateTime": "2026-11-01T01:30:00", "timeZone": "America/Toronto"}; wj(QN, d)'

# A zone rule that moves a booking (I8): the resources are checked again and the booking records the new instant.
case_fails time-change-without-resource-check 'without checking its resources again \(APT-028\)' \
  'd = rj(ZR); del d["tzRevalidations"][0]["results"][0]["resourcesRecheckedAt"]; wj(ZR, d)'
case_fails time-change-keeps-the-old-instant 'changed the instant of a booking that still records the old one \(APT-028\)' \
  'd = rj(ZR); b = d["bookings"][0]; b["startAt"] = "2026-11-20T16:00:00Z"; b["endAt"] = "2026-11-20T16:20:00Z"; wj(ZR, d)'
case_fails time-change-without-new-export 'its latest calendar export was not made under the release that the booking records \(APT-028, APT-074\)' \
  'd = rj(ZR); d["calendarExports"] = d["calendarExports"][:1]; d["bookings"][0]["calendarSequence"] = 0; wj(ZR, d)'

# Group sessions (I11): a resource counts slots, a slot counts bookings.
case_fails two-sessions-on-one-agent '2 slots overlap with that of booking .*, more than its capacity 1 \(APT-032\)' \
  'd = rj(MR); s = copy.deepcopy(d["slots"][2]); s["id"] = "019c7a00-0400-7000-8000-00000000000d"; d["slots"].append(s); d["bookings"][3]["slotIds"] = [s["id"]]; wj(MR, d)'
case_fails group-slot-over-capacity '2 bookings take it, more than its capacity 1 \(APT-022, APT-032\)' \
  'd = rj(MR); d["serviceTypes"][1]["capacityPerSlot"] = 1; d["slots"][2]["capacity"] = 1; wj(MR, d)'

# Reason codes that keep statistics of cancellations by persons fair (APT-036).
case_fails no-show-reversal-without-reason-code 'without the reason excused-after-no-show \(APT-036\)' \
  'd = rj(NS); d["bookings"][0]["stateHistory"][2]["reason"] = "reasonable-excuse"; wj(NS, d)'
case_fails hold-end-without-reason-code 'without the reason hold-expired or person-left \(APT-036\)' \
  'd = rj(PB); b = d["bookings"][0]; h = b["stateHistory"]; b["stateHistory"] = [dict(h[0], state="held"), dict(h[1], state="cancelled-by-person", reason="changed-mind")]; b["state"] = "cancelled-by-person"; wj(PB, d)'

# Accepted changes: the check does not refuse what the rules allow.
case_passes no-show-by-a-declared-rule \
  'd = rj(NS); b = d["bookings"][0]; a = {"actorId": "svc-booking", "role": "service", "subjectPartyId": b["subjectPartyId"], "assurance": "verified"}
b["noShow"]["actor"] = a; b["stateHistory"][1]["actor"] = a; b["stateHistory"][1]["ruleApplied"] = "no-check-in-by-grace-end"; wj(NS, d)'
case_passes rebooking-block-after-the-excuse-period \
  'p = ry(QC); pol = p["noShowPolicies"][0]; pol["consequence"] = "rebooking-block"; del pol["feeItem"]; wy(QC, p)
w = rj(WR); w["serviceTypes"][0]["noShowTerms"]["timing"] = "after-excuse-period"; wj(WR, w)
d = rj(NS); st = d["serviceTypes"][0]; st["noShowTerms"]["timing"] = "after-excuse-period"; b = d["bookings"][0]
b["stateHistory"] = b["stateHistory"][:2]; b["state"] = "no-show"; del b["noShow"]["reversal"]
k = b["consequences"][0]; k.update(kind="rebooking-block", decidedAt="2026-12-18T15:00:00Z", noticeId="019c7a00-0d00-7000-8000-0000000000ac"); k["actor"]["authorityCheckedAt"] = "2026-12-18T15:00:00Z"
for x in ("feeOrderId", "withdrawnAt", "withdrawnReason"): del k[x]
d["notifications"].append(dict(d["notifications"][2], id="019c7a00-0d00-7000-8000-0000000000ac", template="avis-blocage", sentAt="2026-12-18T15:00:00Z")); wj(NS, d)'

case_passes second-reminder-on-the-day \
  'd = rj(PB); n = dict(d["notifications"][2], id="019c7a00-0d00-7000-8000-0000000000aa", sentAt="2026-11-26T12:00:00Z"); d["notifications"].append(n); wj(PB, d)'
case_passes non-sensitive-service-names-its-program \
  'd = rj(QN); d["serviceTypes"][0]["sensitive"] = False; d["notifications"][1]["namesProgram"] = True; wj(QN, d)'
case_passes declared-hold \
  'd = rj(PB); st = d["serviceTypes"][0]; st["holdPolicy"] = "hold"; st["holdDuration"] = "PT10M"; st["holdEssential"] = False; wj(PB, d)'
case_passes essential-hold-with-reason \
  'd = rj(PB); st = d["serviceTypes"][0]; st["holdPolicy"] = "hold"; st["holdDuration"] = "PT10M"; st["holdEssential"] = True; st["holdEssentialReason"] = {"en": "Slots are released in bulk and shared fairly.", "fr": "Les plages horaires sont ouvertes en bloc et partagées équitablement."}; wj(PB, d)'
# A presumed receipt of the profile lets a sent letter count once its period ends before the start (APT-046).
case_passes consequence-after-a-presumed-letter \
  'd = rj(NS); n = dict(d["notifications"][0], id="019c7a00-0d00-7000-8000-0000000000ab", kind="time-change", channel="post", template="changement-heure", sentAt="2026-11-10T14:00:00Z", deliveryStatus="sent"); d["notifications"].append(n); wj(NS, d)
p = ry(QC); p["presumedReceipts"] = [{"channel": "post", "period": "P5D", "sourceId": "interpretation-act-qc"}]; wy(QC, p)'
case_fails presumed-letter-period-not-ended 'after a move by the body whose notice did not reach the person \(APT-045, APT-046\)' \
  'd = rj(NS); n = dict(d["notifications"][0], id="019c7a00-0d00-7000-8000-0000000000ab", kind="time-change", channel="post", template="changement-heure", sentAt="2026-11-10T14:00:00Z", deliveryStatus="sent"); d["notifications"].append(n); wj(NS, d)
p = ry(QC); p["presumedReceipts"] = [{"channel": "post", "period": "P10D", "sourceId": "interpretation-act-qc"}]; wy(QC, p)'
case_fails presumed-receipt-without-source 'presumed receipt on post cites no-such-source, which is not a source of the profile \(APT-011\)' \
  'p = ry(QC); p["presumedReceipts"] = [{"channel": "post", "period": "P5D", "sourceId": "no-such-source"}]; wy(QC, p)'
case_fails ticket-unpadded-number "'B0041', which does not match the pattern of TicketCode" \
  'd = rj(WT); t = d["tickets"][3]; t["code"] = "B0041"; wj(WT, d)'
case_passes ticket-past-999 \
  'd = rj(WT); t = d["tickets"][3]; t["number"] = 1000; t["code"] = "B1000"; wj(WT, d)'
# The default build of the time zone database, which the tzdata package holds, makes
# America/Blanc-Sablon a link; a system build with backzone keeps it as a zone of its own.
if python3 -c 'import tzdata' >/dev/null 2>&1; then
  case_passes legal-zone-by-its-link-name \
    'p = ry(QC); p["legalTimeZones"][1]["timeZone"] = "America/Blanc-Sablon"; wy(QC, p)'
else
  echo "note: the tzdata package is not installed, so the link names of the database are not tested"
fi

[ $fail -eq 0 ] && echo "PASS: every case"
exit $fail
