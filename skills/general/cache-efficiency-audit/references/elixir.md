# Elixir notes for cache-efficiency-audit

Find the caches with `rg -n ':ets\.new|:persistent_term|Cachex|Nebulex|ConCache|Cache\.(get|put|fetch)|ttl' lib config`.

Use a separate server and unused table name. Pass matching clock, TTL, server and table to reads. Stop the isolated owner in `after`.
