const { test } = require('node:test')
const assert = require('node:assert/strict')
const { createHash, webcrypto } = require('node:crypto')
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const vm = require('node:vm')

const source = readFileSync(join(__dirname, '../docs/packs.js'), 'utf8')
const root = 'https://likeastaraugust-bit.github.io/ielts-daily/'
const base = root + 'packs/'
const date = offset => new Date(Date.UTC(2026, 11, 31 + offset)).toISOString().slice(0, 10)
const pack = i => ({
  schema: 1, date: date(i), topic: 'Lesson ' + i,
  articles: [1, 2, 3], questions: Array(40).fill({}), listening: Array(4).fill({}),
  speaking: { p1: Array(8).fill('Question?') }, writing: { rows: [[1]] },
  units: [0, 1, 2, 3, 4], context: []
})

// Keep the simulated phone's Cache Storage alive across entirely new page contexts.
function phone() {
  const files = new Map(), requests = [], published = new Map()
  const storage = {
    keys: async () => Array.from(files.keys(), url => new Request(url)),
    match: async key => files.get(key.url || key)?.clone(),
    put: async (key, response) => files.set(key.url || key, response.clone()),
    delete: async key => files.delete(key.url || key)
  }
  function publish(i, content = pack(i)) {
    const body = JSON.stringify(content) + '\n'
    const sha256 = createHash('sha256').update(body).digest('hex')
    published.set(date(i), { body, sha256 })
  }
  for (let i = 0; i <= 15; i++) publish(i)

  const state = {
    files, requests, published, publish, online: true,
    now: Date.parse('2026-12-31T15:59:45Z')
  }
  class Clock extends Date {
    constructor(...args) { super(...(args.length ? args : [state.now])) }
    static now() { return state.now }
  }
  async function fetch(url, options) {
    const path = new URL(url)
    requests.push(path)
    if (!state.online || state.networkError) throw Error('No connection')
    if (!url.startsWith(base) || options.credentials !== 'omit') return new Response('', { status: 403 })
    if (path.pathname.endsWith('/manifest.json')) {
      const days = Array.from(published, ([date, { sha256 }]) => ({ date, sha256 }))
      return Response.json({ schema: 1, asOf: date(0), days })
    }
    const entry = published.get(path.pathname.split('/').pop().slice(0, -5))
    if (!entry || path.searchParams.get('id') !== entry.sha256.slice(0, 16)) {
      return new Response('', { status: 404 })
    }
    return new Response(entry.body)
  }
  state.open = async () => {
    const events = {}
    const window = { addEventListener: (name, fn) => { events[name] = fn } }
    const caches = { open: async () => {
      if (state.noStorage) throw Error('Cache Storage disabled')
      return storage
    } }
    vm.runInNewContext(source, {
      URL, Date: Clock, TextDecoder, Response, Request, AbortController, crypto: webcrypto,
      console, caches, fetch, setTimeout, clearTimeout, setInterval() {},
      window, document: { addEventListener() {} }, location: { href: root + 'index.html?day=1' },
      navigator: { get onLine() { return state.online } }
    })
    const client = window.StudyPacks
    await client.sync()
    return { client, events }
  }
  return state
}

test('first sync covers today and two weeks, survives offline reloads across Shanghai midnight', async () => {
  const device = phone()
  const { client } = await device.open()
  assert.equal(client.today(), '2026-12-31')
  assert.equal(client.status().error, '')
  assert.equal(client.status().count, 15)
  assert.equal(client.status().through, date(14))
  assert.equal(client.status().asOf, date(0))
  assert.equal(client.status().busy, false)
  for (let i = 0; i <= 14; i++) {
    assert.equal(client.get(date(i)).topic, 'Lesson ' + i)
    assert.ok(device.files.has(base + date(i) + '.json'))
  }
  device.requests.length = 0
  device.online = false
  device.now += 30000
  const reopened = (await device.open()).client
  assert.equal(reopened.today(), '2027-01-01')
  assert.equal(reopened.status().through, date(15)) // spare day before the next build
  assert.equal(reopened.get(reopened.today()).topic, 'Lesson 1')
  device.now += 13 * 86400000
  const last = (await device.open()).client
  assert.equal(last.today(), date(14))
  assert.equal(last.get(last.today()).questions.length, 40)
  assert.equal(last.status().count, 2)
  assert.equal(last.saved(date(16)), false)
  assert.equal(device.requests.length, 0)
})

test('a missing date, a hash mismatch and an incomplete pack leave gaps until reconnect', async () => {
  const device = phone()
  device.published.delete(date(3))
  device.published.get(date(4)).body = JSON.stringify({ ...pack(4), topic: 'Bad copy' })
  device.publish(5, { ...pack(5), questions: [] })
  device.publish(6, pack(7))
  const { client, events } = await device.open()
  assert.equal(client.status().through, date(2))
  assert.equal(client.status().count, 11)
  assert.ok(client.status().error)
  for (let i = 3; i <= 6; i++) {
    assert.equal(client.get(date(i)), undefined)
    assert.equal(client.saved(date(i)), false)
    device.publish(i)
  }
  device.requests.length = 0
  events.online()
  assert.ok(client.status().busy)
  await Promise.all([client.sync(true), client.sync(true)])
  assert.equal(client.status().through, date(14))
  assert.equal(client.status().count, 15)
  assert.equal(client.status().error, '')
  assert.equal(device.requests.length, 5) // one calendar and only the four missing lessons
  assert.equal(client.get(date(4)).topic, 'Lesson 4')
})

test('offline startup discards expired dates and ignores damaged JSON, online sync repairs it', async () => {
  const device = phone()
  const path = i => base + date(i) + '.json'
  for (const i of [-31, -30, 0]) device.files.set(path(i), Response.json(pack(i)))
  device.files.set(path(1), new Response('{"unfinished":'))
  device.online = false
  const { client } = await device.open()
  assert.equal(device.files.has(path(-31)), false)
  assert.equal(client.get(date(-30)).date, date(-30))
  assert.equal(client.status().through, date(0))
  assert.equal(client.saved(date(1)), false)
  device.online = true
  await client.sync(true)
  assert.equal((await device.files.get(path(1)).clone().json()).date, date(1))
  device.networkError = true
  await client.sync(true)
  assert.ok(client.status().error)
  assert.equal(client.status().through, date(14))
})

test('a browser without storage can study online but never claims offline coverage', async () => {
  const device = phone()
  device.noStorage = true
  const { client } = await device.open()
  assert.equal(client.get(date(0)).date, date(0))
  assert.equal(client.status().storage, false)
  assert.ok(client.status().error)
  assert.equal(client.status().count, 0)
  assert.equal(client.status().through, '')
})
