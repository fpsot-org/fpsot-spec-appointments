# Rules

Machine-checkable rules for this specification, such as linter configuration or repository settings.
Each rule cites the requirement ID it enforces.

The structural checks of the examples live in `examples/check-examples.py`, which cites the rule behind each failure, such as APT-027 for a booking stored without its zone, APT-061 for a scheduled release without a random draw, and APT-075 for a calendar export whose SEQUENCE does not grow.
