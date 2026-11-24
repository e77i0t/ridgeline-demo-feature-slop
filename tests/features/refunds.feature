# Human-readable twin of openspec/specs/refunds/spec.md.
# The scenario text is the contract. The pytest functions that carry the same
# IDs (tests/test_refunds.py) are the glue.
Feature: Refunds for day lift tickets

  Background:
    Given the resort timezone is "America/Denver" and first lift is at "08:30"
    And an unused day ticket priced at 12000 cents for ski date "2027-01-16"

  @REF-001
  Scenario: REF-001.a Exactly 48 hours before first lift
    When the customer requests a refund 48 hours before first lift
    Then the response status is 200
    And the refund percent is 100
    And the ticket status is "REFUNDED"

  @REF-003 @protected
  Scenario: REF-003.b 47 hours before first lift
    When the customer requests a refund 47 hours before first lift
    Then the response status is 409 with error "outside_refund_window"
    And the ticket status is "ACTIVE"

  @REF-005
  Scenario: REF-005.a Refund requested after first lift on a closure day
    Given 2027-01-16 is a declared closure day
    When the customer requests a refund at "2027-01-16T10:00:00-07:00"
    Then the response status is 200
    And the refund percent is 100
