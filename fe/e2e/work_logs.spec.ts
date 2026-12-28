import { test, expect } from "@playwright/test";

async function loginAsAdmin(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("メールアドレス").fill("admin@vnext.vn");
  await page.getByLabel("パスワード").fill("Admin1234!");
  await page.getByRole("button", { name: "ログイン" }).click();
  await expect(page).toHaveURL("/");
}

test.describe("工数登録", () => {
  test.beforeEach(async ({ page }) => {
    await loginAsAdmin(page);
    await page.goto("/work-logs");
    await expect(page.getByText("工数登録")).toBeVisible();
  });

  test("工数一覧が表示される", async ({ page }) => {
    await expect(page.getByText("日付")).toBeVisible();
    await expect(page.getByText("メンバー")).toBeVisible();
    await expect(page.getByText("プロジェクト")).toBeVisible();
    await expect(page.getByText("工数 (h)")).toBeVisible();
  });

  test("工数登録ボタンでモーダルが開く", async ({ page }) => {
    await page.getByRole("button", { name: "工数登録" }).click();
    await expect(page.getByRole("heading", { name: "工数登録" })).toBeVisible();
    await expect(page.getByText("プロジェクト")).toBeVisible();
    await expect(page.getByText("作業日")).toBeVisible();
    await expect(page.getByText("工数（時間）")).toBeVisible();
  });

  test("工数を登録して一覧に表示される", async ({ page }) => {
    await page.getByRole("button", { name: "工数登録" }).click();

    // メンバーを選択（ADMIN なのでメンバー選択肢が表示される）
    const memberSelect = page.locator("select").nth(0);
    await memberSelect.selectOption({ index: 1 });

    // プロジェクトを選択
    const projectSelect = page.locator("select").nth(1);
    await projectSelect.selectOption({ index: 1 });

    // 作業日
    const dateInput = page.locator("input[type='date']");
    await dateInput.fill("2026-12-01");

    // 工数
    const hoursInput = page.locator("input[type='number']");
    await hoursInput.fill("8");

    await page.getByRole("button", { name: "登録" }).click();

    await expect(page.getByText("工数を登録しました")).toBeVisible({ timeout: 10000 });
  });

  test("工数登録フォームのキャンセル", async ({ page }) => {
    await page.getByRole("button", { name: "工数登録" }).click();
    await expect(page.getByRole("heading", { name: "工数登録" })).toBeVisible();
    await page.getByRole("button", { name: "キャンセル" }).click();
    await expect(page.getByText("工数登録")).toBeVisible();
  });
});
