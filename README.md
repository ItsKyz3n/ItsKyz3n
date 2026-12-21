# Kyz3n · Minecraft server developer

I build Java plugins for Paper servers. I’m interested in making busy survival worlds run smoothly while keeping the mechanics players rely on.

## What I work on

- **Server performance** — tracking slow ticks, chunk activity and changes in player latency.
- **Redstone and automation** — testing ways to slow down expensive clocks under load while keeping farms running.
- **Fair play** — building anti-cheat and item duplication checks with a focus on avoiding false positives.

## A question I keep coming back to

*When players report lag, is the server falling behind, or are their connections getting slower?*

I compare tick times with changes in ping across the server. If ticks are healthy, I leave the farms alone. When I do change a clock, I check the farm’s output as well as the tick times.

**Tools I use** · Java 21 · Paper API · Maven · Git
