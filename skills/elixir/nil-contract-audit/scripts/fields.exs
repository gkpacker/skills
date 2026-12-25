defmodule NilFields do
  @moduledoc """
  Lists struct fields whose `| nil`, or its absence, needs a named producer.

  Reads the source and a PostgreSQL dump as text. It never runs the source and never connects to a database.
  """

  def run(args) do
    {dumps, paths} = Enum.split_with(args, &(Path.extname(&1) == ".sql"))
    paths = if paths == [], do: ["lib"], else: paths
    columns = dumps |> Enum.flat_map(&columns/1) |> Map.new()

    modules =
      paths
      |> Enum.flat_map(&files/1)
      |> Enum.uniq()
      |> Task.async_stream(&modules/1, timeout: :infinity)
      |> Enum.flat_map(fn {:ok, found} -> found end)

    built = modules |> Enum.flat_map(& &1.literals) |> Enum.group_by(&elem(&1, 0), &elem(&1, 1))

    found = Enum.flat_map(modules, &(untyped(&1) ++ candidates(&1, Map.get(built, &1.name, []), columns)))

    for {file, line, kind, field, detail} <- Enum.sort(found) do
      IO.puts("#{file}:#{line}\t#{kind}\t#{field}\t#{detail}")
    end

    report_skipped(for(%{struct: {:stored, table, _}, name: name} <- modules, !columns[table], do: inspect(name)), dumps)
  end

  defp report_skipped([], _dumps), do: :ok
  defp report_skipped(names, []), do: IO.puts(:stderr, "#{length(names)} stored schemas need a .sql dump")
  defp report_skipped(names, _dumps), do: IO.puts(:stderr, "Not in the dump: #{Enum.join(names, ", ")}")

  defp files(path), do: if(File.dir?(path), do: Path.wildcard(Path.join(path, "**/*.ex")), else: [path])

  # Maps each table to its columns: `{not_null?, default?}`.
  defp columns(dump) do
    for [_, table, body] <- Regex.scan(~r/^CREATE TABLE (?:"?\w+"?\.)?"?(\w+)"? \((.*?)^\)/ms, File.read!(dump)) do
      {table,
       for [_, column, rest] <- Regex.scan(~r/^\s+"?(\w+)"? (.*)$/m, body), into: %{} do
         {column, {rest =~ "NOT NULL", rest =~ "DEFAULT "}}
       end}
    end
  end

  defp untyped(%{struct: kind}) when kind in [nil, {[], []}], do: []
  defp untyped(%{fields: []} = module), do: [candidate(module, {:t, module.line}, "untyped", "t() lists no fields")]

  defp untyped(module) do
    typed = Enum.map(module.fields, &elem(&1, 0))
    declared = module.struct |> Tuple.to_list() |> List.last()

    for {field, _declaration} <- declared, field not in typed do
      candidate(module, {field, module.line}, "untyped", "t() does not list it, so it accepts any value")
    end
  end

  defp candidates(%{struct: nil}, _literals, _columns), do: []

  defp candidates(%{struct: {:stored, table, declared}} = module, _literals, columns) do
    for {field, line, type} <- module.fields,
        {column, filled?} = Map.get(declared, field, {to_string(field), true}),
        {not_null?, default?} <- List.wrap(columns[table][column]),
        {kind, detail} <- mismatch(allows_nil?(type), not_null?, default? and not filled?) do
      candidate(module, {field, line}, kind, detail)
    end
  end

  defp candidates(%{struct: {:embedded, declared}} = module, _literals, _columns) do
    for {field, line, type} <- module.fields,
        {_column, false} <- [declared[field]],
        {kind, detail} <- requirement(allows_nil?(type), field in module.required) do
      candidate(module, {field, line}, kind, detail)
    end
  end

  defp candidates(%{struct: {enforced, declared}} = module, literals, _columns) do
    defaults = for {field, value} <- declared, not is_nil(value), do: field

    unset =
      for {field, line, type} <- module.fields,
          not allows_nil?(type) and Keyword.has_key?(declared, field) and field not in defaults and field not in enforced do
        candidate(module, {field, line}, "unset", "a literal can leave it nil")
      end

    optional =
      for {field, line} <- optional(module),
          field not in defaults,
          {kind, detail} <- literal_values(Enum.map(literals, &Keyword.get(&1, field)), field in enforced) do
        candidate(module, {field, line}, kind, detail)
      end

    unset ++ optional
  end

  defp mismatch(true, true, _database_only?), do: [{"open", "the column is NOT NULL"}]
  defp mismatch(false, false, _database_only?), do: [{"closed", "the column is nullable"}]
  defp mismatch(false, true, true), do: [{"database_default", "nil in the struct that insert returns"}]
  defp mismatch(_nilable?, _not_null?, _database_only?), do: []

  defp requirement(true, true), do: [{"required", "every changeset requires it"}]
  defp requirement(false, false), do: [{"unchecked", "no public changeset requires it in its own pipeline"}]
  defp requirement(_nilable?, _required?), do: []

  defp literal_values(values, enforced?) do
    cond do
      Enum.any?(values, &is_nil/1) -> []
      enforced? -> [{"enforced", "no literal gives nil"}]
      values == [] -> []
      true -> [{"always_set", "every literal sets it (#{length(values)})"}]
    end
  end

  defp optional(module), do: for({field, line, {:|, _, _} = type} <- module.fields, allows_nil?(type), do: {field, line})

  defp candidate(module, {field, line}, kind, detail),
    do: {module.file, line, kind, "#{inspect(module.name)}.#{field}", detail}

  defp modules(file), do: file |> File.read!() |> Code.string_to_quoted!(file: file) |> block() |> nested(%{}, file)

  # A nested module also sees the aliases of the module around it.
  defp nested(expressions, outer, file) do
    Enum.flat_map(expressions, fn
      {:defmodule, meta, [{:__aliases__, _, parts}, [do: body]]} ->
        name = Module.concat(List.wrap(outer[:__MODULE__]) ++ Enum.filter(parts, &is_atom/1))
        body = block(body)
        aliases = aliases(body, Map.put(outer, :__MODULE__, name))
        [module(aliases, meta[:line], body, file) | nested(body, aliases, file)]

      _ ->
        []
    end)
  end

  defp module(aliases, line, body, file) do
    %{
      name: aliases[:__MODULE__],
      file: file,
      line: line,
      fields: type_fields(body),
      struct: struct_kind(body),
      required: required(body),
      literals: literals(body, aliases)
    }
  end

  # Returns `{field, line, type}` for each field of `t()`. A field of a union, with one struct per state, gets every type.
  defp type_fields(body) do
    Enum.find_value(body, [], fn
      {:@, _, [{kind, meta, [{:"::", _, [{:t, _, _}, type]}]}]} when kind in [:type, :opaque] ->
        fields = type |> variants() |> Enum.flat_map(&struct_fields/1) |> Enum.group_by(&elem(&1, 0), &elem(&1, 1))
        for {field, types} <- fields, do: {field, line(hd(types), meta), Enum.reduce(types, &{:|, meta, [&2, &1]})}

      _ ->
        nil
    end)
  end

  defp variants({:|, _, [left, right]}), do: variants(left) ++ variants(right)
  defp variants(type), do: [type]

  defp struct_fields({:%, _, [_name, {:%{}, _, fields}]}), do: fields
  defp struct_fields({:%{}, _, [{:__struct__, _name} | fields]}), do: fields
  defp struct_fields(_type), do: []

  defp line({_, meta, _}, default) when is_list(meta), do: meta[:line] || default[:line]
  defp line(_type, default), do: default[:line]

  defp allows_nil?({:|, _, [left, right]}), do: allows_nil?(left) or allows_nil?(right)
  defp allows_nil?(type), do: is_nil(type)

  defp struct_kind(body) do
    Enum.find_value(body, fn
      {:schema, _, [table, [do: fields]]} when is_binary(table) -> {:stored, table, fields |> block() |> stored_fields()}
      {:embedded_schema, _, [[do: fields]]} -> {:embedded, fields |> block() |> stored_fields()}
      {:defstruct, _, [fields]} -> {atoms(attribute(body, :enforce_keys), body), declared(fields, body)}
      _ -> nil
    end)
  end

  # Maps a field to its column and tells if the application fills it. A field that is not here has the column of its name.
  defp stored_fields(expressions) do
    for {kind, _, [name | args]} when kind in [:field, :belongs_to, :embeds_many] <- expressions,
        options = args |> List.last() |> List.wrap() |> Enum.filter(&match?({_, _}, &1)),
        entry <- stored_field(kind, name, options),
        into: %{},
        do: entry
  end

  defp stored_field(:belongs_to, name, options) do
    key = Keyword.get(options, :foreign_key, :"#{name}_id")
    column = to_string(Keyword.get(options, :source, key))
    [{name, {column, true}}, {key, {column, true}}]
  end

  defp stored_field(:embeds_many, name, _options), do: [{name, {nil, true}}]

  defp stored_field(:field, name, options) do
    column = if !options[:virtual], do: to_string(Keyword.get(options, :source, name))
    [{name, {column, Enum.any?([:default, :autogenerate, :read_after_writes], &Keyword.has_key?(options, &1))}}]
  end

  # The fields of a `defstruct` with their defaults.
  defp declared(fields, _body) when is_list(fields),
    do: Enum.flat_map(fields, &if(is_atom(&1), do: [{&1, nil}], else: List.wrap(match?({_, _}, &1) && &1)))

  defp declared({:++, _, [left, right]}, body), do: declared(left, body) ++ declared(right, body)
  defp declared({:@, _, [{name, _, _}]}, body), do: declared(attribute(body, name), body)
  defp declared(other, body), do: Enum.map(atoms(other, body), &{&1, nil})

  # The fields that every public function with a `validate_required/2` in its own pipeline requires.
  defp required(body) do
    sets =
      for {:def, _, [_head, [{:do, block} | _]]} <- body,
          fields = pipeline_required(block, body),
          fields != [],
          do: fields

    case sets do
      [] -> []
      [first | rest] -> Enum.reduce(rest, first, &Enum.filter(&2, fn field -> field in &1 end))
    end
  end

  defp pipeline_required(block, body) do
    block
    |> block()
    |> Enum.flat_map(&steps/1)
    |> Enum.flat_map(fn
      {:validate_required, _, args} when is_list(args) -> required_fields(args, body)
      {{:., _, [_module, :validate_required]}, _, args} -> required_fields(args, body)
      _step -> []
    end)
  end

  defp required_fields(args, body),
    do: args |> Enum.take(-2) |> Enum.flat_map(&if(is_atom(&1), do: [&1], else: atoms(&1, body)))

  defp steps({:|>, _, [left, right]}), do: steps(left) ++ [right]
  defp steps({:=, _, [_pattern, value]}), do: steps(value)
  defp steps(step), do: [step]

  defp atoms(list, _body) when is_list(list), do: Enum.filter(list, &is_atom/1)
  defp atoms({:@, _, [{name, _, _}]}, body), do: atoms(attribute(body, name), body)
  defp atoms({:++, _, [left, right]}, body), do: atoms(left, body) ++ atoms(right, body)

  defp atoms({:sigil_w, _, [{:<<>>, _, [words]}, ~c"a"]}, _body),
    do: words |> String.split() |> Enum.map(&String.to_atom/1)

  defp atoms(_other, _body), do: []

  defp attribute(body, name) do
    Enum.find_value(body, fn
      {:@, _, [{^name, _, [value]}]} -> value
      _ -> nil
    end)
  end

  # Maps the short name of each alias to its module.
  defp aliases(body, outer) do
    Enum.reduce(body, outer, fn
      {:alias, _, [target | options]}, acc ->
        target |> targets(acc) |> Map.new(&{short_name(options, &1), &1}) |> Enum.into(acc)

      {:defmodule, _, [{:__aliases__, _, [first | _]}, _]}, acc when is_atom(first) ->
        Map.put(acc, first, Module.concat(acc[:__MODULE__], first))

      _, acc ->
        acc
    end)
  end

  defp targets({{:., _, [base, :{}]}, _, children}, aliases),
    do: for(base <- targets(base, aliases), {:__aliases__, _, parts} <- children, do: Module.concat([base | parts]))

  defp targets(name, aliases), do: name |> resolve(aliases) |> List.wrap()

  defp short_name([[{:as, {:__aliases__, _, [name]}} | _]], _module), do: name
  defp short_name(_options, module), do: module |> Module.split() |> List.last() |> String.to_atom()

  defp literals(body, aliases) do
    {_, found} =
      body
      |> values()
      |> Macro.prewalk([], fn
        {:%, _, [name, {:%{}, _, fields}]} = node, found when is_list(fields) ->
          if match?([{:|, _, _}], fields), do: {node, found}, else: {node, [{resolve(name, aliases), fields} | found]}

        node, found ->
          {node, found}
      end)

    found
  end

  defp resolve({:__MODULE__, _, _}, aliases), do: aliases[:__MODULE__]
  defp resolve({:__aliases__, _, [{:__MODULE__, _, _} | rest]}, aliases), do: Module.concat([aliases[:__MODULE__] | rest])

  defp resolve({:__aliases__, _, [first | rest]}, aliases) when is_atom(first),
    do: Module.concat([Map.get(aliases, first, first) | rest])

  defp resolve(_dynamic, _aliases), do: nil

  # A struct in a pattern, a type or a nested module builds nothing here.
  defp values({:@, _, _}), do: nil
  defp values({:defmodule, _, _}), do: nil
  defp values({kind, _, [_head | body]}) when kind in [:def, :defp], do: values(body)
  defp values({operator, _, [_pattern, value]}) when operator in [:=, :<-, :->, :match?], do: values(value)
  defp values({name, meta, args}), do: {values(name), meta, values(args)}
  defp values({left, right}), do: {values(left), values(right)}
  defp values(list) when is_list(list), do: Enum.map(list, &values/1)
  defp values(other), do: other

  defp block({:__block__, _, expressions}), do: expressions
  defp block(expression), do: [expression]
end

NilFields.run(System.argv())
