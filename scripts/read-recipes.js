// Collect this pack's static crafting calls for the offline recipe audit.
const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const path = require('node:path')
const dir = path.join(__dirname, '../kubejs/server_scripts')
const recipes = {}, tags = {}, removed = [], excludes = [], changes = []
function add(result, fields) {
  const [, count, id] = result.match(/^(?:(\d+)x )?([\w:./-]+)$/)
  assert(!['waystones:warp_stone', 'forbidden_arcanus:eternal_stella'].includes(id) || !count, result)
  return { id(name) {
    assert(!recipes[name], name)
    recipes[name] = {...fields, result: {id, count: Number(count || 1)}}
  } }
}
const events = {
  shaped(result, pattern, key) {
    assert.deepEqual([...new Set(pattern.join('').replaceAll(' ', ''))].sort(), Object.keys(key).sort(), result)
    return add(result, {type: 'minecraft:crafting_shaped', pattern, key})
  },
  shapeless(result, ingredients) {
    assert(ingredients.length > 0 && ingredients.length <= 9)
    return add(result, {type: 'minecraft:crafting_shapeless', ingredients})
  },
  remove(filter, item) { if (item) excludes.push([filter, item]); else removed.push(filter) },
  custom(data) { return add((data.result || data.output).id, data) },
  stonecutting(result, ingredient) { return add(result, {type: 'minecraft:stonecutting', ingredient}) },
  replaceInput(filter, from, to) { changes.push({filter, from, to}) },
  add(tag, items) { (tags[tag] ??= []).push(...[items].flat()) },
  removeAll(tag) { tags[tag] = [] }
}
const ServerEvents = {recipes: fn => fn(events), tags: (kind, fn) => kind === 'item' && fn(events)}
for (const file of fs.readdirSync(dir).filter(f => f.endsWith('.js')).sort()) {
  const source = fs.readFileSync(path.join(dir, file), 'utf8')
  if (/ServerEvents\.(recipes|tags)\(/.test(source)) vm.runInNewContext(source, {ServerEvents}, {filename:file})
}
console.log(JSON.stringify({recipes,tags,removed,excludes,changes}))
