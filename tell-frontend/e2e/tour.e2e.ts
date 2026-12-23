import { expect, test } from '@playwright/test'

// The first-visit tutorial, replayed from Settings (the deck of the shared test backend may not be empty).
test('the tutorial walks through the app, and can be replayed from Settings', async ({ page }) => {
  await page.goto('/')
  await expect(page.locator('.tour')).toHaveCount(0) // already seen (playwright.config.ts)
  await page.locator('header .profile-btn').click()
  await page.getByRole('button', { name: 'Replay the tutorial' }).click()

  const tour = page.getByRole('dialog', { name: 'Tutorial' })
  await expect(tour).toContainText('Welcome to TELL')
  await expect(page.locator('header > select')).toHaveClass(/tour-spot/)

  await tour.getByRole('button', { name: 'Next' }).click()
  await expect(tour).toContainText('Start with the starters')
  await expect(page.locator('nav').getByRole('button', { name: /Levels/ })).toHaveAttribute('aria-current', 'page')
  await expect(tour.getByRole('button', { name: /A1/ })).toBeVisible()

  for (let i = 0; i < 6; i++) await tour.getByRole('button', { name: 'Next' }).click()
  await expect(tour).toContainText('Progress and settings')
  await tour.getByRole('button', { name: "Let's go" }).click()
  await expect(tour).toHaveCount(0)
  await page.reload()
  await expect(page.locator('.tour')).toHaveCount(0)
})
