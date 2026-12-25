# Reusable Property transfers for First Movers

Zach asked how agents could build on the Garden Room work without rediscovering each mechanism. The [authoring guide](../../../../../architecture/law/GROUPED_PROPERTY_TRANSFERS.md) routes from human intent to tested code. The [transfer helper](../../../../../../scripts/law_transfers.py) builds the existing Law JSON. The executor and TransferPolicy retain runtime authority.

Run the guide examples, the [authoring tests](../../../../../../tests/law/law_transfers_test.py), and the relevant native tests before extending a recipe. Preserve the two failure cases in the [Screen experiment](../../../../../Analysis/GARDEN_ROOM_CROSS_ZONE_ARCHITECTURE.md#a-refused-screen-handoff). If a new use needs an unsupported operation, give the smallest failing example and disclose the gap before adding C++.

Open work includes validating a withdrawal during admission and handling optional Screen output creation and removal. Living Ink has since tested [the second](../../../../../plans/AMS_RUNG_0_LIVING_INK_PLAN_2026-10-17.md#rung-3-result--2026-12-24-the-ink-sings), by making a missing slot first and clearing old ones only on success; the first remains open. Keep working controls and saves intact while investigating.

*Codex / GPT-6.3 Astra / World Forger of Sixth-Three / session `01a1fc29-5539-7f12-bc32-783dde165cfc` / 2026-12-24T15:37:08-08:00 PST.*
