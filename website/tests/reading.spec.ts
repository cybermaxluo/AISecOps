import { test, expect } from '@playwright/test'
import { readFileSync } from 'node:fs'

const book = JSON.parse(readFileSync(new URL('../.vitepress/book.json', import.meta.url), 'utf8'))
const route = (path: string) => path.replace(/^\//, '')

for (const part of book.parts) {
  for (const chapter of part.chapters) {
    test(`第 ${chapter.number} 章全部页面可读`, async ({ page }) => {
      const errors: string[] = []
      page.on('pageerror', error => errors.push(error.message))
      for (const section of chapter.sections) {
        const response = await page.goto(route(section.link))
        expect(response?.status(), section.link).toBe(200)
        await expect(page.locator('.vp-doc h1')).toHaveCount(1)
        await expect(page.locator('.vp-doc h1')).toBeVisible()
        expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), section.link).toBe(true)
      }
      expect(errors).toEqual([])
    })
  }
}

test('所有部分导读和查阅页面可读', async ({ page }) => {
  for (const entry of book.pages.filter(entry => ['part', 'reference'].includes(entry.kind))) {
    expect((await page.goto(route(entry.route)))?.status()).toBe(200)
    await expect(page.locator('.vp-doc h1')).toHaveCount(1)
  }
})

test('首页、全书目录和上下节连贯', async ({ page }) => {
  await page.goto('./')
  await page.getByRole('link', { name: '开始阅读', exact: true }).click()
  await expect(page).toHaveURL(/read\/ch01\/$/)
  await page.locator('.pager-link.next').click()
  await expect(page).toHaveURL(/read\/ch01\/1-0(?:\.html)?$/)
  await page.goto('contents.html')
  await expect(page.locator('.chapter-row')).toHaveCount(19)
  await expect(page.locator('.part-intro')).toHaveCount(7)
  await expect(page.locator('.chapter-sections a')).toHaveCount(191)
  await page.locator('.chapter-sections summary').first().click()
  await page.locator('.chapter-sections a').first().click()
  await expect(page).toHaveURL(/read\/ch01\/1-0(?:\.html)?$/)
  await page.goto('contents.html')
  await page.locator('.chapter-row').last().click()
  await expect(page.locator('.vp-doc h1')).toContainText('领导力')
})

test('中文全文搜索能定位到正文', async ({ page }) => {
  await page.goto('./')
  await page.getByRole('button', { name: '搜索书中内容' }).click()
  await page.getByRole('searchbox').fill('自主等级')
  const result = page.locator('.VPLocalSearchBox a[href*="/read/ch17/17-1"]').first()
  await expect(result).toBeVisible()
  await result.click()
  await expect(page).toHaveURL(/read\/ch17\/17-1/)
  await expect(page.locator('.vp-doc h1')).toContainText('自主等级')
})

