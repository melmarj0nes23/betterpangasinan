const { test, expect } = require('./tile-fixture');

test('custom 404.html renders branded recovery navigation', async ({ page }) => {
  await page.goto('/404.html');
  await expect(page.locator('main h1')).toHaveText('We could not find that page');
  await expect(page.locator('main a[href="index.html"]')).toBeVisible();
  await expect(page.locator('main a[href="transparency.html"]')).toBeVisible();
  await expect(page.locator('main a[href="lgus.html"]')).toBeVisible();
});

test('navigation and same-page filters work under Cloudflare Pages extensionless Pretty URLs', async ({ page }) => {
  await page.route(/^http:\/\/127\.0\.0\.1:8765\/(about|national-budget|finances)(?:\?.*)?$/, async route => {
    const url = new URL(route.request().url());
    const response = await route.fetch({ url: `${url.origin}${url.pathname}.html${url.search}` });
    await route.fulfill({ response });
  });

  await page.goto('/about');
  await expect(page.locator('.nav-links a[href="about.html"]')).toHaveAttribute('aria-current', 'page');

  let jsonRequests = 0;
  page.on('request', request => {
    if (/\/data\/national-budget\/2027\/[^/]+\.json$/.test(request.url())) jsonRequests++;
  });
  await page.goto('/national-budget?q=road#projects');
  await expect.poll(() => jsonRequests).toBe(5);
  await page.locator('[data-section-item="offices"]').click();
  await expect(page).toHaveURL(/\/national-budget\?q=road#offices$/);
  expect(jsonRequests).toBe(5);

  await page.goto('/finances?lgu=lgu-0105518000');
  await expect(page.locator('#lgu-profile-shortcut a')).toHaveAttribute('href', /lgu\.html\?id=lgu-0105518000#finances/);
});
