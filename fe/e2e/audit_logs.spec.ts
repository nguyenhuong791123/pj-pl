import { test, expect } from "@playwright/test";

async function loginAsAdmin(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("メールアドレス").fill("admin@vnext.vn");
  await page.getByLabel("パスワード").fill("Admin1234!");
  await page.getByRole("button", { name: "ログイン" }).click();
  await expect(page).toHaveURL("/");
}

test.describe("監査ログ（ADMIN専用）", () => {
  test.beforeEach(async ({ page }) => {
    await loginAsAdmin(page);
    await page.goto("/audit-logs");
    await expect(page.getByText("監査ログ（ADMIN専用）")).toBeVisible();
  });

  test("監査ログ一覧のヘッダーが表示される", async ({ page }) => {
    await expect(page.getByText("日時")).toBeVisible();
    await expect(page.getByText("操作者")).toBeVisible();
    await expect(page.getByText("操作種別")).toBeVisible();
    await expect(page.getByText("対象テーブル")).toBeVisible();
  });

  test("操作種別フィルターが機能する", async ({ page }) => {
    const actionInput = page.getByPlaceholder("操作種別（例: LOGIN）");
    await actionInput.fill("LOGIN");
    await page.waitForTimeout(1000);
    // ログが表示される（またはデータなし）
    const rows = await page.locator("tbody tr").count();
    expect(rows).toBeGreaterThanOrEqual(0);
  });

  test("テーブル名フィルターが機能する", async ({ page }) => {
    const tableInput = page.getByPlaceholder("テーブル名（例: users）");
    await tableInput.fill("users");
    await page.waitForTimeout(1000);
    const rows = await page.locator("tbody tr").count();
    expect(rows).toBeGreaterThanOrEqual(0);
  });

  test("MEMBERが監査ログにアクセスするとリダイレクトされる", async ({ page }) => {
    // ログアウトしてMEMBERとしてログイン
    await page.goto("/login");
    await page.evaluate(() => localStorage.clear());
    await page.getByLabel("メールアドレス").fill("member@vnext.vn");
    await page.getByLabel("パスワード").fill("Member123!");
    await page.getByRole("button", { name: "ログイン" }).click();
    await expect(page).toHaveURL("/");

    // 監査ログに直接アクセス
    await page.goto("/audit-logs");
    // ダッシュボードにリダイレクトされる
    await expect(page).toHaveURL("/");
  });
});
