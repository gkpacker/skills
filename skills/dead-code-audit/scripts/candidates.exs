defmodule DeadCodeAudit do
  @moduledoc "Finds exports without a direct caller in other compiled application modules."

  def run([], _dir), do: raise(ArgumentError, "pass Elixir modules such as MyApp.Orders")

  def run(names, dir) do
    exports =
      for name <- names, into: %{} do
        path = Path.join(dir, "Elixir.#{name}.beam")
        {module, chunks} = chunks!(path, [:exports, :compile_info])
        source = List.to_string(chunks[:compile_info][:source])

        if File.exists?(source) and File.stat!(source).mtime > File.stat!(path).mtime do
          raise "#{source} is newer than #{path}. Refresh the build before auditing."
        end

        {module, chunks[:exports]}
      end

    used =
      for file <- Path.wildcard(Path.join(dir, "*.beam")),
          {caller, chunks} = chunks!(file, [:imports]),
          {target, name, arity} <- chunks[:imports],
          caller != target and is_map_key(exports, target),
          into: MapSet.new(),
          do: {target, name, arity}

    for {module, entries} <- Enum.sort(exports),
        {name, arity} <- Enum.sort(entries),
        name not in [:module_info, :behaviour_info],
        not String.starts_with?(Atom.to_string(name), "__"),
        not MapSet.member?(used, {module, name, arity}) do
      IO.puts("#{inspect(module)}.#{name}/#{arity}")
    end
  end

  def default_ebin do
    with {:ok, mix} <- File.read("mix.exs"),
         [_, app] <- Regex.run(~r/\bapp:\s*:(\w+)/, mix) do
      "_build/test/lib/#{app}/ebin"
    else
      _ -> raise "Cannot find the app name in mix.exs. Set AUDIT_EBIN to the ebin directory."
    end
  end

  defp chunks!(file, keys) do
    case :beam_lib.chunks(String.to_charlist(file), keys) do
      {:ok, result} -> result
      _error -> raise "Cannot read #{file}. Use an existing test build from this checkout."
    end
  end
end

DeadCodeAudit.run(System.argv(), System.get_env("AUDIT_EBIN") || DeadCodeAudit.default_ebin())
