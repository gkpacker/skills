# Runs tests against wrong versions of a module, replaced in memory.
# Usage: MIX_ENV=test mix run --no-start wrong_implementations.exs changes.exs test_file...
# changes.exs returns [%{file: path, name: text, from: exact_text, to: text}].
# `from` must occur exactly once in the file. Nothing in lib/ is written.

defmodule WrongImplementations.Formatter do
  use GenServer

  def init(_opts), do: {:ok, nil}

  def handle_cast({:test_finished, %{state: {:failed, failures}} = test}, state) do
    :ets.insert(:wrong_implementations, {test.module, test.name, failures})
    {:noreply, state}
  end

  def handle_cast({:module_finished, %{state: {:failed, failures}, name: name}}, state) do
    :ets.insert(:wrong_implementations, {name, :setup_all, failures})
    {:noreply, state}
  end

  def handle_cast(_event, state), do: {:noreply, state}
end

[changes_file | test_files] = System.argv()
if test_files == [], do: raise("name the test files that own the behavior")
{changes, _binding} = Code.eval_file(changes_file)

mutants =
  for change <- changes do
    source = File.read!(change.file)
    found = length(String.split(source, change.from)) - 1
    if found != 1, do: raise("#{change.name}: `from` occurs #{found} times in #{change.file}")
    Map.merge(change, %{source: source, mutated: String.replace(source, change.from, change.to)})
  end

Mix.Task.run("app.start")
:ets.new(:wrong_implementations, [:bag, :public, :named_table])
Code.require_file("test/test_helper.exs")
ExUnit.configure(autorun: false, formatters: [WrongImplementations.Formatter], seed: 0)
# Each change replaces a loaded module, so silence the redefinition warning.
Code.compiler_options(ignore_module_conflict: true)

modules = for file <- test_files, {module, _} <- Code.require_file(file) || [], do: module
modules = Enum.filter(modules, &function_exported?(&1, :__ex_unit__, 0))

run = fn extra ->
  :ets.delete_all_objects(:wrong_implementations)
  result = ExUnit.run(extra)
  {result, :ets.tab2list(:wrong_implementations)}
end

reason = fn failures ->
  {_kind, error, _stack} = hd(failures)

  error
  |> then(&if(is_exception(&1), do: Exception.message(&1), else: inspect(&1)))
  |> String.trim()
  |> String.split("\n")
  |> hd()
  |> String.slice(0, 160)
end

# The first run takes the modules that loading registered.
{baseline, failed} = run.([])
IO.puts("baseline: #{baseline.total} tests, #{baseline.failures} failures")

if baseline.total == 0 or baseline.failures > 0 do
  for {module, name, failures} <- failed, do: IO.puts("  #{inspect(module)} #{name}: #{reason.(failures)}")
  IO.puts("the unchanged code must pass first")
  System.halt(1)
end

for mutant <- mutants do
  try do
    Code.with_diagnostics(fn -> Code.compile_string(mutant.mutated, mutant.file) end)
    {result, failed} = run.(modules)

    if result.total != baseline.total, do: raise("ran #{result.total} of #{baseline.total} tests")

    status = if result.failures == 0, do: "SURVIVED", else: "rejected"
    IO.puts("#{status}  #{mutant.name} (#{result.failures} failures)")

    for {module, name, failures} <- Enum.take(failed, 3) do
      IO.puts("    #{inspect(module)} #{name}: #{reason.(failures)}")
    end
  rescue
    error -> IO.puts("INVALID   #{mutant.name}: #{Exception.message(error)}")
  after
    Code.compile_string(mutant.source, mutant.file)
  end
end

System.halt(0)
