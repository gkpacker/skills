defmodule Interfaces do
  @moduledoc "Counts source-level Elixir operations without executing the target files."

  def report(path) do
    path
    |> File.read!()
    |> Code.string_to_quoted!(file: path)
    |> expressions()
    |> Enum.each(&report_module(&1, path))
  end

  defp expressions({:__block__, _, forms}), do: forms
  defp expressions(other), do: [other]

  defp report_module({:defmodule, _, [name, [do: body]]}, path) do
    entries = body |> expressions() |> Enum.flat_map(&operations/1) |> Enum.uniq_by(&elem(&1, 0))
    delegates = Enum.count(entries, &(elem(&1, 1) == :defdelegate))
    IO.puts("#{path}\t#{Macro.to_string(name)}\t#{length(entries)} public\t#{delegates} delegated")
  end

  defp report_module(_, _), do: :ok

  defp operations({kind, _, [head | _]}) when kind in [:def, :defdelegate], do: signatures(head, kind)
  defp operations(_), do: []

  defp signatures({:when, _, [head | _]}, kind), do: signatures(head, kind)

  defp signatures({name, _, args}, kind) when is_atom(name) and (is_list(args) or is_nil(args)) do
    arity = length(args || [])
    defaults = Enum.count(args || [], &match?({:\\, _, _}, &1))
    for n <- (arity - defaults)..arity, do: {{name, n}, kind}
  end

  defp signatures(_, _), do: []
end

case System.argv() do
  [] -> raise ArgumentError, "pass one or more Elixir source paths"
  paths -> Enum.each(paths, &Interfaces.report/1)
end
