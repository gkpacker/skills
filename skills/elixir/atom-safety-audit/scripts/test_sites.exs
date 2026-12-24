ExUnit.start()

defmodule AtomSitesTest do
  use ExUnit.Case, async: true

  @tag :tmp_dir
  test "finds creation and reuse without evaluating code or matching comments and docs", %{tmp_dir: dir} do
    file = Path.join(dir, "example.ex")

    File.write!(file, ~S"""
    raise "never evaluate this"
    # String.to_atom("comment")
    @doc "String.to_existing_atom(value)"
    value |> String.to_atom()
    &String.to_existing_atom/1
    :erlang.list_to_atom(chars)
    :"prefix_#{key}"
    Module.safe_concat(names)
    Jason.decode(body, keys: :atoms)
    Jason.decode!(body, keys: :atoms!)
    Jason.decode(body, keys: :strings)
    alias String, as: S
    S.to_atom(input)
    """)

    {output, 0} = run([dir, file])

    assert String.split(output, "\n", trim: true) == [
             "#{file}:4\tcreate\tString.to_atom",
             "#{file}:5\treuse\tString.to_existing_atom",
             "#{file}:6\tcreate\t:erlang.list_to_atom",
             "#{file}:7\tcreate\t:erlang.binary_to_atom",
             "#{file}:8\treuse\tModule.safe_concat",
             "#{file}:9\tcreate\tkeys: :atoms",
             "#{file}:10\treuse\tkeys: :atoms!",
             "#{file}:13\tcreate\tS.to_atom"
           ]
  end

  @tag :tmp_dir
  test "a parse failure cannot look like an empty result", %{tmp_dir: dir} do
    file = Path.join(dir, "broken.ex")
    File.write!(file, "defmodule Invalid do")
    {output, status} = run([file])
    assert status != 0
    assert output =~ "broken.ex"
  end

  defp run(paths) do
    System.cmd("elixir", ["--erl", "+S 2:2", Path.join(__DIR__, "sites.exs") | paths], stderr_to_stdout: true)
  end
end
