import { expect, test, type Page } from '@playwright/test'

// On a phone nothing may stick out on the right: the page would slide sideways.
const TABS = [/Words/, /Levels/, /Deck/, /Cards/, /Lessons/, /Write/, /Practice/, /Talk/, /Trad/, /Songs/, /Tests/]

/** Elements wider than the screen (the innermost ones, which cause it), as "tag.class (right edge)". */
const overflowing = (page: Page) =>
  page.evaluate(() => {
    const w = document.documentElement.clientWidth
    const out: string[] = []
    for (const el of document.querySelectorAll<HTMLElement>('body *')) {
      const r = el.getBoundingClientRect()
      if (!r.width || r.right <= w + 1 || el.closest('[hidden], section:not(.on)')) continue
      // The tab bar scrolls sideways inside itself: its buttons may sit past the edge, the bar may not.
      if (el.parentElement?.closest('.nav-inner')) continue
      if ([...el.children].some((c) => c.getBoundingClientRect().right > w + 1)) continue
      out.push(`${el.tagName.toLowerCase()}.${el.className} "${(el.textContent ?? '').slice(0, 30)}" → ${r.right}`)
    }
    return { scroll: document.documentElement.scrollWidth - w, out: out.slice(0, 10) }
  })

for (const width of [412, 375, 360, 320]) {
  test(`nothing sticks out sideways at ${width}px`, async ({ page }, info) => {
    test.skip(info.project.name !== 'mobile', 'phones only')
    await page.setViewportSize({ width, height: 800 })
    // As when signed in with Google: the header then also has the profile picture and sign-out buttons
    await page.route('**/api/auth/config', (r) => r.fulfill({ json: { googleClientId: 'test', authRequired: true } }))
    await page.goto('/')
    await expect(page.locator('header .profile-btn.has-user')).toBeVisible()
    await expect(page.locator('nav')).toBeVisible()
    for (const name of TABS) {
      await page.locator('nav').getByRole('button', { name }).click()
      await page.waitForTimeout(150)
      const r = await overflowing(page)
      expect(r, `${name} at ${width}px`).toEqual({ scroll: 0, out: [] })
    }
  })
}
