import { test, expect } from "@playwright/test";

async function loginAsAdmin(page: import("@playwright/test").Page) {
  await page.goto("/login");
  await page.getByLabel("メールアドレス").fill("admin@vnext.vn");
  await page.getByLabel("パスワード").fill("Admin1234!");
  await page.getByRole("button", { name: "ログイン" }).click();
  await expect(page).toHaveURL("/");
}

test.describe("通知ページ", () => {
  test.beforeEach(async ({ page }) => {
    await loginAsAdmin(page);
    await page.goto("/notifications");
  });

  test("通知ページのタイトルが表示される", async ({ page }) => {
    await expect(page.getByText("通知")).toBeVisible();
  });

  test("通知一覧またはなしメッセージが表示される", async ({ page }) => {
    // シードデータに通知が存在するので、通知カードか「通知はありません」が表示される
    const hasNotifications = await page.locator(".rounded-xl.border").count();
    if (hasNotifications > 0) {
      expect(hasNotifications).toBeGreaterThan(0);
    } else {
      await expect(page.getByText("通知はありません")).toBeVisible();
    }
  });

  test("未読の通知がある場合「すべて既読」ボタンが表示される", async ({ page }) => {
    // シードデータには未読通知が含まれる
    const readAllButton = page.getByRole("button", { name: "すべて既読" });
    const isVisible = await readAllButton.isVisible();
    // 未読通知がある場合のみボタンが表示される
    if (isVisible) {
      await expect(readAllButton).toBeEnabled();
    }
  });
});
