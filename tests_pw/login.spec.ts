import { test, expect } from '@playwright/test';
import { pathToFileURL } from 'url';
import path from 'path';

// demo файлыг file:// URL болгоно (зам дахь зай, кирилл үсгийг зөв кодлоно)
const pageUrl = (name: string) => pathToFileURL(path.resolve(__dirname, '..', name)).href;

// Аль хуудсыг шалгахаа орчны хувьсагчаар сольно:
//   DEMO=demo-v2.html npx playwright test
const DEMO = process.env.DEMO ?? 'demo-v1.html';

test(`id локатор — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('#loginBtn').click();
});

// Ажил 3: self-healing — эвдэрсэн '#loginBtn'-ийн оронд AI-ийн санал болгосон локатор
// (итгэлцэл ~90%, үндэслэл: prompts/ajil3.md). Дээрх анхны тестийг хэвээр үлдээсэн.
//   DEMO=demo-v2.html npx playwright test -g self-healing
test(`self-healing локатор (AI-ийн санал) — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  await page.locator('role=button[name="Нэвтрэх"]').click();
});
// Ажил 3: семантик локатор — элементийг хэрэглэгчид харагдах үүрэг (button) ба
// нэрээр ("Нэвтрэх") нь олно. id, class, DOM бүтцээс хамаарахгүй тул v1, v2 хоёуланд ажиллана.
//   npx playwright test -g семантик
//   DEMO=demo-v2.html npx playwright test -g семантик
test(`семантик локатор (getByRole) — ${DEMO}`, async ({ page }) => {
  await page.goto(pageUrl(DEMO));
  const loginButton = page.getByRole('button', { name: 'Нэвтрэх' });
  await expect(loginButton).toHaveCount(1);
  await loginButton.click();
});
