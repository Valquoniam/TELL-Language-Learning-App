import { expect, test, type Page } from '@playwright/test'

// Tabs stay mounted when hidden, so always look inside the visible one.
const tab = (page: Page) => page.locator('section.on')
const goTo = (page: Page, name: RegExp) => page.locator('nav').getByRole('button', { name }).click()

test.beforeEach(async ({ page }) => {
  await page.goto('/')
  await expect(page.locator('nav')).toBeVisible()
})

test('add, edit, review and delete a word', async ({ page }, info) => {
  const word = `Testwort${info.project.name}`
  const t = tab(page)

  // Add
  await t.getByPlaceholder(/Word \(e\.g\. Hund\)/).fill(word)
  await t.getByPlaceholder('English', { exact: true }).fill('test word')
  await t.getByPlaceholder(/Example sentences/).fill(`Das ist ein ${word}.`)
  await t.getByRole('button', { name: 'Save' }).click()
  const row = t.locator('.it', { hasText: word })
  await expect(row).toContainText('test word')

  // Edit
  await row.getByRole('button', { name: 'Edit' }).click()
  await t.getByPlaceholder('English', { exact: true }).fill('edited word')
  await t.getByRole('button', { name: 'Save' }).click()
  await expect(row).toContainText('edited word')

  // Review it as a flashcard
  await goTo(page, /Cards/)
  const card = tab(page).locator('.fc')
  await expect(card).toBeVisible()
  await card.click()
  await expect(card).toContainText('edited word')
  // The example sentence, translated into the app's language under it
  await expect(card.locator('.ex-tr')).toHaveText(`[fake] Das ist ein ${word}.`)
  // A word of the example not in the deck is looked up, to be added; one in the deck opens its card
  await card.locator('.sw', { hasText: 'ist' }).click()
  const modal = page.locator('.modal')
  await expect(modal.getByRole('button', { name: /Add to deck|Already in your deck/ })).toBeVisible()
  await modal.getByRole('button', { name: 'Close' }).last().click()
  await expect(modal).toHaveCount(0)
  await expect(card).toContainText('edited word')
  await card.locator('.sw', { hasText: word }).click()
  await expect(modal.locator('.deck-word')).toContainText('In your deck')
  await expect(modal.locator('.deck-word')).toContainText('edited word')
  await modal.getByRole('button', { name: 'Close' }).last().click()
  await expect(card).toContainText('edited word')
  await tab(page).getByRole('button', { name: 'I knew it' }).click()
  await expect(tab(page).getByText(/All done for now/)).toBeVisible()

  // Delete (two taps)
  await goTo(page, /Words/)
  await row.getByRole('button', { name: 'Delete' }).click()
  await row.getByRole('button', { name: 'Delete?' }).click()
  await expect(row).toHaveCount(0)
})

test('auto-fill an entry with the (fake) LLM', async ({ page }) => {
  const t = tab(page)
  await t.getByPlaceholder(/Word \(e\.g\. Hund\)/).fill('chien')
  await t.getByRole('button', { name: /Auto-fill/ }).click()
  await expect(t.getByPlaceholder('English', { exact: true })).not.toHaveValue('')
})

test('translator: French is translated, German is corrected and scored', async ({ page }) => {
  await goTo(page, /Trad/)
  const t = tab(page)
  const input = t.getByPlaceholder(/English, German/)
  const go = t.getByRole('button', { name: /Translate \/ Correct/ })

  await input.fill("Je suis très fatigué aujourd'hui.")
  await go.click()
  await expect(t.getByText(/Written/)).toBeVisible()
  await expect(t.getByText(/Spoken/)).toBeVisible()
  // A word of the translation opens its card, to add it to the deck
  await t.locator('.sw', { hasText: 'Schriftliche' }).first().click()
  const modal = page.locator('.modal')
  await expect(modal.getByText('Schriftliche').first()).toBeVisible()
  await expect(modal.getByRole('button', { name: /Add to deck/ })).toBeVisible()
  await modal.getByRole('button', { name: 'Close' }).last().click()
  await expect(modal).toHaveCount(0)

  await input.fill('Ich bin heute sehr müde.')
  await go.click()
  await expect(t.getByText(/\d+\/100/)).toBeVisible()

  // Only a capital forgotten: no mistake, the word is underlined, and a more natural version is suggested
  await input.fill('ich habe meine bewerbung gesendet')
  await go.click()
  await expect(t.getByText('No mistakes')).toBeVisible()
  await expect(t.locator('.corrected u.detail')).toHaveText('Bewerbung')
  await expect(t.getByText('What was wrong')).toHaveCount(0)
  await expect(t.locator('.mistakes.details li')).toContainText('bewerbung → Bewerbung')
  await expect(t.getByText('More natural')).toBeVisible()
})

