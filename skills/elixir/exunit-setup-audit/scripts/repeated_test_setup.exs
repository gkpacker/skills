# Finds test setup that is written more than once. Reads the syntax tree, runs no test.
#
#   elixir repeated_test_setup.exs [--min-files 3] [--top 40] test [more dirs]
#
# Prints three lists:
#   helper  a private function with the same arguments and body in several test files
#   setup   a `setup` block with the same body in several test files
#   prefix  tests of one file that start with the same two statements
# Names are ignored for helpers: `defp run(x)` and `defp call(x)` with one body are one group.
# Each group is a lead. Read the callers before you move anything.

{opts, dirs, _} = OptionParser.parse(System.argv(), strict: [min_files: :integer, top: :integer])
min_files = opts[:min_files] || 3
top = opts[:top] || 40
dirs = if dirs == [], do: ["test"], else: dirs

strip = fn ast -> Macro.prewalk(ast, &Macro.update_meta(&1, fn _ -> [] end)) end
key = fn term -> :erlang.md5(:erlang.term_to_binary(strip.(term))) end
statements = fn
  {:__block__, _, list} -> list
  other -> [other]
end

files = Enum.flat_map(dirs, &Path.wildcard(Path.join(&1, "**/*_test.exs")))

found =
  Enum.flat_map(files, fn file ->
    case Code.string_to_quoted(File.read!(file)) do
      {:ok, ast} ->
        {_, acc} =
          Macro.prewalk(ast, [], fn
            {:defp, meta, [head, [do: body]]} = node, acc ->
              {name, args} =
                case head do
                  {:when, _, [{name, _, args} | _]} -> {name, args}
                  {name, _, args} -> {name, args}
                end

              guard = with {:when, _, [_ | guard]} <- head, do: guard, else: (_ -> [])
              {node, [{:helper, key.([args, guard, body]), file, meta[:line], name} | acc]}

            {:setup, meta, args} = node, acc when is_list(args) ->
              case List.last(args) do
                [do: body] -> {node, [{:setup, key.([Enum.drop(args, -1), body]), file, meta[:line], :setup} | acc]}
                _ -> {node, acc}
              end

            {:test, meta, [_title | rest]} = node, acc ->
              with [do: body] <- List.last(rest),
                   [first, second | _] <- statements.(body) do
                {node, [{:prefix, key.([first, second]), file, meta[:line], :test} | acc]}
              else
                _ -> {node, acc}
              end

            node, acc ->
              {node, acc}
          end)

        acc

      {:error, _} ->
        IO.puts(:stderr, "skipped (does not parse): #{file}")
        []
    end
  end)

report = fn kind, title, group_by, keep ->
  groups =
    found
    |> Enum.filter(&(elem(&1, 0) == kind))
    |> Enum.group_by(group_by)
    |> Enum.filter(fn {_, members} -> keep.(members) end)
    |> Enum.sort_by(fn {_, members} -> -length(members) end)

  IO.puts("\n#{title}: #{length(groups)} groups, #{groups |> Enum.map(&length(elem(&1, 1))) |> Enum.sum()} definitions")

  for {_, members} <- Enum.take(groups, top) do
    names = members |> Enum.map(&elem(&1, 4)) |> Enum.frequencies() |> Enum.sort_by(&(-elem(&1, 1)))
    files = members |> Enum.map(&elem(&1, 2)) |> Enum.uniq()
    {_, _, file, line, _} = List.last(members)
    IO.puts("  #{length(members)} in #{length(files)} files  #{inspect(Enum.take(names, 3))}  e.g. #{file}:#{line}")
  end
end

IO.puts("#{length(files)} test files, #{Enum.count(found, &(elem(&1, 0) == :helper))} private functions")
across = fn members -> members |> Enum.map(&elem(&1, 2)) |> Enum.uniq() |> length() >= min_files end
report.(:helper, "helper (same body in #{min_files}+ files)", &elem(&1, 1), across)
report.(:setup, "setup (same body in #{min_files}+ files)", &elem(&1, 1), across)
report.(:prefix, "prefix (4+ tests of one file start alike)", &{elem(&1, 2), elem(&1, 1)}, &(length(&1) >= 4))
