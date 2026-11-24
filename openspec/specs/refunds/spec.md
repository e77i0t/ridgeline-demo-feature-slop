## Purpose
Refund rules for Ridgeline Pass lift tickets. Times are measured to first lift,
08:30 America/Denver on the ticket's ski date.

## Requirements
### Requirement: REF-001 Full refund at least 48 hours before first lift
The service SHALL refund 100% of the ticket price when a refund for an unused day ticket is requested 48 hours or more before first lift.

#### Scenario: REF-001.a Exactly 48 hours before first lift
- **WHEN** a refund is requested for an unused 12000-cent day ticket exactly 48 hours before first lift
- **THEN** the response is 200 with refund_percent 100 and refund_amount_cents 12000
- **AND** the ticket status is REFUNDED

#### Scenario: REF-001.b Ten days before first lift
- **WHEN** a refund is requested for an unused day ticket 240 hours before first lift
- **THEN** the response is 200 with refund_percent 100
- **AND** the ticket status is REFUNDED

### Requirement: REF-002 Used tickets are never refundable
The service MUST reject a refund for a ticket that has been scanned at a lift gate, whenever it is requested.

#### Scenario: REF-002.a Used ticket ten days before the ski date
- **WHEN** a refund is requested for a ticket with status USED 240 hours before first lift
- **THEN** the response is 409 with error ticket_used

### Requirement: REF-003 No refund inside 48 hours
The service SHALL reject a refund requested less than 48 hours before first lift.

#### Scenario: REF-003.a One hour before first lift
- **WHEN** a refund is requested for an unused day ticket 1 hour before first lift
- **THEN** the response is 409 with error outside_refund_window

#### Scenario: REF-003.b 47 hours before first lift
- **WHEN** a refund is requested 47 hours before first lift
- **THEN** the response is 409 with error outside_refund_window
- **AND** the ticket status stays ACTIVE

### Requirement: REF-004 Season passes are not refunded here
The service SHALL reject a refund for a season pass on the day-ticket refund endpoint.

#### Scenario: REF-004.a Season pass refund request
- **WHEN** a refund is requested for a season pass
- **THEN** the response is 409 with error season_pass

### Requirement: REF-005 Full refund when the resort closes
The service SHALL refund 100% of the ticket price for an unused day ticket whose ski date is a declared closure day, regardless of the refund window, when the refund is requested no later than 14 days after the ski date.

#### Scenario: REF-005.a Refund requested after first lift on a closure day
- **WHEN** 2027-01-16 is a declared closure day and a refund is requested for an unused 12000-cent day ticket for that date at 10:00 resort time on 2027-01-16
- **THEN** the response is 200 with refund_percent 100 and refund_amount_cents 12000
- **AND** the ticket status is REFUNDED