test('practice: Enter checks, a missing full stop is only underlined, Enter again gives a new sentence', async ({
  page,
}) => {
  await goTo(page, /Practice/)
  const t = tab(page)
  await t.getByRole('button', { name: 'New sentence' }).click()
  const box = t.getByPlaceholder(/translation…/)
  await expect(box).toBeFocused()
  await box.fill('Gestern hat Marie ihre Schlüssel vergessen')
  await box.press('Enter')
  await expect(t.getByText('Correct!')).toBeVisible()
  await expect(t.locator('.details u.detail')).toHaveText('vergessen.')
  await expect(t.getByText('This session: 1 right out of 1')).toBeVisible()
  await expect(t.getByRole('button', { name: /Next sentence/ })).toBeVisible()
  await box.press('Enter')
  await expect(box).toHaveValue('')
  await expect(t.getByText('Correct!')).toHaveCount(0)
})

test('songs: pasted lyrics are translated under each line, and the translation hides again', async ({ page }, info) => {
  const title = `Luftballons ${info.project.name}`
  await goTo(page, /Songs/)
  const t = tab(page)
  await t.getByPlaceholder('Title').fill(title)
  await t.getByPlaceholder(/Paste the lyrics/).fill('Hast du etwas Zeit für mich\n\nDann singe ich ein Lied für dich')
  await t.getByRole('button', { name: 'Save song' }).click()
  const row = t.locator('.it', { hasText: title })
  await row.getByRole('button', { name: 'Open' }).click()

  await t.getByRole('button', { name: 'Translate into English' }).click()
  const lines = t.locator('.lyrics .tl')
  await expect(lines).toHaveText(['[fake] Hast du etwas Zeit für mich', '[fake] Dann singe ich ein Lied für dich'])
  await t.getByRole('button', { name: 'Hide the translation' }).click()
  await expect(lines).toHaveCount(0)

  // A typo in the lyrics: edit the song, and its translation is made again for the new lyrics
  await t.getByRole('button', { name: 'Edit' }).click()
  await expect(t.getByText('Edit the song')).toBeVisible()
  await t.getByPlaceholder(/Paste the lyrics/).fill('Hast du etwas Zeit für mich')
  await t.getByRole('button', { name: 'Save changes' }).click()
  await expect(t.getByText('Add a song')).toBeVisible()
  await row.getByRole('button', { name: 'Open' }).click()
  await t.getByRole('button', { name: 'Translate into English' }).click()
  await expect(lines).toHaveText(['[fake] Hast du etwas Zeit für mich'])

  await t.getByRole('button', { name: 'Back' }).click()
  await row.getByRole('button', { name: 'Delete' }).click()
  await row.getByRole('button', { name: 'Delete?' }).click()
  await expect(row).toHaveCount(0)
})

test('every tab opens', async ({ page }) => {
  for (const name of [/Lessons/, /Cards/, /Write/, /Practice/, /Talk/, /Trad/, /Levels/, /Songs/, /Tests/, /Words/]) {
    await goTo(page, name)
    await expect(page.locator('nav').getByRole('button', { name })).toHaveAttribute('aria-current', 'page')
    await expect(tab(page)).toBeVisible()
  }
})

test('lessons: the list shows, and a lesson opens with its parts', async ({ page }) => {
  await goTo(page, /Lessons/)
  const rows = tab(page).locator('.lesson-row')
  await expect(rows.first()).toBeVisible()
  await rows.first().click()
  await expect(tab(page).locator('.lesson-section').first()).toBeVisible()
})

test('changing the language keeps the open page', async ({ page }) => {
  await goTo(page, /Lessons/)
  await page.locator('header .ui-lang select').selectOption('fr')
  await expect(page.locator('nav').getByRole('button', { name: /Leçons/ })).toHaveAttribute('aria-current', 'page')
  await page.locator('header > select').selectOption('it')
  await expect(page.locator('nav').getByRole('button', { name: /Leçons/ })).toHaveAttribute('aria-current', 'page')
  await page.locator('header .ui-lang select').selectOption('en') // back, for the other tests
  await page.locator('header > select').selectOption('de')
})

