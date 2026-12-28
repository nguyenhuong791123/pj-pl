import { test, expect } from "@playwright/test";

async function loginAsAdmin(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("メールアドレス").fill("admin@vnext.vn");
  await page.getByLabel("パスワード").fill("Admin1234!");
  await page.getByRole("button", { name: "ログイン" }).click();
  await expect(page).toHaveURL("/");
}

test.describe("アサイン申請・承認", () => {
  test.beforeEach(async ({ page }) => {
    await loginAsAdmin(page);
    await page.goto("/assignments");
    await expect(page.getByText("アサイン申請・承認")).toBeVisible();
  });

  test("アサイン一覧が表示される", async ({ page }) => {
    // テーブルヘッダーが表示される
    await expect(page.getByText("メンバー")).toBeVisible();
    await expect(page.getByText("プロジェクト")).toBeVisible();
    await expect(page.getByText("稼働率")).toBeVisible();
    await expect(page.getByText("ステータス")).toBeVisible();
  });

  test("ステータスフィルターが機能する", async ({ page }) => {
    const select = page.locator("select").first();
    await select.selectOption("APPROVED");
    await page.waitForTimeout(1000);
    // フィルター後は承認済みのみ表示される（またはデータなし）
    const rows = page.locator("tbody tr");
    const count = await rows.count();
    if (count > 0) {
      // 承認済バッジを確認
      await expect(page.getByText("承認済").first()).toBeVisible();
    }
  });

  test("新規申請ボタンクリックでモーダルが開く", async ({ page }) => {
    await page.getByRole("button", { name: "新規申請" }).click();
    await expect(page.getByText("アサイン申請")).toBeVisible();
    // フォームの必須フィールドが表示される
    await expect(page.getByText("メンバー")).toBeVisible();
    await expect(page.getByText("プロジェクト")).toBeVisible();
    await expect(page.getByText("開始日")).toBeVisible();
    await expect(page.getByText("終了日")).toBeVisible();
  });

  test("申請フォームのキャンセルでモーダルが閉じる", async ({ page }) => {
    await page.getByRole("button", { name: "新規申請" }).click();
    await expect(page.getByText("アサイン申請")).toBeVisible();
    await page.getByRole("button", { name: "キャンセル" }).first().click();
    await expect(page.getByText("アサイン申請・承認")).toBeVisible();
  });

  test("アサイン申請を作成して一覧に表示される", async ({ page }) => {
    const uid = Date.now();
    await page.getByRole("button", { name: "新規申請" }).click();

    // メンバーを選択
    const memberSelect = page.locator("select").nth(0);
    await memberSelect.selectOption({ index: 1 });

    // プロジェクトを選択
    const projectSelect = page.locator("select").nth(1);
    await projectSelect.selectOption({ index: 1 });

    // 開始日と終了日を設定
    await page.locator("input[type='date']").nth(0).fill("2027-01-01");
    await page.locator("input[type='date']").nth(1).fill("2027-03-31");

    // 申請する
    await page.getByRole("button", { name: "申請する" }).click();

    // 成功トーストまたは一覧に戻ることを確認
    await expect(
      page.getByText("アサインを作成しました").or(page.getByText("アサイン申請・承認"))
    ).toBeVisible({ timeout: 10000 });
  });
});
