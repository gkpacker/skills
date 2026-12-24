defmodule TypespecAudit do
  @moduledoc """
  Enumerates direct public function declarations without compiling the source.
  A default argument belongs to its full declaration. Delegates, private helpers,
  generated functions and explicit behaviour implementations are out of scope.
  """

  @roots ["lib"]

  def run(["--base", ref | paths]) do
    roots = if paths == [], do: @roots, else: paths
    base = ["rev-parse", "--verify", "--end-of-options", ref <> "^{commit}"] |> git() |> String.trim()
    changed = paths(["diff", "--no-renames", "--name-only", "-z", base, "--"] ++ roots)
    added = paths(["ls-files", "--others", "--exclude-standard", "-z", "--"] ++ roots)
    files = Enum.uniq(changed ++ added)
    old_paths = MapSet.new(paths(["ls-tree", "-r", "-z", "--name-only", base, "--"] ++ roots))

    old =
      files
      |> Enum.filter(&MapSet.member?(old_paths, &1))
      |> Enum.flat_map(&scan(&1, git(["show", base <> ":" <> &1])))
      |> Map.new(&{&1.key, &1.spec?})

    current = files |> Enum.filter(&File.regular?/1) |> Enum.flat_map(&scan(&1, File.read!(&1)))
    failures = Enum.filter(current, &(not &1.spec? and Map.get(old, &1.key) != false))
    Enum.each(failures, &print/1)
    IO.puts("Specs: #{length(current)} declarations in changed files, #{length(failures)} new gaps.")
    if failures != [], do: System.halt(1)
  end

  def run(["--report" | files]) do
    IO.puts("file\tline\tmodule\tfunction\tflags")
    roots = if files == [], do: @roots, else: files

    roots
    |> Enum.flat_map(fn path -> if File.dir?(path), do: Path.wildcard(Path.join(path, "**/*.ex")), else: [path] end)
    |> Enum.uniq()
    |> Enum.each(fn path -> Enum.each(scan(path, File.read!(path)), &print/1) end)
  end

  def run(_), do: raise(ArgumentError, "use --report [paths...] or --base <git revision> [paths...]")

  defp git(args) do
    {out, 0} = System.cmd("git", args)
    out
  end

  defp paths(args) do
    args |> git() |> String.split(<<0>>, trim: true) |> Enum.filter(&String.ends_with?(&1, ".ex"))
  end

  defp print(%{key: {owner, name, arity}, file: file, line: line, flags: flags}) do
    IO.puts(Enum.join([file, line, owner, "#{name}/#{arity}", Enum.join(flags, ",")], "\t"))
  end

  defp scan(file, source) do
    source |> Code.string_to_quoted!(file: file) |> expressions() |> Enum.flat_map(&members(&1, file, ""))
  end

  defp expressions({:__block__, _, forms}), do: forms
  defp expressions(other), do: [other]

  defp members({:defmodule, _, [name, [do: body]]}, file, prefix) do
    owner = prefix <> Macro.to_string(name)
    forms = expressions(body)

    specs =
      for {:@, _, [{:spec, _, [type]}]} <- forms, reduce: %{} do
        acc -> Map.update(acc, signature(type), [type], &[type | &1])
      end

    {functions, _} = Enum.reduce(forms, {%{}, false}, &collect/2)

    rows =
      for {{fun, n} = key, {line, false}} <- functions do
        types = Map.get(specs, key)
        %{key: {owner, fun, n}, file: file, line: line, spec?: not is_nil(types), flags: flags(types)}
      end

    Enum.sort_by(rows, & &1.line) ++ Enum.flat_map(forms, &members(&1, file, owner <> "."))
  end

  defp members(_, _, _), do: []

  defp collect({:@, _, [{:impl, _, [value]}]}, {defs, _}), do: {defs, value != false}

  defp collect({:def, meta, [head | _]}, {defs, impl}) do
    {Map.put_new(defs, signature(head), {meta[:line], impl}), false}
  end

  defp collect({kind, _, _}, {defs, _}) when kind in [:defp, :defdelegate, :defmacro, :defmacrop, :defguard, :defguardp],
    do: {defs, false}

  defp collect(_, acc), do: acc

  defp signature({op, _, [head | _]}) when op in [:when, :"::"], do: signature(head)
  defp signature({name, _, args}) when is_atom(name) and (is_list(args) or is_nil(args)), do: {name, length(args || [])}
  defp signature(_), do: nil

  defp flags(nil), do: [:missing]

  defp flags(types) do
    {_, flags} =
      Macro.prewalk(types, [], fn
        {name, _, args} = ast, acc when name in [:map, :term, :any] and args in [nil, []] -> {ast, [name | acc]}
        {:error, {name, _, _}} = ast, acc when name in [:term, :any] -> {ast, [:open_error | acc]}
        ast, acc -> {ast, acc}
      end)

    flags |> Enum.uniq() |> Enum.sort()
  end
end

TypespecAudit.run(System.argv())
