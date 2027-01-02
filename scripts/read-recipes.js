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
  const handle = {
    id(name) {
      assert(!recipes[name], name)
      recipes[name] = {...fields, result: {id, count: Number(count || 1)}}
      return handle
    },
    keepIngredient() { return handle },
    consumeIngredient() { return handle },
    damageIngredient() { return handle },
    replaceIngredient() { return handle },
  }
  return handle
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
  custom(data) {
    const out = data.result || data.output || (Array.isArray(data.results) && data.results[0]) || (Array.isArray(data.item_outputs) && data.item_outputs[0]) || {id: 'vyx:custom'}
    return add(typeof out === 'string' ? out : (out.id || out.item || 'vyx:custom'), data)
  },
  stonecutting(result, ingredient) { return add(result, {type: 'minecraft:stonecutting', ingredient}) },
  smelting(result, ingredient) { return add(result, {type: 'minecraft:smelting', ingredient}) },
  blasting(result, ingredient) { return add(result, {type: 'minecraft:blasting', ingredient}) },
  smoking(result, ingredient) { return add(result, {type: 'minecraft:smoking', ingredient}) },
  campfireCooking(result, ingredient) { return add(result, {type: 'minecraft:campfire_cooking', ingredient}) },
  smithing(result, template, base, addition) { return add(result, {type: 'minecraft:smithing_transform', template, base, addition}) },
  replaceInput(filter, from, to) { changes.push({filter, from, to}) },
  add(tag, items) { (tags[tag] ??= []).push(...[items].flat()) },
  removeAll(tag) { tags[tag] = [] }
}
const noop = () => {}
const ServerEvents = {recipes: fn => fn(events), tags: (kind, fn) => kind === 'item' && fn(events), tick: noop, loaded: noop, commandRegistry: noop, customCommandRegistry: noop}
const PlayerEvents = {tick: noop, loggedIn: noop, loggedOut: noop, respawned: noop, chat: noop, inventoryChanged: noop}
const EntityEvents = {death: noop, hurt: noop, spawned: noop, beforeHurt: noop}
const BlockEvents = {rightClicked: noop, broken: noop, placed: noop}
const ItemEvents = {rightClicked: noop, foodEaten: noop, crafted: noop}
const LootJS = {modifiers: noop}
const Java = {loadClass: () => null, loadClassOptional: () => null, tryLoadClass: () => null}
const global = {VYX_FEAST_EXTRA_MEALS: [], VYX_SKILLS_HOOKS: {}, VYX_WAYPOINT_SYNC: {}, VYX_ATMOSPHERE_HOOKS: {}}
for (const file of fs.readdirSync(dir).filter(f => f.endsWith('.js')).sort()) {
  const source = fs.readFileSync(path.join(dir, file), 'utf8')
  if (/ServerEvents\.(recipes|tags)\(/.test(source)) {
    vm.runInNewContext(source, {ServerEvents, PlayerEvents, EntityEvents, BlockEvents, ItemEvents, LootJS, Java, global, console: {log: noop, warn: noop, error: noop, info: noop}, Math, Object, Array, Set, Map, JSON, RegExp, Number, String, Boolean, parseInt, parseFloat, isNaN}, {filename:file})
  }
}
console.log(JSON.stringify({recipes,tags,removed,excludes,changes}))
