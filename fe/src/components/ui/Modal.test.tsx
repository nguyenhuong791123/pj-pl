import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { Modal, ConfirmModal } from "./Modal";

describe("Modal コンポーネント", () => {
  it("open=false のときレンダリングされない", () => {
    render(
      <Modal open={false} onClose={vi.fn()} title="テストモーダル">
        <p>内容</p>
      </Modal>
    );
    expect(screen.queryByText("テストモーダル")).not.toBeInTheDocument();
  });

  it("open=true のときタイトルと内容が表示される", () => {
    render(
      <Modal open={true} onClose={vi.fn()} title="テストモーダル">
        <p>モーダル内容</p>
      </Modal>
    );
    expect(screen.getByText("テストモーダル")).toBeInTheDocument();
    expect(screen.getByText("モーダル内容")).toBeInTheDocument();
  });

  it("閉じるボタンクリックで onClose が呼ばれる", () => {
    const onClose = vi.fn();
    render(
      <Modal open={true} onClose={onClose} title="テスト">
        <p>内容</p>
      </Modal>
    );
    // X ボタン
    const closeButtons = screen.getAllByRole("button");
    fireEvent.click(closeButtons[0]);
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("背景クリックで onClose が呼ばれる", () => {
    const onClose = vi.fn();
    const { container } = render(
      <Modal open={true} onClose={onClose} title="テスト">
        <p>内容</p>
      </Modal>
    );
    // オーバーレイ（fixed inset-0 の div）
    const overlay = container.querySelector(".absolute.inset-0");
    if (overlay) fireEvent.click(overlay);
    expect(onClose).toHaveBeenCalled();
  });
});

describe("ConfirmModal コンポーネント", () => {
  it("open=false のときレンダリングされない", () => {
    render(
      <ConfirmModal
        open={false}
        onClose={vi.fn()}
        onConfirm={vi.fn()}
        title="確認"
        message="実行しますか？"
      />
    );
    expect(screen.queryByText("確認")).not.toBeInTheDocument();
  });

  it("タイトルとメッセージが表示される", () => {
    render(
      <ConfirmModal
        open={true}
        onClose={vi.fn()}
        onConfirm={vi.fn()}
        title="削除確認"
        message="本当に削除しますか？"
      />
    );
    expect(screen.getByText("削除確認")).toBeInTheDocument();
    expect(screen.getByText("本当に削除しますか？")).toBeInTheDocument();
  });

  it("確認ボタンクリックで onConfirm が呼ばれる", () => {
    const onConfirm = vi.fn();
    render(
      <ConfirmModal
        open={true}
        onClose={vi.fn()}
        onConfirm={onConfirm}
        title="確認"
        message="実行しますか？"
        confirmLabel="実行"
      />
    );
    fireEvent.click(screen.getByText("実行"));
    expect(onConfirm).toHaveBeenCalledTimes(1);
  });

  it("キャンセルボタンクリックで onClose が呼ばれる", () => {
    const onClose = vi.fn();
    render(
      <ConfirmModal
        open={true}
        onClose={onClose}
        onConfirm={vi.fn()}
        title="確認"
        message="実行しますか？"
      />
    );
    fireEvent.click(screen.getByText("キャンセル"));
    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("loading=true のとき確認ボタンが無効化される", () => {
    render(
      <ConfirmModal
        open={true}
        onClose={vi.fn()}
        onConfirm={vi.fn()}
        title="確認"
        message="実行しますか？"
        loading={true}
        confirmLabel="実行"
      />
    );
    expect(screen.getByText("処理中...")).toBeDisabled();
  });

  it("danger=true のとき赤系クラスが適用される", () => {
    render(
      <ConfirmModal
        open={true}
        onClose={vi.fn()}
        onConfirm={vi.fn()}
        title="削除"
        message="削除しますか？"
        danger={true}
        confirmLabel="削除"
      />
    );
    const btn = screen.getByText("削除");
    expect(btn).toHaveClass("bg-red-600");
  });
});
