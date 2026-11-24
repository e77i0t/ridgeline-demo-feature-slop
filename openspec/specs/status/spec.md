## Purpose
The public lift-status page.

## Requirements
### Requirement: STATUS-001 Closure days are published
The service SHALL report the resort as closed, with the reason, on a declared closure day.

#### Scenario: STATUS-001.a Declared closure day
- **WHEN** 2027-01-16 is a declared closure day
- **THEN** the status for 2027-01-16 is closed with reason storm

#### Scenario: STATUS-001.b Ordinary day
- **WHEN** a day is not a declared closure day
- **THEN** the status for that day is open