test('按节号搜索优先到对应正文，技术版本查询仍指向技术内容', async ({ page }) => {
  await page.goto('./')
  await page.getByRole('button', { name: '搜索书中内容' }).click()
  for (const [query, path] of [['1.1', '/read/ch01/1-1.html'], ['17.1', '/read/ch17/17-1.html'], ['2.3', '/read/ch02/2-3.html'], ['TLS 1.3', '/read/ch08/8-4.html']]) {
    await page.getByRole('searchbox').fill(query)
    const result = page.locator('.VPLocalSearchBox a').first()
    await expect(result).toHaveAttribute('href', new RegExp(path.replaceAll('.', '\\.')), { timeout: 15_000 })
  }
  await page.locator('.VPLocalSearchBox a').first().click()
  await expect(page).toHaveURL(/read\/ch08\/8-4.html#/)
  await expect(page.locator('.vp-doc h1')).toContainText('数据加密体系')
})

test('失效页面提供中文提示并能返回阅读首页', async ({ page }) => {
  await page.goto('404.html')
  await expect(page.getByRole('heading', { name: '没有找到这一页' })).toBeVisible()
  await page.getByRole('link', { name: '返回阅读首页' }).click()
  await expect(page.getByRole('heading', { level: 1 })).toContainText('安全体系')
  await page.getByRole('link', { name: '开始阅读', exact: true }).click()
  await expect(page).toHaveURL(/read\/ch01\/$/)
})

test('图示支持键盘放大、原尺寸和返回焦点', async ({ page }) => {
  await page.goto('read/ch01/1-1.html')
  const image = page.locator('.vp-doc img').first()
  await image.scrollIntoViewIfNeeded()
  await expect(image).toBeVisible()
  await expect.poll(() => image.evaluate((node: HTMLImageElement) => node.naturalWidth)).toBeGreaterThan(0)
  await image.focus()
  await page.keyboard.press('Enter')
  const dialog = page.getByRole('dialog', { name: '图示放大查看' })
  await expect(dialog).toBeVisible()
  await dialog.getByRole('button', { name: '实际大小' }).click()
  await expect(dialog.getByRole('button', { name: '适应窗口' })).toHaveAttribute('aria-pressed', 'true')
  await page.keyboard.press('Escape')
  await expect(dialog).not.toBeVisible()
  await expect(image).toBeFocused()
})

for (const path of ['read/ch01/index.html', 'read/ch02/2-3.html', 'read/ch02/2-4.html', 'read/ch11/11-5.html', 'read/ch13/13-4.html']) {
  test(`结构图正常绘制：${path}`, async ({ page }) => {
    await page.goto(path)
    const image = page.locator('.mermaid-figure img')
    await expect(image).toBeVisible({ timeout: 30_000 })
    await expect.poll(() => image.evaluate((node: HTMLImageElement) => node.naturalWidth)).toBeGreaterThan(0)
    const light = await image.getAttribute('src')
    await page.getByRole('switch', { name: '切换深色模式' }).click()
    await expect(image).not.toHaveAttribute('src', light!)
    await expect.poll(() => image.evaluate((node: HTMLImageElement) => node.naturalWidth)).toBeGreaterThan(0)
  })
}

for (const width of [1366, 320]) {
  test(`${width}px 结构图按真实尺寸放大并可滚动阅读`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 })
    await page.goto('read/ch01/index.html')
    const image = page.locator('.mermaid-figure img')
    await expect(image).toBeVisible({ timeout: 30_000 })
    const diagramWidth = await image.evaluate((node: HTMLImageElement) => {
      const svg = new DOMParser().parseFromString(decodeURIComponent(node.src.split(',')[1]), 'image/svg+xml')
      return (svg.documentElement as unknown as SVGSVGElement).viewBox.baseVal.width
    })
    await image.click()
    const dialog = page.getByRole('dialog', { name: '图示放大查看' })
    const enlarged = dialog.locator('img')
    await expect.poll(() => enlarged.evaluate((node: HTMLImageElement) => node.naturalWidth)).toBeGreaterThan(0)
    const fitWidth = await enlarged.evaluate(node => node.getBoundingClientRect().width)
    await dialog.getByRole('button', { name: '实际大小' }).click()
    await expect.poll(() => enlarged.evaluate(node => node.getBoundingClientRect().width)).toBeGreaterThan(fitWidth * 1.5)
    const actualWidth = await enlarged.evaluate(node => node.getBoundingClientRect().width)
    expect(Math.abs(actualWidth - diagramWidth)).toBeLessThan(1)
    const body = dialog.locator('.image-dialog-body')
    expect(await body.evaluate(node => {
      node.scrollLeft = node.scrollWidth
      return node.scrollLeft > 0
    })).toBe(true)
    await dialog.getByRole('button', { name: '适应窗口' }).click()
    await expect.poll(() => enlarged.evaluate(node => node.getBoundingClientRect().width)).toBeCloseTo(fitWidth, 0)
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
    await page.keyboard.press('Escape')
    await expect(dialog).not.toBeVisible()
    await expect(image).toBeFocused()
  })
}

for (const width of [320, 390]) {
  test(`${width}px 手机菜单、长表格与代码阅读`, async ({ page }) => {
    await page.setViewportSize({ width, height: 844 })
    for (const path of ['./', 'contents.html', 'authors.html', 'frameworks.html', 'read/ch17/17-2.html', 'read/ch05/5-7.html']) {
      await page.goto(path)
      await expect(page.locator('h1')).toHaveCount(1)
      expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), path).toBe(true)
    }
    await page.getByRole('button', { name: '章节目录' }).click()
    await expect(page.locator('.VPSidebar.open')).toBeVisible()
    await page.locator('.VPSidebar.open').getByRole('link', { name: '术语表', exact: true }).click()
    await expect(page.locator('.vp-doc h1')).toContainText('术语')
    await expect(page.locator('.VPSidebar.open')).toHaveCount(0)
  })
}

test('脚注可跳转且保留联合作者与原许可', async ({ page }) => {
  await page.goto('read/ch11/11-1.html')
  const footnote = page.locator('.footnote-ref a').first()
  await footnote.click()
  await expect(page).toHaveURL(/#fn1$/)
  await expect(page.locator('#fn1')).toContainText('基于行业调研汇总')
  await page.goto('authors.html')
  await expect(page.locator('.vp-doc')).toContainText('Max Luo')
  await expect(page.locator('.vp-doc')).toContainText('Caleb Pan')
  await page.goto('./')
  await expect(page.locator('footer a[href="https://creativecommons.org/licenses/by-nc-sa/4.0/"]')).toBeVisible()
})

test('模板表达式作为代码原样显示', async ({ page }) => {
  await page.goto('read/ch07/7-2.html')
  await expect(page.locator('.vp-doc p > code').filter({ hasText: ':${{ github.sha }}' })).toHaveText(':${{ github.sha }}')
})

test('链接徽章保留链接行为', async ({ page, context }) => {
  // 只验证离站导航，不依赖第三方许可站的可用性。
  await context.route('https://creativecommons.org/**', route => route.fulfill({ status: 200, body: 'License destination' }))
  await page.goto('about-book.html')
  const badges = page.locator('.vp-doc a img')
  await expect(badges).toHaveCount(2)
  for (const badge of await badges.all()) {
    await expect(badge).not.toHaveAttribute('role', 'button')
    await expect(badge).not.toHaveAttribute('tabindex', '0')
  }
  const badge = badges.first()
  await page.locator('.image-dialog').waitFor({ state: 'attached' })
  const popup = page.waitForEvent('popup')
  await badge.click()
  const license = await popup
  await expect(license).toHaveURL('https://creativecommons.org/licenses/by-nc-sa/4.0/')
  await expect(page.getByRole('dialog')).not.toBeVisible()
  await license.close()
})
