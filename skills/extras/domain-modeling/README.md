# Domain Modeling

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Turn a disputed term into a glossary entry with a definition, an owner and a case where the term would be wrong.

## When is an order complete?

> Support calls an order complete after delivery. Fulfillment uses the word after dispatch. Propose glossary entries we can test against returns.

Bring existing definitions, the modules that own each event and a real disagreement. A draft can stay in the conversation until you choose to save it.

**Example glossary**

| Term | Meaning | Counterexample | Owner |
|---|---|---|---|
| Dispatched | Carrier accepted the parcel | Label printed | Fulfillment |
| Delivered | Carrier confirmed arrival | Parcel in transit | Delivery tracking |

A returned parcel can have both events in its history. A split order can have one delivered parcel and another still in transit. These examples expose a separate decision about when the order as a whole closes.

[Use the agreed terms in an API](../api-and-interface-design/README.md)

## When to use this skill

**Use when**<br>
Two teams use the same word for different events, or several words for one event.

**Not for**<br>
Product strategy or a repository-wide rename.

**Invoke**<br>
Ask to clarify a term and supply two cases where its meaning differs.

[Skill instructions](SKILL.md)
