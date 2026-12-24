ExUnit.start()

defmodule QueryProbeTest do
  use ExUnit.Case, async: false

  @event [:my_app, :repo, :query]

  setup do
    {:ok, _} = Application.ensure_all_started(:telemetry)
    {probe, _} = Code.eval_file("query_probe.exs", __DIR__)
    %{probe: probe}
  end

  test "groups exact reads in this process and excludes missing timing samples", %{probe: probe} do
    emit = fn param ->
      :telemetry.execute(@event, %{query_time: System.convert_time_unit(7, :microsecond, :native)}, %{
        source: "examples",
        query: "SELECT private_value",
        params: [param]
      })
    end

    assert {:result, stats} =
             probe.(@event, fn ->
               emit.("secret")
               emit.("other")
               emit.("secret")
               fn -> emit.("secret") end |> Task.async() |> Task.await()
               :result
             end)

    assert stats.queries == 3
    assert stats.task_queries == 1
    assert stats.total_queries == 4
    assert stats.extra_reads == %{"examples" => 1}
    assert stats.timings.query_time == %{samples: 3, us: 21}
    assert stats.timings.queue_time.samples == 0
    refute inspect(stats) =~ "secret"
    refute inspect(stats) =~ "private_value"
  end

  test "counts nested awaited workers and ignores concurrent unrelated calls", %{probe: probe} do
    handlers = :telemetry.list_handlers(@event)
    emit = fn -> :telemetry.execute(@event, %{}, %{query: "private_query", params: ["private_bind"]}) end

    {_, stats} =
      probe.(@event, fn ->
        owner = self()

        spawn(fn ->
          emit.()
          send(owner, :unrelated_done)
        end)

        assert_receive :unrelated_done, 1000

        1..3
        |> Task.async_stream(fn _ ->
          emit.()
          Task.await(Task.async(emit))
        end)
        |> Enum.to_list()
      end)

    assert stats.queries == 0
    assert stats.task_queries == 6
    assert stats.total_queries == 6
    refute inspect(stats) =~ "private"
    assert :telemetry.list_handlers(@event) == handlers
  end

  test "missing bind information cannot establish an exact repeat", %{probe: probe} do
    {_, stats} =
      probe.(@event, fn ->
        for _ <- 1..2, do: :telemetry.execute(@event, %{}, %{query: "SELECT $1"})
      end)

    assert stats.queries == 2
    assert stats.extra_reads == %{}
  end

  test "cleans up the listener and transient data when the operation raises", %{probe: probe} do
    handlers = :telemetry.list_handlers(@event)
    keys = Process.get_keys()

    assert_raise RuntimeError, fn ->
      probe.(@event, fn ->
        :telemetry.execute(@event, %{}, %{query: "SELECT 1"})
        raise "failed read"
      end)
    end

    assert :telemetry.list_handlers(@event) == handlers
    assert Process.get_keys() -- keys == []
  end
end
