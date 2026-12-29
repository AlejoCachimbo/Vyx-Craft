// Vyx-Craft World Gamerule Defaults
// Ensures all online players in the Overworld must sleep to skip the night.

ServerEvents.loaded(event => {
  event.server.runCommandSilent('gamerule playersSleepingPercentage 100');
});
