// Worlds made before 0.1.8 load Geophilic above every other mod, which hides the Terralith trees and plants that
// Terraphilic merges into vanilla biomes. New worlds already load it below them. This moves it down once and saves
// the order in the world. Biomes are only read at start, so the change applies from the next start.
ServerEvents.loaded(event => {
  let server = event.server, repo = server.getPackRepository(), ids = []
  repo.getSelectedIds().forEach(id => ids.push(String(id)))
  let low = ids.indexOf('mod/geophilic'), mods = ids.indexOf('mod_data')
  if (low < 0 || mods < 0 || low < mods) return
  ids.splice(low, 1)
  ids.splice(mods, 0, 'mod/geophilic')

  let DataPackConfig = Java.loadClass('net.minecraft.world.level.DataPackConfig')
  let WorldDataConfiguration = Java.loadClass('net.minecraft.world.level.WorldDataConfiguration')
  let data = server.getWorldData()
  repo.setSelected(ids)
  data.setDataConfiguration(new WorldDataConfiguration(
    new DataPackConfig(ids, data.getDataConfiguration().dataPacks().getDisabled()), data.enabledFeatures()))
  console.info('Vyx-Craft: biome packs reordered for this world, restart once to apply')
})
