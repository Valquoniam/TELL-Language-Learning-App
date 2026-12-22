import { expect, test, type Page } from '@playwright/test'

// Desktop (sidebar, two columns, keyboard) vs mobile (bottom tab bar, modals) layouts.
const tab = (page: Page) => page.locator('section.on')
const goTo = (page: Page, name: RegExp) => page.locator('nav').getByRole('button', { name }).click()
const isDesktop = (page: Page) => (page.viewportSize()?.width ?? 0) >= 1024

test.beforeEach(async ({ page }) => {
  await page.goto('/')
  await expect(page.locator('nav')).toBeVisible()
})

test('navigation is a sidebar on desktop and a bottom bar on mobile', async ({ page }) => {
  const nav = await page.locator('nav').boundingBox()
  const vp = page.viewportSize()!
  if (isDesktop(page)) {
    expect(nav!.x).toBe(0)
    expect(nav!.height).toBeGreaterThanOrEqual(vp.height - 1) // full height, on the left
    expect(nav!.width).toBeLessThan(300)
  } else {
    expect(nav!.y + nav!.height).toBeGreaterThanOrEqual(vp.height - 1) // stuck to the bottom
    expect(nav!.width).toBeGreaterThanOrEqual(vp.width - 1)
  }
})

test('Words: form and list side by side on desktop, stacked on mobile', async ({ page }) => {
  const form = await tab(page).locator('.split-a').boundingBox()
  const list = await tab(page).locator('.split-b').boundingBox()
  if (isDesktop(page)) expect(list!.x).toBeGreaterThan(form!.x + form!.width - 1)
  else expect(list!.y).toBeGreaterThan(form!.y + form!.height - 1)
})

test('flashcards: Space flips, → answers "I knew it" (desktop keyboard)', async ({ page }, info) => {
  test.skip(info.project.name !== 'desktop', 'keyboard shortcuts are for desktop')
  // A card of our own so the deck isn't empty
  const t = tab(page)
  await t.getByPlaceholder(/Word \(e\.g\. Hund\)/).fill('Tastatur')
  await t.getByPlaceholder('English', { exact: true }).fill('keyboard')
  await t.getByRole('button', { name: 'Save' }).click()
  await expect(t.locator('.it', { hasText: 'Tastatur' })).toBeVisible()

  await goTo(page, /Cards/)
  const card = tab(page).locator('.fc')
  await expect(card).toContainText('Tap to flip')
  await page.keyboard.press('Space')
  await expect(card).not.toContainText('Tap to flip')
  await page.keyboard.press('ArrowRight')
  await expect(tab(page).getByText(/All done for now/)).toBeVisible()

  // Typing in the sentence box must not trigger shortcuts: clean up instead
  await goTo(page, /Words/)
  const row = tab(page).locator('.it', { hasText: 'Tastatur' })
  await row.getByRole('button', { name: 'Delete' }).click()
  await row.getByRole('button', { name: 'Delete?' }).click()
  await expect(row).toHaveCount(0)
})

test('songs: a tapped word opens in the side panel on desktop, in a modal on mobile', async ({ page }, info) => {
  await goTo(page, /Songs/)
  const t = tab(page)
  const title = `Lied ${info.project.name}`
  await t.getByPlaceholder('Title').fill(title)
  await t.getByPlaceholder(/Paste the lyrics/).fill('Mein Herz schlägt schnell')
  await t.getByRole('button', { name: 'Save song' }).click()
  const row = t.locator('.it', { hasText: title })
  await row.getByRole('button', { name: 'Open' }).click()
  await t.locator('.sw', { hasText: 'Herz' }).click()

  if (isDesktop(page)) {
    await expect(t.locator('.lookup-panel')).toContainText('Herz')
    await expect(page.locator('.modal')).toHaveCount(0)
    await t.locator('.lookup-panel').getByRole('button', { name: 'Close' }).click()
  } else {
    await expect(page.locator('.modal')).toContainText('Herz')
    await page.locator('.modal').getByRole('button', { name: 'Close' }).click()
  }

  await t.getByRole('button', { name: 'Back' }).click()
  await row.getByRole('button', { name: 'Delete' }).click()
  await row.getByRole('button', { name: 'Delete?' }).click()
  await expect(row).toHaveCount(0)
})

test('talking buddy: answers, corrects, and a tapped word opens its card', async ({ page }) => {
  await goTo(page, /Talk/)
  const t = tab(page)
  await t.getByRole('button', { name: 'Let Lena start' }).click()
  await expect(t.locator('.msg.buddy .bubble')).toContainText('Wie geht es dir')

  await t.getByPlaceholder(/Write to Lena/).fill('Mir geht es gut')
  await t.getByPlaceholder(/Write to Lena/).press('Enter')
  await expect(t.locator('.msg.me .fix')).toContainText('Mir geht es gut.')
  await expect(t.locator('.msg.buddy')).toHaveCount(2)

  await t.locator('.msg.buddy .sw', { hasText: 'Lena' }).first().click()
  const panel = isDesktop(page) ? t.locator('.lookup-panel') : page.locator('.modal')
  await expect(panel).toContainText('Lena')
  await expect(panel.getByRole('button', { name: /Add to my deck|Open in the Deck/ })).toBeVisible()
  await panel.getByRole('button', { name: 'Close' }).click()
  await t.getByRole('button', { name: 'New conversation' }).click()
})

test('dark mode toggle switches the theme and remembers it', async ({ page }) => {
  const html = page.locator('html')
  const before = await html.getAttribute('data-theme')
  const after = before === 'dark' ? 'light' : 'dark'
  await page.getByRole('button', { name: /Switch to (dark|light) mode/ }).click()
  await expect(html).toHaveAttribute('data-theme', after)
  await page.reload()
  await expect(html).toHaveAttribute('data-theme', after)
})
