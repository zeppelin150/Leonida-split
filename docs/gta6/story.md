# Story structure and where the branch goes

## Chapters (from guides, December 2026)

Five chapters, about 91 to 93 story missions depending on how a guide counts.

| Chapter | Name | Notes |
|---|---|---|
| Prologue | | |
| 1 | | 22 missions; Combat Focus unlocks in "Down to Earth" |
| 2 | Paradise Lost | 13 missions |
| 3 | Tits Ass Drug Money | 26 missions; ends with The Cartel Heist |
| 4 | Vice City, Baby | 25 missions, Ocean Beach → Starting From Zero. Jason and Lucia **split up for a long run of solo missions** before coming back together for the last few. "Sunset" is the point of no return; "Starting From Zero" ends the chapter |
| 5 | Top of the World, Ma | 7 missions |

## Where to branch

Chapter four already separates Lucia and Jason for a stretch, which is the natural seam for this mod. Two candidate points:

1. **After "Starting From Zero"** (cleanest): the chapter is over, so nothing half-finished is left in the vanilla flow. The branch replaces chapter five.
2. **At "Sunset"** (the point of no return): earlier and more dramatic, but chapter-four missions after it would need suppressing too.

Start with option 1.

## Mission ids we have

From the gta6-hash-database save tables (MIT). Story missions are recorded by content id; only some have internal mission ids yet.

| Title | Content id | Kind |
|---|---|---|
| Prologue | `98c85f2a` | story |
| Down to Earth | `3aa96629` | story |
| VCIA Takedown | `360a9f27` | story |
| The End of the Road | `9530ab91`, `96f9a142`, `9fd04b65` | story (three ids) |
| Coming Home | `e5a812fe` | story |
| Just a Scratch | `d244cb70`, `e48c934a` | story |

The table doesn't list "Starting From Zero" or "Sunset" yet. Getting their content ids is the first research task: a save made right after "Starting From Zero" and one right before it, compared in Save Garage, would show the id and the flags that flip.

## How the GTA VI host should detect and hold the branch

1. **Detect.** Poll `_HAS_FLOW_FLAG(<flag for Starting From Zero complete>)` (needs the flag hash) or the mission's completion record (`STATS.CHAL_MISSION_IS_GOAL_COMPLETE`). When it flips, call `app:offer_branch()`.
2. **Hold.** Chapter-five missions must not start. In order of effort:
   - keep the next mission's trigger from firing (named script entities and areas via `VI_GET_SCRIPT_*_BY_NAME`),
   - set or clear the flow flags chapter five waits on,
   - a script patch program that overrides the flow method (engine.md).
3. **Apply the time skip.** Outfits through `PERSCHAR`, safehouses for each character, the clock and date (`CLOCK.SET_CLOCK_DATE` can move the calendar two years).

Every step needs a running PC build to confirm.
