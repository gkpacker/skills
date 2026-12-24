# No production code that exists only for a test

Do not add a config key, an injection seam, a parameter, or a code path to `lib/` whose only caller is a test.

Why: a knob production never sets is dead config, a second branch through a hot path, and a false signal that the value is tunable.

Make the test faster or more isolated on the test side, or accept the cost. A `lib/` change is justified only when production itself needs the behavior (a real tunable, a real port for a real second adapter). Example: a hard-coded `SET LOCAL lock_timeout = '5s'` stays hard-coded; do not turn it into a runtime config value just so one contention test can wait 50 ms.

Litmus test: if the diff touches `lib/` and every new read of the value comes from `test/`, cut the `lib/` change.
