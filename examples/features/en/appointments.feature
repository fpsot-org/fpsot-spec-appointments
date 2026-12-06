# language: en
# SPDX-License-Identifier: Community-Spec-1.0
# Scenarios of the FPSOT appointments specification (APT-102), on the synthetic files of examples/.
# Each scenario states its dates, its zones, its states and its references, and the French version
# holds the same steps with the same quoted values (TST-032).
Feature: Book, serve and record appointments and walk-in visits

  @APT-037 @APT-038 @APT-071 @APT-075
  Scenario: A passport-style booking tied to an application is rescheduled and reminded
    Given the service type "passport-in-person" under the profile "ca-federal" with no slot hold
    And the application with the reference "4TQ8-RM2X-B"
    When the person books "2026-11-24T10:00:00" in the time zone "America/Toronto"
    Then the booking has the reference "K7WD-3NP0-R" and the instant "2026-11-24T15:00:00Z"
    And its calendar export has the sequence "0" and the status "confirmed"
    When the person reschedules to "2026-11-26T14:00:00" on "2026-11-18T16:00:00Z"
    Then the first booking is "rescheduled" and the new one "replaces" it with the same reference "K7WD-3NP0-R"
    And the new calendar export keeps the UID "7c1e5a2f-9b4d-4e8a-b3f6-2d9c0a7e5b14" with the sequence "1"
    And a reminder goes by "sms" on "2026-11-24T19:00:00Z" that names the service point and the time, and not the program

  @APT-020 @APT-027 @APT-028
  Scenario: A Québec service point east of the 63rd meridian keeps its time across a change of the clocks elsewhere
    Given the service point "point-de-service-exemple-basse-cote-nord" in the time zone "America/Blanc-Sablon"
    When the person books on "2026-10-20T13:00:00Z" for "2026-11-03T10:00:00" in French
    Then the booking has the instant "2026-11-03T14:00:00Z" under the release "2026f"
    When the service moves from the release "2026e" to the release "2026f" on "2026-10-28T12:00:00Z"
    Then the re-validation finds the booking "unchanged"

  @APT-032 @APT-081
  Scenario: One booking takes an agent, a step-free room and an interpreter at once
    Given the service type "entrevue-exemple" and the adjustments "interpretation-lsq" and "step-free-room"
    When staff book by "telephone" for "2026-11-19T10:00:00" in the time zone "America/Toronto"
    Then the booking "MZ6C-1T8R-7" takes "agent-entrevue-1", "salle-a" and "interprete-lsq" in one step
    And the booking "PB3N-7K00-4" at the same time takes "agent-entrevue-2" and "salle-b"

  @APT-050 @APT-051 @APT-053 @APT-055
  Scenario: Walk-in tickets go through call, recall, priority, transfer and service
    Given the queues "B" and "P" of the service point "example-service-centre-maple" on "2026-11-20"
    When the ticket "B042" of the priority class "accommodation" is called at counter "2" before "B041"
    Then the call records the rule "priority-accommodation"
    And the ticket "B041" is called twice at counter "3", served, and transferred to the ticket "P012"
    And the ticket "B043" is called "3" times and becomes "no-show"

  @APT-060 @APT-061 @APT-063 @APT-066
  Scenario: A scheduled release draws a random order at its opening and admits with signed tokens
    Given the fairness rule published on "2026-10-26T14:00:00Z" and a pre-queue that opens at "2026-11-02T12:30:00Z"
    When the release opens at "2026-11-02T08:00:00" in the time zone "America/Toronto"
    Then the four entries of the pre-queue get random positions, and the later ones follow in arrival order
    And each admission token expires after "PT30M" and holds no personal data
    And the person in position "1" books "T5RX-2G9M-2" for "2026-12-08T09:00:00"

  @APT-095 @APT-075
  Scenario: The body cancels two bookings and offers rebooking ahead of new demand
    Given the bookings "D4KW-8N2Q-Q" and "V7F1-RJ6C-M" on "2026-11-27"
    When staff cancel both for the reason "staff-absence" on "2026-11-26T15:00:00Z"
    Then each person gets a notice and an offer that withholds a slot until "2026-11-28T23:00:00Z"
    And the calendar exports cancel with the status "cancelled" and the sequence "1"
    When the first person accepts on "2026-11-26T18:10:00Z"
    Then the new booking keeps the reference "D4KW-8N2Q-Q", has the sequence "2" and counts no change

  @APT-041 @APT-042 @APT-043 @APT-044 @APT-045
  Scenario: A no-show is recorded by staff, charged under the policy of the profile and reversed
    Given the service type "examen-pratique-exemple" with the policy "road-test-no-show-fee" of the profile "ca-qc"
    And a reminder whose delivery status is "failed" on "2026-11-15T14:00:00Z"
    When staff record the booking "W8C3-HZ10-B" as "no-show" on "2026-11-17T15:05:00Z"
    Then the fee applies with a notice and the excuse deadline "2026-12-17"
    When the person gives a reason and staff reverse the no-show on "2026-11-21T15:00:00Z"
    Then the booking is "cancelled-by-person" and the fee is withdrawn for "reasonable-excuse"

  @APT-027 @APT-028 @APT-075
  Scenario: A booking in Winnipeg moves its instant when Manitoba stops moving its clocks
    Given the service point "example-service-centre-winnipeg" in the time zone "America/Winnipeg"
    And the booking "N3HQ-6W2T-H" for "2026-11-20T10:00:00" made under the release "2026d" with the instant "2026-11-20T16:00:00Z"
    When the service moves from the release "2026d" to the release "2026f" on "2026-10-28T14:00:00Z"
    Then the booking keeps its local time and takes the instant "2026-11-20T15:00:00Z", with the outcome "instant-changed"
    And the person gets a "time-change" notice, the resources are checked again, and the calendar export takes the sequence "1"
