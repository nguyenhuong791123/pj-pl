import { test, expect } from "@playwright/test";

async function loginAsAdmin(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("メールアドレス").fill("admin@vnext.vn");
  await page.getByLabel("パスワード").fill("Admin1234!");
  await page.getByRole("button", { name: "ログイン" }).click();
  await expect(page).toHaveURL("/");
}

test.describe("プロジェクト管理", () => {
  test.beforeEach(async ({ page }) => {
    await loginAsAdmin(page);
    await page.goto("/projects");
    await expect(page.getByText("プロジェクト管理")).toBeVisible();
  });

  test("プロジェクト一覧が表示される", async ({ page }) => {
    await expect(page.getByText("プロジェクト名")).toBeVisible();
    await expect(page.getByText("コード")).toBeVisible();
    await expect(page.getByText("顧客")).toBeVisible();
    await expect(page.getByText("ステータス")).toBeVisible();
  });

  test("シードデータのプロジェクトが表示される", async ({ page }) => {
    // シードデータには「V-Brain 生成AI基盤」が含まれる
    await expect(page.getByText("V-Brain 生成AI基盤")).toBeVisible();
  });

  test("プロジェクト名で検索ができる", async ({ page }) => {
    await page.getByPlaceholder("プロジェクト名で検索").fill("V-Brain");
    await page.waitForTimeout(1000);
    await expect(page.getByText("V-Brain 生成AI基盤")).toBeVisible();
  });

  test("新規追加ボタンでモーダルが開く", async ({ page }) => {
    await page.getByRole("button", { name: "新規追加" }).click();
    await expect(page.getByText("プロジェクト追加")).toBeVisible();
    await expect(page.getByText("プロジェクト名")).toBeVisible();
  });

  test("新規プロジェクトを作成して一覧に表示される", async ({ page }) => {
    const uid = Date.now();
    await page.getByRole("button", { name: "新規追加" }).click();

    // プロジェクト名とコードを入力
    await page.getByLabel("プロジェクト名").fill(`テストプロジェクト ${uid}`);
    await page.getByLabel("コード").fill(`TP${uid}`);

    // 顧客を選択
    const clientSelect = page.locator("select").first();
    await clientSelect.selectOption({ index: 1 });

    await page.getByRole("button", { name: "保存" }).click();

    await expect(page.getByText("作成しました")).toBeVisible({ timeout: 10000 });

    // 検索で確認
    await page.getByPlaceholder("プロジェクト名で検索").fill(`テストプロジェクト ${uid}`);
    await page.waitForTimeout(1000);
    await expect(page.getByText(`テストプロジェクト ${uid}`)).toBeVisible();
  });

  test("プロジェクト追加フォームのキャンセル", async ({ page }) => {
    await page.getByRole("button", { name: "新規追加" }).click();
    await expect(page.getByText("プロジェクト追加")).toBeVisible();
    await page.getByRole("button", { name: "キャンセル" }).click();
    await expect(page.getByText("プロジェクト管理")).toBeVisible();
  });
});
