ExUnit.start()

defmodule PreloadSitesTest do
  use ExUnit.Case, async: true

  @moduletag :tmp_dir

  test "distinguishes per-row reads from batches and input expressions", %{tmp_dir: dir} do
    assert scan(dir, ~S"""
           raise "the inventory must never evaluate the source"
           # Repo.preload(t, :not_a_call)
           @doc "Repo.preload(t, :not_a_call)"
           rows |> Repo.preload(:account)
           rows |> Enum.map(&Repo.preload(&1, :account))
           Enum.each(rows, fn row -> row |> MyApp.Repo.preload(:tags) end)
           Task.async_stream(rows, fn row -> Repo.preload(row, [:owner], force: true) end)
           for row <- Repo.preload(rows, :owner), do: Repo.preload(row, :tags)
           Enum.map(Repo.preload(rows, :tags), & &1.id)
           teams |> Enum.map(&Teams.preload_members/1)
           Enum.map(teams, fn team -> team |> Teams.preload_members() end)
           """) == [
             {"repo", "account"},
             {"loop", "account"},
             {"loop", "tags"},
             {"loop", "owner"},
             {"repo", "owner"},
             {"loop", "tags"},
             {"repo", "tags"},
             {"helper_loop", "preload_members"},
             {"helper_loop", "preload_members"}
           ]
  end

  test "distinguishes a reused binding, a separate preload and an apparent missed join", %{tmp_dir: dir} do
    assert scan(dir, ~S"""
           q |> join(:left, [a], c in assoc(a, :customer), as: :customer) |> preload([customer: c], [:customer])
           q |> join(:left, [a], c in assoc(a, :customer)) |> preload([a,c], customer: c)
           preload(q, [account: a], account: {a, owner: :profile})
           from t in T, left_join: a in assoc(t, :account), preload: [:account]
           from t in T, preload: [:tags, :attachments]
           Ecto.Query.preload(q, [a], [:user, account: a])
           q |> preload(^dynamic_preloads)
           q |> preload([p], occurrences: ^filtered_query)
           """) == [
             {"check_join", "customer"},
             {"joined", "customer"},
             {"joined", "account"},
             {"check_join", "account"},
             {"separate", "tags,attachments"},
             {"mixed", "user,account"},
             {"dynamic", "unknown"},
             {"separate", "occurrences"}
           ]
  end

  test "reports invalid source instead of a clean audit", %{tmp_dir: dir} do
    file = Path.join(dir, "broken.ex")
    File.write!(file, "Repo.preload(")
    {error, status} = run([file])
    assert status != 0
    assert error =~ "broken.ex"
  end

  defp scan(dir, source) do
    file = Path.join(dir, "sites.ex")
    File.write!(file, source)
    {output, 0} = run([file, dir])

    for line <- String.split(output, "\n", trim: true) do
      [location, kind, names] = String.split(line, "\t")
      assert String.starts_with?(location, file <> ":")
      {kind, names}
    end
  end

  defp run(paths) do
    System.cmd("elixir", ["--erl", "+S 2:2", Path.join(__DIR__, "sites.exs") | paths], stderr_to_stdout: true)
  end
end
