defmodule PreloadSites do
  @moduledoc "Inventory top-level association loads without evaluating application code."

  def scan(file) do
    source = File.read!(file)

    if String.contains?(source, "preload") do
      source |> Code.string_to_quoted!(file: file) |> visit(file, false)
    end
  end

  defp visit({:quote, _, _}, _, _), do: :ok

  defp visit({:|>, _, [left, {fun, meta, args}]}, file, loop?) when is_list(args) do
    visit({fun, meta, [left | args]}, file, loop?)
  end

  defp visit({:for, _, args}, file, loop?) do
    {options, inputs} = List.pop_at(args, -1)
    visit(inputs, file, loop?)
    visit(options, file, true)
  end

  defp visit({fun, meta, args}, file, loop?) when is_list(args) do
    call = call(fun)

    case call do
      {:repo, :preload} ->
        report(file, meta, if(loop?, do: :loop, else: :repo), Enum.at(args, 1))

      {:query, :preload} ->
        report(file, meta, :query, List.last(args), args)

      {:query, :from} ->
        for opts <- args, is_list(opts), {:preload, spec} <- opts do
          report(file, meta, :query, spec, opts)
        end

      {_, name} when loop? and is_atom(name) ->
        if String.starts_with?(Atom.to_string(name), "preload_") do
          IO.puts("#{file}:#{meta[:line]}\thelper_loop\t#{name}")
        end

      _ ->
        :ok
    end

    Enum.each(args, fn arg ->
      callback? = match?({kind, _, _} when kind in [:fn, :&], arg)
      visit(arg, file, loop? or (callback? and match?({:enumerator, _}, call)))
    end)
  end

  defp visit({k, v}, file, loop?) do
    visit(k, file, loop?)
    visit(v, file, loop?)
  end

  defp visit(list, file, loop?) when is_list(list), do: Enum.each(list, &visit(&1, file, loop?))
  defp visit(_, _, _), do: :ok

  defp call({:., _, [{:__aliases__, _, modules}, name]}) do
    case List.last(modules) do
      :Repo -> {:repo, name}
      :Query -> {:query, name}
      m when m in [:Enum, :Stream] -> {:enumerator, name}
      :Task when name in [:async_stream, :async_stream_nolink] -> {:enumerator, name}
      _ -> {:other, name}
    end
  end

  defp call(name) when is_atom(name), do: {:query, name}
  defp call(_), do: :other

  defp report(file, meta, origin, spec, context \\ []) do
    entries = Enum.map(List.wrap(spec), &entry/1)
    separate = for {name, :separate} <- entries, do: name

    kind =
      cond do
        origin != :query -> origin
        separate != [] and joined_name?(context, separate) -> :check_join
        entries == [] or Enum.any?(entries, &(elem(&1, 1) == :dynamic)) -> :dynamic
        separate == [] -> :joined
        length(entries) == length(separate) -> :separate
        true -> :mixed
      end

    names = Enum.map_join(entries, ",", &elem(&1, 0))
    IO.puts("#{file}:#{meta[:line]}\t#{kind}\t#{names}")
  end

  defp entry(name) when is_atom(name), do: {name, :separate}
  defp entry({name, {binding, _nested}}), do: entry({name, binding})
  defp entry({name, {var, _, nil}}) when is_atom(var), do: {name, :joined}
  defp entry({name, _}) when is_atom(name), do: {name, :separate}
  defp entry(_), do: {:unknown, :dynamic}

  # A shared name is a review hint. A filtered join may load a different subset.
  defp joined_name?(context, names) do
    {_, found} =
      Macro.prewalk(context, false, fn
        {:assoc, _, [_, name]} = node, found -> {node, found or name in names}
        {:as, name} = node, found -> {node, found or name in names}
        node, found -> {node, found}
      end)

    found
  end
end

paths = if System.argv() == [], do: ["lib"], else: System.argv()

paths
|> Enum.flat_map(fn path ->
  if File.dir?(path), do: Path.wildcard(Path.join(path, "**/*.{ex,exs}")), else: [path]
end)
|> Enum.uniq()
|> Enum.sort()
|> Enum.each(&PreloadSites.scan/1)
