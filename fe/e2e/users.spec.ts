import { test, expect } from "@playwright/test";

async function loginAsAdmin(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("メールアドレス").fill("admin@vnext.vn");
  await page.getByLabel("パスワード").fill("Admin1234!");
  await page.getByRole("button", { name: "ログイン" }).click();
  await expect(page).toHaveURL("/");
}

test.describe("メンバー管理", () => {
  test.beforeEach(async ({ page }) => {
    await loginAsAdmin(page);
    await page.goto("/users");
    await expect(page.getByText("メンバー管理")).toBeVisible();
  });

  test("メンバー一覧が表示される", async ({ page }) => {
    // テーブルヘッダー確認
    await expect(page.getByText("氏名")).toBeVisible();
    await expect(page.getByText("メールアドレス")).toBeVisible();
    await expect(page.getByText("ロール")).toBeVisible();
    await expect(page.getByText("部署")).toBeVisible();
  });

  test("シードデータのADMINユーザーが一覧に存在する", async ({ page }) => {
    await expect(page.getByText("admin@vnext.vn")).toBeVisible();
  });

  test("氏名・メールで検索ができる", async ({ page }) => {
    const searchInput = page.getByPlaceholder("氏名・メールで検索");
    await searchInput.fill("admin");
    await page.waitForTimeout(1000);
    await expect(page.getByText("admin@vnext.vn")).toBeVisible();
  });

  test("ロールフィルターが機能する", async ({ page }) => {
    const roleSelect = page.locator("select");
    await roleSelect.selectOption("ADMIN");
    await page.waitForTimeout(1000);
    // ADMIN バッジが表示される
    await expect(page.getByText("ADMIN").first()).toBeVisible();
  });

  test("新規追加ボタンでモーダルが開く", async ({ page }) => {
    await page.getByRole("button", { name: "新規追加" }).click();
    await expect(page.getByText("メンバー追加")).toBeVisible();
    await expect(page.getByText("氏名")).toBeVisible();
    await expect(page.getByText("メールアドレス")).toBeVisible();
  });

  test("新規メンバーを作成して一覧に表示される", async ({ page }) => {
    const uid = Date.now();
    await page.getByRole("button", { name: "新規追加" }).click();

    await page.getByLabel("氏名").fill(`テスト ${uid}`);
    await page.getByLabel("メールアドレス").fill(`test${uid}@example.com`);
    // パスワードフィールド
    const passwordInput = page.locator("input[type='password']");
    await passwordInput.fill("Test1234!");

    await page.getByRole("button", { name: "保存" }).click();

    await expect(page.getByText("作成しました")).toBeVisible({ timeout: 10000 });

    // 検索で確認
    await page.getByPlaceholder("氏名・メールで検索").fill(`test${uid}@example.com`);
    await page.waitForTimeout(1000);
    await expect(page.getByText(`test${uid}@example.com`)).toBeVisible();
  });

  test("メンバー追加フォームのキャンセル", async ({ page }) => {
    await page.getByRole("button", { name: "新規追加" }).click();
    await expect(page.getByText("メンバー追加")).toBeVisible();
    await page.getByRole("button", { name: "キャンセル" }).click();
    await expect(page.getByText("メンバー管理")).toBeVisible();
  });
});
