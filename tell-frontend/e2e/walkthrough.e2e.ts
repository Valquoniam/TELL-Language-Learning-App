import { expect, test } from '@playwright/test'

// The first-visit walkthrough, replayed from Settings (it is marked as done for the tests: playwright.config.ts).
test('the walkthrough opens the app one part at a time, and can be skipped', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByRole('dialog', { name: 'Walkthrough' })).toHaveCount(0)
  await page.locator('header .profile-btn').click()
  await page.getByRole('button', { name: 'Replay the walkthrough' }).click()

  const walk = page.getByRole('dialog', { name: 'Walkthrough' })
  await expect(walk).toContainText('Welcome to TELL')
  const nav = page.locator('nav')
  await expect(nav.getByRole('button', { name: /Cards/ })).toBeDisabled()
  await expect(nav.getByRole('button', { name: /Levels/ })).toHaveAttribute('aria-current', 'page')

  await walk.getByRole('button', { name: 'Next' }).click()
  await expect(walk).toContainText('Your AI, first')
  await expect(page.locator('.gemini-quick')).toHaveClass(/tour-spot/)
  await expect(page.getByRole('link', { name: /Get my free key/ })).toBeVisible()
  await walk.getByRole('button', { name: 'Skip this step' }).click()
  await expect(walk.getByText('I want to learn')).toBeVisible()
  await expect(page.locator('header > select')).toHaveClass(/tour-spot/)
  await walk.getByRole('button', { name: 'Next' }).click()
  await walk.getByRole('button', { name: 'A2' }).click()
  await expect(walk.getByRole('button', { name: /Add the words from A1 to B1/ })).toBeVisible()
  await walk.getByRole('button', { name: 'Skip this step' }).click()
  await expect(walk).toContainText('Your deck')
  await expect(nav.getByRole('button', { name: /Deck/ })).toHaveAttribute('aria-current', 'page')
  await expect(nav.getByRole('button', { name: /Cards/ })).toBeDisabled()

  await walk.getByRole('button', { name: /Skip the walkthrough/ }).click()
  await expect(walk).toHaveCount(0)
  await expect(nav.getByRole('button', { name: /Cards/ })).toBeEnabled()
  await page.reload()
  await expect(page.getByRole('dialog', { name: 'Walkthrough' })).toHaveCount(0)
})
