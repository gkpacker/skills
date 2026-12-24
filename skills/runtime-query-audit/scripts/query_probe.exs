# Evaluate this reviewed file once (Tidewave or IEx), then pass the returned function
# the Repo query event and a bounded read that awaits its tasks. Keep SQL and binds
# on the caller.
fn event, read ->
  ref = make_ref()

  tasks = :counters.new(1, [:atomics])

  handler = fn _, timings, metadata, {owner, key, counter} ->
    cond do
      self() == owner ->
        identity = {metadata[:source], metadata[:query], metadata[:params]}
        Process.put(key, [{identity, timings} | Process.get(key, [])])

      owner in Process.get(:"$callers", []) ->
        :counters.add(counter, 1, 1)

      true ->
        :ok
    end
  end

  :ok = :telemetry.attach(ref, event, handler, {self(), ref, tasks})

  try do
    {elapsed_us, result} = :timer.tc(read)
    events = Process.get(ref, [])

    repeats =
      events
      |> Enum.frequencies_by(&elem(&1, 0))
      |> Enum.reduce(%{}, fn
        {{source, query, params}, count}, acc when is_binary(query) and is_list(params) and count > 1 ->
          Map.update(acc, source, count - 1, &(&1 + count - 1))

        _, acc ->
          acc
      end)

    totals =
      for metric <- [:queue_time, :query_time, :decode_time, :total_time], into: %{} do
        values = for {_, timings} <- events, time = timings[metric], is_integer(time), do: time

        {metric, %{samples: length(values), us: System.convert_time_unit(Enum.sum(values), :native, :microsecond)}}
      end

    queries = length(events)
    task_queries = :counters.get(tasks, 1)

    {result,
     %{
       elapsed_us: elapsed_us,
       queries: queries,
       task_queries: task_queries,
       total_queries: queries + task_queries,
       extra_reads: repeats,
       timings: totals
     }}
  after
    :telemetry.detach(ref)
    Process.delete(ref)
  end
end
