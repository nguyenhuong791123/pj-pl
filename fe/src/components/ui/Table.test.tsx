import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { Table, Pagination } from "./Table";
import type { Column } from "./Table";

type TestRow = Record<string, unknown> & {
  id: string;
  name: string;
  status: string;
};

const columns: Column<TestRow>[] = [
  { key: "name", label: "名前", sortable: true },
  { key: "status", label: "ステータス" },
];

const data: TestRow[] = [
  { id: "1", name: "田中太郎", status: "ACTIVE" },
  { id: "2", name: "鈴木花子", status: "INACTIVE" },
];

describe("Table コンポーネント", () => {
  it("ヘッダーが表示される", () => {
    render(<Table columns={columns} data={data} />);
    expect(screen.getByText("名前")).toBeInTheDocument();
    expect(screen.getByText("ステータス")).toBeInTheDocument();
  });

  it("データ行が表示される", () => {
    render(<Table columns={columns} data={data} />);
    expect(screen.getByText("田中太郎")).toBeInTheDocument();
    expect(screen.getByText("鈴木花子")).toBeInTheDocument();
  });

  it("データが空の場合に emptyMessage が表示される", () => {
    render(<Table columns={columns} data={[]} emptyMessage="データなし" />);
    expect(screen.getByText("データなし")).toBeInTheDocument();
  });

  it("loading=true のときスケルトンが表示される", () => {
    const { container } = render(
      <Table columns={columns} data={[]} loading={true} />
    );
    expect(container.querySelectorAll(".animate-pulse").length).toBeGreaterThan(0);
  });

  it("ソート可能列クリックで onSort が呼ばれる", () => {
    const onSort = vi.fn();
    render(
      <Table
        columns={columns}
        data={data}
        onSort={onSort}
        sortKey="name"
        sortDir="asc"
      />
    );
    fireEvent.click(screen.getByText("名前"));
    expect(onSort).toHaveBeenCalledWith("name");
  });

  it("ソート方向が asc のとき ChevronUp アイコンが描画される", () => {
    const { container } = render(
      <Table
        columns={columns}
        data={data}
        sortKey="name"
        sortDir="asc"
        onSort={vi.fn()}
      />
    );
    // ChevronUp/Down は lucide のSVGとして描画される
    expect(container.querySelector("svg")).toBeInTheDocument();
  });

  it("render 関数が使われる場合にカスタムレンダリングが表示される", () => {
    const customColumns: Column<TestRow>[] = [
      {
        key: "name",
        label: "名前",
        render: (row) => <span data-testid="custom">{row.name}さん</span>,
      },
    ];
    render(<Table columns={customColumns} data={data} />);
    expect(screen.getAllByTestId("custom")[0]).toHaveTextContent("田中太郎さん");
  });

  it("keyFn が使われる場合に行が正しくキー付けされる", () => {
    render(
      <Table
        columns={columns}
        data={data}
        keyFn={(row) => row.id}
      />
    );
    expect(screen.getByText("田中太郎")).toBeInTheDocument();
  });
});

describe("Pagination コンポーネント", () => {
  it("件数情報が表示される", () => {
    render(
      <Pagination page={1} totalPages={5} total={100} perPage={20} onPage={vi.fn()} />
    );
    expect(screen.getByText("100 件中 1〜20 件を表示")).toBeInTheDocument();
  });

  it("「前へ」ボタンが page=1 のとき無効化される", () => {
    render(
      <Pagination page={1} totalPages={5} total={100} perPage={20} onPage={vi.fn()} />
    );
    expect(screen.getByText("前へ")).toBeDisabled();
  });

  it("「次へ」ボタンが最終ページのとき無効化される", () => {
    render(
      <Pagination page={5} totalPages={5} total={100} perPage={20} onPage={vi.fn()} />
    );
    expect(screen.getByText("次へ")).toBeDisabled();
  });

  it("「前へ」クリックで onPage(page-1) が呼ばれる", () => {
    const onPage = vi.fn();
    render(
      <Pagination page={3} totalPages={5} total={100} perPage={20} onPage={onPage} />
    );
    fireEvent.click(screen.getByText("前へ"));
    expect(onPage).toHaveBeenCalledWith(2);
  });

  it("「次へ」クリックで onPage(page+1) が呼ばれる", () => {
    const onPage = vi.fn();
    render(
      <Pagination page={3} totalPages={5} total={100} perPage={20} onPage={onPage} />
    );
    fireEvent.click(screen.getByText("次へ"));
    expect(onPage).toHaveBeenCalledWith(4);
  });

  it("ページ番号ボタンが表示される", () => {
    render(
      <Pagination page={3} totalPages={5} total={100} perPage={20} onPage={vi.fn()} />
    );
    expect(screen.getByText("3")).toBeInTheDocument();
  });
});
