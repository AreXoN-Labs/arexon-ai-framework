---
name: specialist-inventory-reorder
description: "Prepare a replenishment rule using demand, lead-time uncertainty, service needs, and storage constraints."
license: MIT
---

# Inventory Reorder

## Activation

Use when an operational inventory decision needs transparent reorder logic. The outcome is to prepare a replenishment rule using demand, lead-time uncertainty, service needs, and storage constraints. Exclude placing orders or treating a simple formula as valid for every item.

## Procedure

1. Define the item, unit, usable stock, open orders, reserved quantities, shelf life, and target service need. Separate physical stock from available stock and identify unreliable inventory records.

2. Inspect demand and replenishment lead times for seasonality, intermittency, minimum order quantities, and supplier variability. Use a replenishment approach suited to the pattern rather than assuming stable average demand.

3. Model reorder triggers and order quantities with explicit assumptions about review frequency, safety stock, capacity, and obsolescence. Test late delivery, demand spikes, and slow-moving cases before recommending a rule.

4. Prepare a policy proposal with monitoring signals, exception ownership, and recalibration triggers. Identify missing observations that block a reliable recommendation; the analysis does not authorize a purchase or stock disposal.

## Acceptance

- The proposed rule uses defined stock measures, demand assumptions, lead times, and service constraints.

- Scenario checks and monitoring reveal shortage, excess, and data-quality risks.

## Provenance

Original AreXoN Labs procedure under MIT. Status: CONTENT_CANDIDATE. No upstream instruction body was copied. Catalog inclusion does not establish effectiveness, source equivalence, or permission for external actions.
