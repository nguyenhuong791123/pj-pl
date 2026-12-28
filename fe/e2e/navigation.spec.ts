import { test, expect } from "@playwright/test";

async function loginAsAdmin(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("メールアドレス").fill("admin@vnext.vn");
  await page.getByLabel("パスワード").fill("Admin1234!");
  await page.getByRole("button", { name: "ログイン" }).click();
  await expect(page).toHaveURL("/");
}

async function loginAsMember(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("メールアドレス").fill("member@vnext.vn");
  await page.getByLabel("パスワード").fill("Member123!");
  await page.getByRole("button", { name: "ログイン" }).click();
  await expect(page).toHaveURL("/");
}

test.describe("メニューからの画面遷移", () => {
  test("アサイン申請ページに遷移できる", async ({ page }) => {
    await loginAsAdmin(page);
    await page.getByText("アサイン申請").click();
    await expect(page).toHaveURL("/assignments");
    await expect(page.getByText("アサイン申請・承認")).toBeVisible();
  });

  test("工数登録ページに遷移できる", async ({ page }) => {
    await loginAsAdmin(page);
    await page.getByText("工数登録").click();
    await expect(page).toHaveURL("/work-logs");
    await expect(page.getByText("工数登録")).toBeVisible();
  });

  test("空きリソース検索ページに遷移できる", async ({ page }) => {
    await loginAsAdmin(page);
    await page.getByText("空きリソース検索").click();
    await expect(page).toHaveURL("/resources");
    await expect(page.getByText("空きリソース検索")).toBeVisible();
  });

  test("アサイン表（ガントチャート）ページに遷移できる", async ({ page }) => {
    await loginAsAdmin(page);
    await page.getByText("アサイン表").click();
    await expect(page).toHaveURL("/gantt");
    await expect(page.getByText("アサイン表（ガントチャート）")).toBeVisible();
  });

  test("通知ページに遷移できる", async ({ page }) => {
    await loginAsAdmin(page);
    // サイドバーの「通知」リンク
    await page.locator("nav").getByText("通知").click();
    await expect(page).toHaveURL("/notifications");
    // 通知ページのタイトルまたは空状態メッセージ
    await expect(page.getByText("通知").first()).toBeVisible();
  });

  test("ADMINはマスタ管理メニューを開けてメンバー管理に遷移できる", async ({ page }) => {
    await loginAsAdmin(page);
    await page.getByText("マスタ管理").click();
    await page.getByText("メンバー管理").click();
    await expect(page).toHaveURL("/users");
    await expect(page.getByText("メンバー管理")).toBeVisible();
  });

  test("ADMINはプロジェクト管理に遷移できる", async ({ page }) => {
    await loginAsAdmin(page);
    await page.getByText("マスタ管理").click();
    await page.getByText("プロジェクト").click();
    await expect(page).toHaveURL("/projects");
    await expect(page.getByText("プロジェクト管理")).toBeVisible();
  });

  test("ADMINは監査ログに遷移できる", async ({ page }) => {
    await loginAsAdmin(page);
    await page.getByText("監査ログ").click();
    await expect(page).toHaveURL("/audit-logs");
    await expect(page.getByText("監査ログ（ADMIN専用）")).toBeVisible();
  });

  test("ADMINはレポートに遷移できる", async ({ page }) => {
    await loginAsAdmin(page);
    await page.getByText("レポート・粗利").click();
    await expect(page).toHaveURL("/reports");
    await expect(page.getByText("レポート・粗利計算（ADMIN専用）")).toBeVisible();
  });

  test("MEMBERはダッシュボードとアサイン申請と工数登録のみ表示される", async ({ page }) => {
    await loginAsMember(page);
    await expect(page.getByText("ダッシュボード")).toBeVisible();
    await expect(page.getByText("アサイン申請")).toBeVisible();
    await expect(page.getByText("工数登録")).toBeVisible();
    // ADMIN 専用メニューは非表示
    await expect(page.getByText("監査ログ")).not.toBeVisible();
    await expect(page.getByText("レポート・粗利")).not.toBeVisible();
  });
});