test('feedback left from the header reaches the admin page', async ({ page }, info) => {
  const msg = `Please add Japanese (${info.project.name} ${Date.now()})`
  await page.goto('/')
  // From Settings: phones have no room for it in the header
  await page.locator('header .profile-btn').click()
  await tab(page).getByRole('button', { name: 'Leave feedback' }).click()
  await page.getByLabel('Your message…').fill(msg)
  await page.getByRole('button', { name: 'Send', exact: true }).click()
  await expect(page.getByText('Thank you! Your feedback was sent.')).toBeVisible()

  // Sign-in off: the local user is the admin
  await tab(page).getByRole('button', { name: 'Admin' }).click()
  const admin = tab(page)
  await expect(admin.getByText('Users per day')).toBeVisible()
  const item = admin.locator('.feedback-item', { hasText: msg })
  await expect(item).toBeVisible()
  await item.getByRole('button', { name: 'Done' }).click()
  await expect(item).toHaveClass(/done/)
  await item.getByRole('button', { name: 'Delete' }).click()
  await expect(item).toHaveCount(0)
})

test('lessons: the grammar tables open, and a declined possessive leads to its card with every form', async ({
  page,
}, info) => {
  await goTo(page, /Lessons/)
  const t = tab(page)
  await t.getByRole('button', { name: 'Grammar tables' }).click()
  await t.getByRole('button', { name: /Articles: der, ein, kein/ }).click()
  await expect(t.locator('.ltable').first()).toContainText('dem')
  await t.getByRole('button', { name: /All grammar tables/ }).click()
  await t.getByRole('button', { name: 'Lessons', exact: true }).click()
  await expect(t.getByText(/lessons in German/)).toBeVisible()

  // meinen (or deinen) in an example sentence: the possessive, added with all its forms
  const [form, base] = info.project.name === 'mobile' ? ['deinen', 'dein'] : ['meinen', 'mein']
  const word = `Bruderherz${info.project.name}`
  await goTo(page, /Words/)
  await t.getByPlaceholder(/Word \(e\.g\. Hund\)/).fill(word)
  await t.getByPlaceholder('English', { exact: true }).fill('dear brother')
  await t.getByPlaceholder(/Example sentences/).fill(`Ich treffe ${form} ${word}.`)
  await t.getByRole('button', { name: 'Save' }).click()
  await goTo(page, /Deck/)
  await t.locator('.deck-card', { hasText: word }).locator('.deck-head').getByText('dear brother').click() // not the speaker
  await t.locator('.sw', { hasText: form }).click()
  const modal = page.locator('.modal')
  await expect(modal.getByText(base, { exact: true }).first()).toBeVisible() // the headword, then the tappable example
  await modal.getByRole('button', { name: /Add to deck/ }).click()
  // Added: the popup turns into its card, with every form
  await expect(modal.locator('.deck-word')).toContainText('In your deck')
  await expect(modal.locator('.deck-word .cj')).toContainText(`m. ${form}`)
  await modal.getByRole('button', { name: 'Close' }).last().click()
  await t.locator('.sw', { hasText: form }).click()
  await expect(modal.locator('.deck-word .cj')).toContainText('Dativ')
  // A card taller than the screen scrolls inside the popup, Close always in sight
  const inner = modal.locator('.modal-inner')
  const box = await inner.boundingBox()
  expect(box!.y + box!.height).toBeLessThanOrEqual(page.viewportSize()!.height)
  expect(await inner.evaluate((e) => getComputedStyle(e).overflowY)).toBe('auto')
  await expect(modal.getByRole('button', { name: 'Close' }).last()).toBeInViewport()
  await modal.getByRole('button', { name: 'Close' }).last().click()

  // Clean up: the review tests expect only their own card to be due
  await goTo(page, /Words/)
  for (const w of [word, base]) {
    const row = t.locator('.it').filter({ has: page.getByText(w, { exact: true }) })
    await row.getByRole('button', { name: 'Delete' }).click()
    await row.getByRole('button', { name: 'Delete?' }).click()
    await expect(row).toHaveCount(0)
  }
})
