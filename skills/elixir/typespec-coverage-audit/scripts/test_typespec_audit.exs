ExUnit.start()

defmodule TypespecAuditTest do
  use ExUnit.Case, async: true

  @moduletag :tmp_dir
  @script Path.expand("typespec_audit.exs", __DIR__)

  setup %{tmp_dir: dir} do
    git = fn args -> {_, 0} = System.cmd("git", args, cd: dir, stderr_to_stdout: true) end
    git.(~w(init -q))
    file = Path.join(dir, "lib/my_app/example.ex")
    File.mkdir_p!(Path.dirname(file))

    File.write!(file, """
    defmodule Sample do
      def legacy, do: :ok
      @spec total(integer()) :: integer()
      def total(n), do: n
    end
    """)

    git.(~w(add lib))
    # Use a disposable commit, without requiring any user Git identity or hooks.
    {tree, 0} = System.cmd("git", ["write-tree"], cd: dir)

    {base, 0} =
      System.cmd(
        "git",
        ["-c", "user.name=Test", "-c", "user.email=test@example.org", "commit-tree", String.trim(tree), "-m", "base"],
        cd: dir
      )

    %{base: String.trim(base), source: file}
  end

  test "reports removed specs, new arities and nested operations but leaves legacy gaps alone", ctx do
    File.write!(ctx.source, """
    defmodule Sample do
      def legacy, do: :ok
      def total(n) when n < 0, do: 0
      def total(n), do: n
      def total(a,b), do: a + b
      defmodule Inner do
        def total(n), do: n
      end
    end
    """)

    {out, 1} = audit(ctx, ["--base", ctx.base])
    assert out =~ "3 new gaps"
    assert out =~ "Sample\ttotal/1"
    assert out =~ "Sample\ttotal/2"
    assert out =~ "Sample.Inner\ttotal/1"
    refute out =~ "legacy"
  end

  test "ignores generated code, delegates, private helpers and explicit callbacks", ctx do
    File.write!(ctx.source, ~S"""
    defmodule Sample do
      @spec total(a) :: a when a: integer()
      def total(n \\ 0), do: n
      @impl SampleBehaviour
      def perform(job), do: job
      defp helper(x), do: x
      defdelegate delegated(x), to: Other
      defmacro generated do
        quote do
          def dynamic, do: 1
        end
      end
    end
    """)

    assert {out, 0} = audit(ctx, ["--base", ctx.base])
    assert out =~ "1 declarations"
    assert out =~ "0 new gaps"
  end

  test "an untracked module is checked and broad types are advisory", ctx do
    path = Path.join(ctx.tmp_dir, "lib/my_app/new.ex")

    File.write!(path, """
    defmodule New do
      @spec lookup(map()) :: {:ok, any()} | {:error, term()}
      def lookup(m), do: m
      def untyped(), do: :ok
    end
    """)

    assert {out, 1} = audit(ctx, ["--base", ctx.base])
    assert out =~ "1 new gaps"
    assert out =~ "New\tuntyped/0"
    assert {report, 0} = audit(ctx, ["--report", path])
    assert report =~ "lookup/1\tany,map,open_error,term"
  end

  test "limits a base comparison to the given paths", ctx do
    other = Path.join(ctx.tmp_dir, "lib/other/new.ex")
    File.mkdir_p!(Path.dirname(other))

    File.write!(other, """
    defmodule Other do
      def untyped, do: :ok
    end
    """)

    assert {out, 0} = audit(ctx, ["--base", ctx.base, "lib/my_app"])
    assert out =~ "0 new gaps"
    assert {out, 1} = audit(ctx, ["--base", ctx.base, "lib/other"])
    assert out =~ "Other\tuntyped/0"
  end

  defp audit(ctx, args) do
    System.cmd("elixir", ["--erl", "+S 2:2", @script | args], cd: ctx.tmp_dir, stderr_to_stdout: true)
  end
end
