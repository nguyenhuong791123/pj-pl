import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { Badge, statusBadge } from "./Badge";

describe("Badge コンポーネント", () => {
  it("children が表示される", () => {
    render(<Badge>テスト</Badge>);
    expect(screen.getByText("テスト")).toBeInTheDocument();
  });

  it("デフォルトバリアントのクラスが適用される", () => {
    render(<Badge variant="default">デフォルト</Badge>);
    const el = screen.getByText("デフォルト");
    expect(el).toHaveClass("bg-gray-100");
  });

  it("success バリアントのクラスが適用される", () => {
    render(<Badge variant="success">成功</Badge>);
    const el = screen.getByText("成功");
    expect(el).toHaveClass("bg-green-100");
  });

  it("danger バリアントのクラスが適用される", () => {
    render(<Badge variant="danger">危険</Badge>);
    const el = screen.getByText("危険");
    expect(el).toHaveClass("bg-red-100");
  });

  it("warning バリアントのクラスが適用される", () => {
    render(<Badge variant="warning">警告</Badge>);
    const el = screen.getByText("警告");
    expect(el).toHaveClass("bg-yellow-100");
  });

  it("info バリアントのクラスが適用される", () => {
    render(<Badge variant="info">情報</Badge>);
    const el = screen.getByText("情報");
    expect(el).toHaveClass("bg-blue-100");
  });

  it("secondary バリアントのクラスが適用される", () => {
    render(<Badge variant="secondary">セカンダリ</Badge>);
    const el = screen.getByText("セカンダリ");
    expect(el).toHaveClass("bg-indigo-100");
  });

  it("追加クラスが反映される", () => {
    render(<Badge className="mt-2">追加クラス</Badge>);
    const el = screen.getByText("追加クラス");
    expect(el).toHaveClass("mt-2");
  });
});

describe("statusBadge ヘルパー", () => {
  it("DRAFT → 下書き", () => {
    const { container } = render(<>{statusBadge("DRAFT")}</>);
    expect(container).toHaveTextContent("下書き");
  });

  it("PENDING → 承認待ち", () => {
    const { container } = render(<>{statusBadge("PENDING")}</>);
    expect(container).toHaveTextContent("承認待ち");
  });

  it("APPROVED → 承認済", () => {
    const { container } = render(<>{statusBadge("APPROVED")}</>);
    expect(container).toHaveTextContent("承認済");
  });

  it("REJECTED → 却下", () => {
    const { container } = render(<>{statusBadge("REJECTED")}</>);
    expect(container).toHaveTextContent("却下");
  });

  it("ACTIVE → 進行中", () => {
    const { container } = render(<>{statusBadge("ACTIVE")}</>);
    expect(container).toHaveTextContent("進行中");
  });

  it("ADMIN → ADMIN", () => {
    const { container } = render(<>{statusBadge("ADMIN")}</>);
    expect(container).toHaveTextContent("ADMIN");
  });

  it("PM → PM", () => {
    const { container } = render(<>{statusBadge("PM")}</>);
    expect(container).toHaveTextContent("PM");
  });

  it("MEMBER → MEMBER", () => {
    const { container } = render(<>{statusBadge("MEMBER")}</>);
    expect(container).toHaveTextContent("MEMBER");
  });

  it("EMPLOYEE → 社員", () => {
    const { container } = render(<>{statusBadge("EMPLOYEE")}</>);
    expect(container).toHaveTextContent("社員");
  });

  it("BP → BP", () => {
    const { container } = render(<>{statusBadge("BP")}</>);
    expect(container).toHaveTextContent("BP");
  });

  it("未定義ステータスはそのまま表示", () => {
    const { container } = render(<>{statusBadge("UNKNOWN_STATUS")}</>);
    expect(container).toHaveTextContent("UNKNOWN_STATUS");
  });
});
