const { test } = require('node:test')
const assert = require('node:assert/strict')
const { readFileSync } = require('node:fs')
const { join } = require('node:path')
const vm = require('node:vm')

const root = 'https://likeastaraugust-bit.github.io/ielts-daily/'
const file = name => readFileSync(join(__dirname, '../docs', name))

function worker() {
  const events = {}, files = new Map(), deleted = []
  const keys = new Set([
    'ielts-daily:' + root + ':v2-speaking',
    'study-calendar-v1:' + root + 'packs/',
    'ielts-daily:https://likeastaraugust-bit.github.io/other/:v1',
    'other-app'
  ])
  const cache = {
    async addAll(requests) {
      for (const request of requests) {
        assert.ok(request.url.startsWith(root))
        assert.equal(request.cache, 'reload')
        files.set(request.url, new Response(file(request.url.slice(root.length))))
      }
    },
    match: async url => files.get(url)?.clone(),
    put: async (url, response) => files.set(url, response.clone())
  }
  const caches = {
    async open(name) { keys.add(name); return cache },
    keys: async () => [...keys],
    async delete(name) { deleted.push(name); return keys.delete(name) }
  }
  const self = {
    location: { href: root + 'sw.js' },
    addEventListener(name, fn) { events[name] = fn },
    skipWaiting: async () => {},
    clients: { claim: async () => {} }
  }
  vm.runInNewContext(file('sw.js').toString(), {
    self, Request, URL, caches, fetch: async () => { throw Error('Offline') }
  })
  function invoke(name, event = {}) {
    let pending
    events[name]({ ...event, waitUntil(promise) { pending = promise } })
    return pending
  }
  function request(url, method = 'GET') {
    let response
    events.fetch({ request: new Request(url, { method }), respondWith(promise) { response = promise } })
    return response
  }
  async function ready() {
    let result
    await invoke('message', {
      data: 'check-offline',
      ports: [{ postMessage(message) { result = message.ready } }]
    })
    return result
  }
  return { invoke, request, ready, deleted, files }
}

test('the installed app opens offline, including daily exercise code, styles and speaking', async () => {
  const sw = worker()
  assert.equal(await sw.ready(), false)
  await sw.invoke('install')
  await sw.invoke('activate')
  assert.equal(await sw.ready(), true)
  assert.deepEqual(sw.deleted, ['ielts-daily:' + root + ':v2-speaking'])
  for (const route of ['', '#vocabulary', '?day=1', 'index.html?day=2027-01-01#reading']) {
    const response = await sw.request(root + route)
    assert.equal(await response.text(), file('index.html').toString())
  }
  for (const name of [
    'speaking.html', 'packs.js', 'lessons.js', 'daily.css', 'manifest.webmanifest',
    'icon-180.png', 'icon-192.png', 'icon-512.png'
  ]) {
    const response = await sw.request(root + name + '?version=1')
    assert.ok(response?.ok, name + ' missing from the offline cache')
    assert.deepEqual(Buffer.from(await response.arrayBuffer()), file(name))
  }
  sw.files.delete(root + 'lessons.js')
  assert.equal(await sw.ready(), false, 'a partial shell cannot guarantee offline study')
})

test('the shell never intercepts sync, other sites, external media or non-GET requests', () => {
  const sw = worker()
  for (const url of [
    root + 'packs/manifest.json?t=1',
    root + 'packs/2027-01-01.json?id=edition',
    'https://likeastaraugust-bit.github.io/other/',
    'https://ielts.org/example.mp3'
  ]) assert.equal(sw.request(url), undefined)
  assert.equal(sw.request(root + 'index.html', 'POST'), undefined)
})
