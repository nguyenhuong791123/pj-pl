import { test, expect } from "@playwright/test";

test.describe("認証フロー", () => {
  test("ログインページが表示される", async ({ page }) => {
    await page.goto("/login");
    await expect(page.getByText("ログインしてください")).toBeVisible();
    await expect(page.getByLabel("メールアドレス")).toBeVisible();
    await expect(page.getByLabel("パスワード")).toBeVisible();
    await expect(page.getByRole("button", { name: "ログイン" })).toBeVisible();
  });

  test("デモアカウントボタンが表示される", async ({ page }) => {
    await page.goto("/login");
    await expect(page.getByRole("button", { name: "ADMIN" })).toBeVisible();
    await expect(page.getByRole("button", { name: "PM" })).toBeVisible();
    await expect(page.getByRole("button", { name: "MEMBER" })).toBeVisible();
  });

  test("ADMINでログインしてダッシュボードに遷移する", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("メールアドレス").fill("admin@vnext.vn");
    await page.getByLabel("パスワード").fill("Admin1234!");
    await page.getByRole("button", { name: "ログイン" }).click();
    await expect(page).toHaveURL("/");
    await expect(page.getByText("ダッシュボード")).toBeVisible();
  });

  test("PMでログインしてダッシュボードに遷移する", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("メールアドレス").fill("pm@vnext.vn");
    await page.getByLabel("パスワード").fill("Pm123456!");
    await page.getByRole("button", { name: "ログイン" }).click();
    await expect(page).toHaveURL("/");
    await expect(page.getByText("ダッシュボード")).toBeVisible();
  });

  test("MEMBERでログインしてダッシュボードに遷移する", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("メールアドレス").fill("member@vnext.vn");
    await page.getByLabel("パスワード").fill("Member123!");
    await page.getByRole("button", { name: "ログイン" }).click();
    await expect(page).toHaveURL("/");
    await expect(page.getByText("ダッシュボード")).toBeVisible();
  });

  test("誤った認証情報でエラーが表示される", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("メールアドレス").fill("wrong@example.com");
    await page.getByLabel("パスワード").fill("WrongPass1!");
    await page.getByRole("button", { name: "ログイン" }).click();
    // ログイン失敗のエラートーストまたはメッセージが表示される
    await expect(
      page.getByText(/ログインに失敗しました|パスワードが違います|認証/)
    ).toBeVisible({ timeout: 10000 });
  });

  test("フォーム未入力でバリデーションエラーが表示される", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("button", { name: "ログイン" }).click();
    await expect(page.getByText("必須です").first()).toBeVisible();
  });

  test("未認証でルートにアクセスするとログインページにリダイレクトされる", async ({ page }) => {
    // ローカルストレージをクリア
    await page.goto("/login");
    await page.evaluate(() => localStorage.clear());
    await page.goto("/");
    await expect(page).toHaveURL("/login");
  });

  test("ADMINでログアウトするとログインページに戻る", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("メールアドレス").fill("admin@vnext.vn");
    await page.getByLabel("パスワード").fill("Admin1234!");
    await page.getByRole("button", { name: "ログイン" }).click();
    await expect(page).toHaveURL("/");

    await page.getByRole("button", { name: "ログアウト" }).click();
    await expect(page).toHaveURL("/login");
  });
});
