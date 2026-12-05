# Agent notes

Open this index, then the one file the task needs.

| File | Open it when |
|---|---|
| `PROJECT_CONTEXT.md` | You need why we build this, the design principles, or how Supabase fits |
| `gap-work.md` | You need how work is chosen, or you are about to name the next gap |
| `epics.md` | You need the big areas still open between the repo and the end state, before naming a gap |
| `team-manifest.md` | You need what we will not cut, or what we say out loud |
| `working-rules.md` | You are about to edit code |
| `system-design.md` | You are new to the repo, you need the parts, stores, failure handling, or deploy picture, or you added a part, setting, dependency, or contract shape |
| `code-flow.md` | You need to know how a run flows through the code, or you changed which module calls which |
| `plan.md` | You need the risk rule, the event schema, or a past decision |
| `progress.md` | You need what is already built |
| `research.md` | You need the ERCOT source notes |
| `price-live.md` | You are changing the live LZ_NORTH price fetch or how zone prices are stamped on the tick |
| `dam-forecast.md` | You are changing the ERCOT day-ahead (DAM) fetch, the `var/dam/` cache or DAM fixtures, the Next 24 h price panel, or running `fetch_dam_prices.py` / `backtest_dam.py` |
| `reservegate-summarized.md` | You need the product in one sitting |
| `reservegate.md` | You need the hackathon build plan and the frozen tick |
| `plan-of-attack.md` | Never: pointer to `reservegate.md` |
| `plans/operator-console.md` | You are designing the operator console past the hackathon data limits |
| `backend.md` | You are changing `server/`, the `/v1` API, the Render deploy, or the Vercel wall deploy |
| `feeds-proxy.md` | You are changing ERCOT auth, `/v1/feeds`, or Vite ERCOT keys |
| `plans/fleet-telemetry.md` | You are changing the last-reading `charge_state` / `power_kw` columns on `/fleet` or `GET /v1/homes` |
| `plans/operator-console-prompts.md` | You are launching a parallel agent to build that console |
| `plans/fleet-persist-prompts.md` | You are launching a parallel agent to persist the 10k fleet in Supabase |
| `plans/fleet-controller-prompts.md` | You are launching parallel agents to run the 10k fleet through the controller |
| `plans/capacity-planning-prompts.md` | You are launching parallel agents to charge when the LZ price is cheap and sell when it is high |
| `stress-strip.md` | You are changing the Storm Prep numbers under the wall metrics |
| `calm-meter.md` | You are changing the calm N/2 meter or the Risk caption on the wall |
| `zone-lens.md` | You are changing zone drill-in from the map or the ack row |
| `fleet-intent.md` | You are changing the fleet intent line on the banner |
| `policy-intent.md` | You are changing charge / hold / discharge intent from price and floor |
| `fleet-scale.md` | You are changing how the map, ack rail, or fleet list handle large fleets |
| `zone-acks.md` | You are changing zone ack totals, the supervisor rollup, or the AckRail bars |
| `demo-fleet.md` | You are changing the fleet size Live, Replay or Fleet shows, which `public.homes` rows the API reads, the `/v1/homes` source headers, or the Fleet page county split |
| `fleet-rollups.md` | You are seeding a large fleet, persisting `var/fleet/`, or serving `GET /v1/fleet/rollups` |
| `runtime-mode.md` | You are changing Live versus Demo, the tick scrubber, or the pinned clock |
| `wall-snapshot.md` | You are changing the header tiles or the Demo/Live snapshot they read |
| `reports-drawer.md` | You are changing the Reports panel on the wall |
| `interval-strip.md` | You are changing the bottom tape chart or the live interval strip |
| `persist-run.md` | You are copying an engine run into Supabase `public.runs` |
| `persist-homes.md` | You are copying `var/fleet/homes.json` into Supabase `public.homes` |
| `persist-telemetry.md` | You are copying last readings from `var/fleet/telemetry.json` onto `public.homes` |
| `fleet-telemetry.md` | You are showing last charge state and power on `/fleet` |
| `archive-feeds.md` | You are serving snapshot price/outage from `ercot_prices` / `ercot_postings` |
| `live-ingest.md` | You are changing the laptop live worker, `event=live` rows, or Live snapshot ingest |
| `epic-3-controller.md` | You are changing the fleet, the allocator, the scoreboard, or the orchestration runtime |
| `failure-modes.md` | You are switching on simulated faults (bad network, crashing or lying homes) in a tape or `.env` |
| `telemetry-vpp.md` | You are changing the battery telemetry feed, per-home state, zone or plant rollups, grid-down backup, or charge planning |
| `grid-flow.md` | You are changing the `/flow` page, the scenario session worker, scenario tapes, archived NWS alerts and the named-county floor, or grid down |
| `mode-stale-hold.md` | You are changing snapshot mode overlay, the fleet intent banner, or the Hold/Auto POST path |
| `operator-settings.md` | You are changing the operator settings table, the mode POST persist, or how the live worker reads HOLD / AUTO |
| `mobile-layout.md` | You are changing phone-portrait layout, safe-area padding, Replay rails on small screens, or the fleet table card stack |
| `no-prose-audit.md` | You are adding or deleting an agent rule, or running the prose ablation |
