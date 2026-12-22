// Render public/icon.svg and icon-maskable.svg to the PNG sizes browsers and phones ask for: npm run icons
const { chromium } = require('@playwright/test')
const fs = require('fs')
const pub = require('path').join(__dirname, '..', 'public')
const jobs = [
  ['icon.svg', 'icon-192.png', 192, true],
  ['icon.svg', 'icon-512.png', 512, true],
  ['icon-maskable.svg', 'icon-maskable-512.png', 512, false],
  ['icon-maskable.svg', 'apple-touch-icon.png', 180, false],
]
;(async () => {
  const b = await chromium.launch()
  for (const [src, out, size, transparent] of jobs) {
    const p = await b.newPage({ viewport: { width: size, height: size } })
    const svg = fs.readFileSync(`${pub}/${src}`, 'utf8')
    await p.setContent(
      `<style>html,body{margin:0;background:transparent}svg{display:block;width:${size}px;height:${size}px}</style>${svg}`,
    )
    await p.screenshot({ path: `${pub}/${out}`, omitBackground: transparent })
    await p.close()
    console.log('wrote', out)
  }
  await b.close()
})()
