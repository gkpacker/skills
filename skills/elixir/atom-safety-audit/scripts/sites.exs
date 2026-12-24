defmodule AtomSites do
  @moduledoc "Inventory syntax for review in a disposable VM. Never execute the scanned source."

  @create [:to_atom, :list_to_atom, :binary_to_atom]
  @reuse [:to_existing_atom, :list_to_existing_atom, :binary_to_existing_atom]

  def scan(file) do
    ast = Code.string_to_quoted!(File.read!(file), file: file)

    Macro.prewalk(ast, fn node ->
      case candidate(node) do
        {kind, line, name} -> IO.puts("#{file}:#{line}\t#{kind}\t#{name}")
        nil -> :ok
      end

      node
    end)
  end

  # Also match imported calls, captures and aliases. Confirm the actual module by hand.
  defp candidate({{:., _, [module, fun]}, meta, _}) when fun in @create or fun in @reuse do
    {kind(fun), meta[:line], "#{Macro.to_string(module)}.#{fun}"}
  end

  defp candidate({fun, meta, _}) when fun in @create or fun in @reuse do
    {kind(fun), meta[:line], fun}
  end

  defp candidate({{:., _, [{:__aliases__, _, [:Module]}, fun]}, meta, _}) when fun in [:concat, :safe_concat] do
    {if(fun == :concat, do: :create, else: :reuse), meta[:line], "Module.#{fun}"}
  end

  defp candidate({_fun, meta, args}) when is_list(args) do
    for_result =
      for options <- args, is_list(options), {:keys, mode} when mode in [:atoms, :atoms!] <- options do
        {if(mode == :atoms, do: :create, else: :reuse), meta[:line], "keys: #{inspect(mode)}"}
      end

    List.first(for_result)
  end

  defp candidate(_), do: nil

  defp kind(fun) when fun in @create, do: :create
  defp kind(fun) when fun in @reuse, do: :reuse
end

paths = if System.argv() == [], do: ["lib", "config"], else: System.argv()

paths
|> Enum.flat_map(fn path ->
  if File.dir?(path), do: Path.wildcard(Path.join(path, "**/*.{ex,exs}")), else: [path]
end)
|> Enum.uniq()
|> Enum.sort()
|> Enum.each(&AtomSites.scan/1)
