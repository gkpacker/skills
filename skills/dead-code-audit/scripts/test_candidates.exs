ExUnit.start()

defmodule DeadCodeAuditTest do
  use ExUnit.Case, async: true

  @tag :tmp_dir
  test "counts external imports by arity and leaves local and dynamic calls for review", %{tmp_dir: dir} do
    source = """
    defmodule Operations do
      def read(value, opts \\\\ []), do: {value, opts}
      def local, do: read(1)
      def dynamic, do: :ok
    end

    defmodule Client do
      def fetch, do: Operations.read(1, [])
      def run(name), do: apply(Operations, name, [])
    end
    """

    for {module, binary} <- Code.compile_string(source) do
      File.write!(Path.join(dir, "#{module}.beam"), binary)
    end

    script = Path.join(__DIR__, "candidates.exs")
    assert {output, 0} = System.cmd("elixir", [script, "Operations"], env: [{"AUDIT_EBIN", dir}])
    assert String.split(output) == ~w(Operations.dynamic/0 Operations.local/0 Operations.read/1)
  end

  @tag :tmp_dir
  test "finds the build directory from the app name in mix.exs", %{tmp_dir: dir} do
    ebin = Path.join(dir, "_build/test/lib/sample/ebin")
    File.mkdir_p!(ebin)
    File.write!(Path.join(dir, "mix.exs"), "[app: :sample]")

    for {module, binary} <- Code.compile_string("defmodule Sample, do: def(unused, do: :ok)") do
      File.write!(Path.join(ebin, "#{module}.beam"), binary)
    end

    script = Path.join(__DIR__, "candidates.exs")
    assert {output, 0} = System.cmd("elixir", [script, "Sample"], cd: dir, env: [{"AUDIT_EBIN", nil}])
    assert String.split(output) == ["Sample.unused/0"]
  end
end
