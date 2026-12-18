// Regenerate the offline wiring tables and A4 worksheet from hardware/index.html.
const { chromium } = require(process.env.PLAYWRIGHT_PACKAGE || 'playwright')
const fs = require('node:fs')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const assert = require('node:assert/strict')
const root = path.resolve(__dirname, '..')
const html = path.join(root, 'hardware/index.html')
const pdf = path.join(root, 'output/pdf/SX150C-硬件与接线.pdf')

async function build() {
  const browser = await chromium.launch({ channel: process.env.BROWSER_CHANNEL || 'msedge', headless: true })
  try {
    const page = await browser.newPage({ offline: true })
    await page.goto(pathToFileURL(html).href)
    await page.evaluate(async () => {
      await document.fonts.ready
      await Promise.all(Array.from(document.images, i => i.decode()))
    })
    const table = id => page.locator('#' + id + ' tr').evaluateAll(rows => rows.map(tr => {
      const values = [...tr.cells].map(cell => cell.textContent.trim())
      if (tr.closest('#parts')) values.push(tr.querySelector('th') ? '参考链接' : tr.querySelector('a')?.href || '')
      return values
    }))
    const wires = await table('nets')
    const parts = await table('parts')
    const nets = ['P1','P2','P3','P4','C1','C2','C3','C4','S1','S2','S3','S4']
    assert.deepEqual(wires.slice(1).map(row => row[0]), nets)
    const svg = fs.readFileSync(path.join(root, 'hardware/wiring.svg'), 'utf8')
    for (const id of nets) {
      assert.equal(svg.split('id="' + id + '"').length, 2)
      assert.equal(svg.split('>' + id + '</text>').length, 2)
    }
    // ISO7721 D / DWV, top view. Each pin appears once on the correct side.
    const pins = ['VCC1','OUTA','INB','GND1','GND2','OUTB','INA','VCC2']
    for (const [i, name] of pins.entries()) {
      const wire = wires.find(row => row[0] === (i < 4 ? 'C' + (i + 1) : 'S' + (8 - i)))
      const terminal = 'U4 ' + name + ' · ' + (i + 1) + ' 脚'
      assert.equal(wire[name.startsWith('OUT') ? 1 : 2], terminal)
      assert.ok(svg.includes('>' + (i < 4 ? (i + 1) + ' ' + name : name + ' ' + (i + 1)) + '</text>'))
    }
    const mounting = (await table('mount')).slice(1)
    for (const [id, length, diameter, quantity] of [['H1',8,2.5,4], ['H2',10,3,4]]) {
      const item = parts.find(row => row[0] === id)
      assert.ok(item[1].includes('M' + diameter + ' × ' + length))
      assert.equal(item[2], quantity + ' 颗')
      let total = 0
      for (const [, key, wall, clearance, tapped, reach, remaining] of mounting) {
        if (!key.startsWith(id)) continue
        total += Number(key.split(' × ')[1])
        const [pilot, depth] = tapped.slice(1).split(' × ').map(Number)
        assert.ok(pilot < diameter && diameter < Number(clearance.slice(1)))
        assert.ok(Math.abs(length - Number(wall) - Number(reach)) < 1e-6)
        assert.ok(Math.abs(depth - Number(reach) - Number(remaining)) < 1e-6 && Number(remaining) > 0)
      }
      assert.equal(total, quantity)
    }
    for (const width of [360,390,1120]) {
      await page.setViewportSize({ width, height: 850 })
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    }
    await page.locator('#nets input').first().check()
    assert.equal(await page.locator('input:checked').count(), 1)
    await page.locator('#nets input').first().uncheck()
    await page.setViewportSize({ width: 695, height: 1023 })
    await page.emulateMedia({media: 'print'})
    // Leave web references clickable in the PDF without embedding local disk paths.
    await page.evaluate(() => document.querySelectorAll('a').forEach(a => {
      if (a.protocol === 'file:') a.removeAttribute('href')
    }))
    const heights = await page.locator('section').evaluateAll(nodes => nodes.map(n => n.offsetHeight))
    const data = await page.pdf({format: 'A4', preferCSSPageSize: true, printBackground: true})
    const count = data.toString('latin1').match(/\/Type\s*\/Page\b/g)?.length
    assert.equal(count, 4, 'Unexpected print overflow: ' + heights)
    assert.ok(!data.includes('file:///'))
    fs.mkdirSync(path.dirname(pdf), { recursive: true })
    fs.writeFileSync(pdf, data)
    for (const [name, rows] of [['接线表', wires], ['物料表', parts]]) {
      const csv = rows.map(row => row.map(v => '"' + v.replaceAll('"','""') + '"').join(',')).join('\r\n')
      fs.writeFileSync(path.join(root,'hardware', name + '.csv'), '\ufeff' + csv + '\r\n')
    }
    console.log('A4 pages', count, 'section heights', heights, 'connections', wires.length - 1, 'BOM rows', parts.length - 1)
  } finally {
    await browser.close()
  }
}
build().catch(error => { console.error(error); process.exitCode = 1 })
