---
name: memory-retention-audit
description: Investigate sustained BEAM memory growth. Use for suspected leaks in ETS, caches, mailboxes, long-lived LiveViews, retained binaries or the atom table.
---

# Memory Retention Audit

Read AGENTS.md, CLAUDE.md and applicable rules. Report by default. Edit only on an implementation request or in audit-tree apply mode.

```sh
rg -n 'vm\.memory|atom_count|telemetry_poller' lib config
rg -n ':ets\.|:persistent_term|Cachex|Process\.send_after|start_async|stream_insert' lib
```

1. Identify the retaining process, table or cache, its lifetime, key cardinality and cleanup path. Check success, cancellation, timeout, disconnect and owner exit. Follow TTL eviction through actual deletion. For sub-binaries compare byte size with `:binary.referenced_byte_size/1`. Use `beam-performance-audit` for copy costs and `atom-safety-audit` for creation sites.
2. For local runtime evidence, find this checkout's dev node and use Tidewave `project_eval` when the project has it, otherwise IEx. Check the returned working directory before attributing measurements. A proxy listing tools does not prove the app is reachable. If unavailable, report static candidates and the missing measurement. In an audit tree coordinate runtime work with the root.

```elixir
%{
  cwd: File.cwd!(),
  atoms: :erlang.system_info(:atom_count),
  limit: :erlang.system_info(:atom_limit),
  bytes: :erlang.memory([:atom, :atom_used, :ets, :binary, :processes_used])
}
```

3. Warm up the same code paths. Compare equal bounded batches of a synthetic operation on the same node with an idle control. Sample before, after and after expected cleanup. Check per-owner `Process.info(pid, [:memory, :message_queue_len])` and `:ets.info(table, :size)`. ETS `:memory` is in words. Record restarts, code reloads and unrelated traffic. Avoid mailbox contents, table contents, customer data and forced GC on shared nodes.
4. Distinguish growth per unique key from repeated work on the same key. A single sample, cold module loading or a temporary allocation peak cannot establish a leak. Verify a suspected fix with the same workload and a deterministic lifecycle assertion such as removal after owner exit. Avoid brittle absolute VM memory thresholds.

Report owner, retention path, workload, units, sample deltas, recovery window and confidence. Separate local results, production evidence and unmeasured risks.
