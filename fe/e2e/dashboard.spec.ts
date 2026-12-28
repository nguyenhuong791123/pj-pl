import { test, expect } from "@playwright/test";

test.describe("ダッシュボード", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("メールアドレス").fill("admin@vnext.vn");
    await page.getByLabel("パスワード").fill("Admin1234!");
    await page.getByRole("button", { name: "ログイン" }).click();
    await expect(page).toHaveURL("/");
  });

  test("KPI カードが表示される", async ({ page }) => {
    await expect(page.getByText("登録メンバー数")).toBeVisible();
    await expect(page.getByText("進行中プロジェクト")).toBeVisible();
    await expect(page.getByText("承認待ちアサイン")).toBeVisible();
    await expect(page.getByText("過稼働メンバー数")).toBeVisible();
  });

  test("月別稼働状況チャートセクションが表示される", async ({ page }) => {
    await expect(page.getByText("月別稼働状況（過去6ヶ月）")).toBeVisible();
  });

  test("アラート一覧セクションが表示される", async ({ page }) => {
    await expect(page.getByText("アラート一覧")).toBeVisible();
  });

  test("サイドバーのナビゲーションが表示される", async ({ page }) => {
    await expect(page.getByText("ダッシュボード")).toBeVisible();
    await expect(page.getByText("アサイン申請")).toBeVisible();
    await expect(page.getByText("工数登録")).toBeVisible();
  });

  test("ADMINにはすべてのメニューが表示される", async ({ page }) => {
    await expect(page.getByText("監査ログ")).toBeVisible();
    await expect(page.getByText("レポート・粗利")).toBeVisible();
    await expect(page.getByText("マスタ管理")).toBeVisible();
  });
});
