ExUnit.start()

# Loads the module once, without the last line of the script, which starts the inventory.
{:__block__, _, [module | _run]} = "fields.exs" |> Path.expand(__DIR__) |> File.read!() |> Code.string_to_quoted!()
Code.eval_quoted(module)

defmodule NilFieldsTest do
  use ExUnit.Case, async: true

  import ExUnit.CaptureIO

  @moduletag :tmp_dir

  test "lists an optional field that every literal sets, and an enforced one that never receives nil", %{tmp_dir: dir} do
    assert scan(dir, ~S"""
           raise "the inventory must never evaluate the source"

           defmodule Shop.Order do
             @enforce_keys [:id, :buyer, :coupon]
             defstruct [:id, :buyer, :coupon, :total, :note, :status, :legacy, items: []]

             @type t :: %__MODULE__{
                     id: String.t(),
                     buyer: String.t() | nil,
                     coupon: String.t() | nil,
                     total: integer() | nil,
                     note: String.t() | nil,
                     status: atom() | nil,
                     legacy: nil,
                     items: [atom()] | nil
                   }

             def new(id), do: %__MODULE__{id: id, buyer: "a", coupon: nil, total: 0, note: "", status: nil}
           end

           defmodule Shop.Import do
             alias Shop.Order
             @spec run(%Order{total: nil}) :: :ok
             def run(%Order{total: nil} = order), do: %{order | total: 1}
             def run(row), do: %Order{id: row, buyer: "b", coupon: "c", total: row.total}
             def paid?(order), do: match?(%Order{total: nil}, order)
           end
           """) == [{"enforced", "Shop.Order.buyer"}, {"always_set", "Shop.Order.total"}]
  end

  test "finds the literals of a struct behind every form of alias", %{tmp_dir: dir} do
    order = """
    defmodule Shop.Order do
      alias __MODULE__
      defmodule Line do
        @enforce_keys [:a, :b, :c, :d, :e, :f]
        defstruct @enforce_keys
        @type t :: %__MODULE__{
                a: atom() | nil,
                b: atom() | nil,
                c: atom() | nil,
                d: atom() | nil,
                e: atom() | nil,
                f: atom() | nil
              }
      end

      def child(x), do: %__MODULE__.Line{a: nil, b: x, c: x, d: x, e: x, f: x}
      def own(x), do: %Order.Line{a: x, b: nil, c: x, d: x, e: x, f: x}
    end
    """

    assert scan(dir, order) == for(field <- ~w(c d e f), do: {"enforced", "Shop.Order.Line.#{field}"})

    assert scan(
             dir,
             order <>
               """
               defmodule Shop.Import do
                 alias Shop.Order, as: Purchase, warn: false
                 alias Shop.{Coupon, Order}
                 alias Shop.Order.{Line}

                 def renamed(x), do: %Purchase.Line{a: x, b: x, c: nil, d: x, e: x, f: x}
                 def grouped(x), do: %Order.Line{a: x, b: x, c: x, d: nil, e: x, f: x}

                 defmodule Row do
                   def inherited(x), do: %Line{a: x, b: x, c: x, d: x, e: nil, f: x}
                 end
               end
               """
           ) == [{"enforced", "Shop.Order.Line.f"}]
  end

  test "lists a field that denies nil without a value, and a field that t() leaves out", %{tmp_dir: dir} do
    assert scan(dir, """
           defmodule Shop.Cart do
             @enforce_keys [:id]
             @fields [:buyer, lines: []]
             defstruct @enforce_keys ++ @fields ++ [:note]
             @opaque t :: %__MODULE__{id: String.t(), buyer: String.t(), lines: [atom()]}
           end

           defmodule Shop.Payment do
             defstruct [:state, :paid_at]
             @type t :: %__MODULE__{state: :open, paid_at: nil} | %__MODULE__{state: :paid, paid_at: Date.t()}
             def open, do: %__MODULE__{state: :open, paid_at: nil}
           end

           defmodule Shop.Draft do
             defstruct [:title]
             @type t :: %__MODULE__{}
           end

           defmodule Shop.Marker do
             defstruct []
           end
           """) == [
             {"untyped", "Shop.Cart.note"},
             {"unset", "Shop.Cart.buyer"},
             {"unset", "Shop.Payment.state"},
             {"untyped", "Shop.Draft.t"}
           ]
  end

  test "compares a stored field with its column in the dump", %{tmp_dir: dir} do
    dump = Path.join(dir, "structure.sql")

    File.write!(dump, """
    CREATE TABLE public.orders (
        id uuid NOT NULL,
        buyer_id uuid NOT NULL,
        coupon_id uuid,
        total_cents integer NOT NULL,
        note text,
        state character varying(255) DEFAULT 'open'::character varying NOT NULL,
        channel character varying(255) DEFAULT 'web'::character varying NOT NULL,
        lines jsonb,
        CONSTRAINT paid CHECK (((state)::text = 'paid'::text))
    );
    """)

    source = """
    defmodule Shop.Order do
      schema "orders" do
        field :amount, :integer, source: :total_cents
        field :note, :string
        field :state, :string
        field :channel, :string, default: "web"
        field :selected, :boolean, virtual: true
        belongs_to :buyer, Shop.Person
        belongs_to :gift, Shop.Coupon, foreign_key: :coupon_id
        embeds_many :lines, Shop.Line
        has_many :refunds, Shop.Refund
      end

      @type t :: %__MODULE__{
              id: String.t() | nil,
              amount: integer() | nil,
              note: String.t(),
              state: String.t(),
              channel: String.t(),
              selected: boolean() | nil,
              buyer: Shop.Person.t(),
              buyer_id: String.t(),
              gift: Shop.Coupon.t(),
              coupon_id: String.t() | nil,
              lines: [Shop.Line.t()],
              refunds: [Shop.Refund.t()]
            }
    end
    """

    assert scan(dir, source, [dump]) == [
             {"open", "Shop.Order.id"},
             {"open", "Shop.Order.amount"},
             {"closed", "Shop.Order.note"},
             {"database_default", "Shop.Order.state"},
             {"closed", "Shop.Order.gift"}
           ]

    assert capture_io(:stderr, fn -> NilFields.run([dir]) end) == "1 stored schemas need a .sql dump\n"

    File.write!(dump, "")
    assert capture_io(:stderr, fn -> NilFields.run([dir, dump]) end) == "Not in the dump: Shop.Order\n"
  end

  test "compares an embedded field with what every public changeset requires", %{tmp_dir: dir} do
    assert scan(dir, ~S"""
           defmodule Shop.Form do
             @required ~w(name email)a
             @type t :: %__MODULE__{
                     name: String.t() | nil,
                     email: String.t() | nil,
                     city: String.t(),
                     plan: String.t(),
                     terms: boolean()
                   }

             embedded_schema do
               field :name, :string
               field :email, :string
               field :city, :string
               field :plan, :string
               field :terms, :boolean, default: false
             end

             def changeset(form, attrs) do
               form
               |> cast(attrs, @required)
               |> validate_required(@required ++ [:city])
               |> Ecto.Changeset.validate_required(:plan)
             end

             def rename(form, attrs) do
               changeset = form |> cast(attrs, [:name]) |> validate_required([:name, :plan])
               if attrs.city, do: validate_required(changeset, [:city]), else: changeset
             end
           end
           """) == [{"required", "Shop.Form.name"}, {"unchecked", "Shop.Form.city"}]
  end

  test "ignores an optional field of a struct that no literal builds", %{tmp_dir: dir} do
    assert scan(dir, """
           defmodule Shop.Draft do
             defstruct [:title]
             @type t :: %__MODULE__{title: String.t() | nil}
             def new(attrs), do: struct!(__MODULE__, attrs)
           end
           """) == []
  end

  test "reports invalid source instead of a clean audit", %{tmp_dir: dir} do
    file = Path.join(dir, "broken.ex")
    File.write!(file, "defmodule Shop do")

    {error, status} =
      System.cmd("elixir", ["--erl", "+S 2:2", Path.join(__DIR__, "fields.exs"), file], stderr_to_stdout: true)

    assert status != 0
    assert error =~ "broken.ex"
  end

  defp scan(dir, source, dumps \\ []) do
    file = Path.join(dir, "fields.ex")
    File.write!(file, source)
    output = capture_io(fn -> NilFields.run([dir | dumps]) end)

    for line <- String.split(output, "\n", trim: true) do
      [location, kind, field, _detail] = String.split(line, "\t")
      assert location =~ ~r/\A#{Regex.escape(file)}:\d+\z/
      {kind, field}
    end
  end
end
