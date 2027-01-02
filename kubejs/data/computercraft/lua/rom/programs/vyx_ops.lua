-- Vyx-Craft Command Center Operations Console (`vyx_ops`)
-- Listens on Ender Modem channels 65001-65003 for live Vyx server telemetry:
--   65001: Dimensional Surges & Blood Moon alerts
--   65002: Active Waystone Contracts & MineColonies status
--   65003: Active Ascendant / Surge Bosses & Colony Raid alerts
--
-- Usage: vyx_ops [redstone_side]
--   Default alarm redstone output side: "back" (drives Create Industrial Alarm / Radar Defense).
--   Controls: [Q] Quit  [M] Mute/Unmute Speaker  [T] Test Alarm  [R] Redraw

local args = { ... }
local ALARM_SIDE = args[1] or "back"
local CH_SURGE   = 65001
local CH_OPS     = 65002
local CH_THREATS = 65003

local function findWirelessModem()
  local ender, wireless
  for _, name in ipairs(peripheral.getNames()) do
    if peripheral.getType(name) == "modem" then
      local m = peripheral.wrap(name)
      if m and m.isWireless and m.isWireless() then
        if name:find("ender") then
          ender = m
        else
          wireless = wireless or m
        end
      end
    end
  end
  return ender or wireless
end

local modem   = findWirelessModem()
local monitor = peripheral.find("monitor")
local radar   = peripheral.find("radar_bearing") or peripheral.find("plane_radar")
local speaker = peripheral.find("speaker")
local display = monitor or term.current()

if not modem then
  printError("Vyx Ops: Attach a Wireless or Ender Modem to receive channels 65001-65003.")
  return
end

if monitor and monitor.setTextScale then
  local mw, mh = monitor.getSize()
  if mw >= 29 then
    monitor.setTextScale(1)
  else
    monitor.setTextScale(0.5)
  end
end

modem.open(CH_SURGE)
modem.open(CH_OPS)
modem.open(CH_THREATS)

local state = {
  surge     = nil,
  ops       = nil,
  threats   = nil,
  lastRx    = 0,
  muted     = false,
  testAlarm = false,
  lastAlert = false,
}

local function fmtTime(ticks)
  local s = math.max(0, math.floor((tonumber(ticks) or 0) / 20))
  local m = math.floor(s / 60)
  return string.format("%dm%02ds", m, s % 60)
end

local function shortDim(dim)
  if type(dim) ~= "string" or dim == "" then return "?" end
  return dim:gsub("^minecraft:", ""):gsub("^.+:", "")
end

local function clampStr(s, w)
  s = tostring(s or "")
  if #s <= w then return s end
  if w <= 3 then return s:sub(1, w) end
  return s:sub(1, w - 3) .. "..."
end

local function writeAt(x, y, text, fg, bg)
  local w, h = display.getSize()
  if y < 1 or y > h then return end
  display.setCursorPos(x, y)
  if fg and display.isColor() then display.setTextColor(fg) end
  if bg and display.isColor() then display.setBackgroundColor(bg) end
  display.write(clampStr(text, math.max(0, w - x + 1)))
end

local function drawBar(x, y, width, pct, fillCol, emptyCol)
  local w, h = display.getSize()
  if y < 1 or y > h or width < 4 then return end
  pct = math.max(0, math.min(100, tonumber(pct) or 0))
  local filled = math.floor((width * pct) / 100 + 0.5)
  display.setCursorPos(x, y)
  if display.isColor() then
    display.setBackgroundColor(fillCol)
    display.write(string.rep(" ", filled))
    display.setBackgroundColor(emptyCol)
    display.write(string.rep(" ", width - filled))
    display.setBackgroundColor(colors.black)
  else
    display.write("[" .. string.rep("#", math.max(0, filled - 2)) .. string.rep("-", math.max(0, width - filled)) .. "]")
  end
end

local function isAlertActive()
  if state.testAlarm then return true end
  if state.surge and (state.surge.active or state.surge.bloodMoonDue) then return true end
  if state.threats and state.threats.bosses and #state.threats.bosses > 0 then return true end
  if state.threats and state.threats.raidAlerts and #state.threats.raidAlerts > 0 then return true end
  return false
end

local function updateAlarm()
  local active = isAlertActive()
  pcall(redstone.setOutput, ALARM_SIDE, active)
  if active and not state.lastAlert and speaker and not state.muted then
    pcall(speaker.playNote, "bell", 1.0, 12)
  end
  state.lastAlert = active
end

local function render()
  local w, h = display.getSize()
  local isCol = display.isColor()
  display.setBackgroundColor(colors.black)
  display.setTextColor(colors.white)
  display.clear()

  -- Header Bar
  local alert = isAlertActive()
  local hdrBg = isCol and (alert and colors.red or colors.blue) or colors.black
  local hdrFg = isCol and colors.white or colors.white
  display.setCursorPos(1, 1)
  if isCol then display.setBackgroundColor(hdrBg); display.setTextColor(hdrFg) end
  local title = " VYX-CRAFT OPS CONSOLE"
  local statusTag = alert and "[ALERT] " or "[NOMINAL] "
  local pad = math.max(1, w - #title - #statusTag)
  display.write(clampStr(title .. string.rep(" ", pad) .. statusTag, w))
  if isCol then display.setBackgroundColor(colors.black) end

  local y = 3

  -- Panel 1: Surge & Blood Moon
  writeAt(1, y, "-- DIMENSIONAL SURGE & MOON --", colors.yellow, colors.black)
  y = y + 1
  if state.surge then
    if state.surge.active then
      writeAt(2, y, string.format("ACTIVE: %s [%s] T%d", state.surge.name or "?", shortDim(state.surge.dim), state.surge.tier or 1), colors.red, colors.black)
      y = y + 1
      writeAt(2, y, string.format("Wave %d | Remaining: %s | Players: %d", state.surge.waveNum or 0, fmtTime(state.surge.ticksLeft), state.surge.onlinePlayers or 0), colors.orange, colors.black)
    elseif state.surge.bloodMoonDue then
      writeAt(2, y, "WARNING: BLOOD MOON RISING TONIGHT!", colors.magenta, colors.black)
      y = y + 1
      writeAt(2, y, string.format("Next Surge: %s | Online: %d", fmtTime(state.surge.nextSurgeTicks), state.surge.onlinePlayers or 0), colors.lightGray, colors.black)
    else
      writeAt(2, y, "Clear Skies - No Active Surge", colors.lime, colors.black)
      y = y + 1
      writeAt(2, y, string.format("Next Surge: %s | Online: %d", fmtTime(state.surge.nextSurgeTicks), state.surge.onlinePlayers or 0), colors.lightGray, colors.black)
    end
  else
    writeAt(2, y, "Awaiting telemetry on ch 65001...", colors.gray, colors.black)
    y = y + 1
  end

  y = y + 2

  -- Panel 2: Waystone Contracts & Colonies
  writeAt(1, y, "-- CONTRACTS & COLONIES --", colors.cyan, colors.black)
  y = y + 1
  local contracts = (state.ops and state.ops.contracts) or {}
  local colonies  = (state.ops and state.ops.colonies) or {}
  if #contracts == 0 then
    writeAt(2, y, "Contracts: None active", colors.lightGray, colors.black)
    y = y + 1
  else
    for i = 1, math.min(2, #contracts) do
      local c = contracts[i]
      local line = string.format("T%d %s (%d/%d) [%s] %s",
        c.tier or 1, c.objective or "task", c.progress or 0, c.goal or 1, shortDim(c.dim), fmtTime(c.ticksLeft))
      writeAt(2, y, line, colors.white, colors.black)
      y = y + 1
    end
  end

  local raidAlerts = (state.threats and state.threats.raidAlerts) or {}
  if #raidAlerts > 0 then
    for i = 1, math.min(2, #raidAlerts) do
      local a = raidAlerts[i]
      writeAt(2, y, string.format("COLONY %s: %s (%d,%d)", a.status or "ALERT", a.colony or "?", a.x or 0, a.z or 0), colors.red, colors.black)
      y = y + 1
    end
  else
    writeAt(2, y, string.format("Colonies Tracked: %d (All Quiet)", #colonies), colors.lime, colors.black)
    y = y + 1
  end

  y = y + 1

  -- Panel 3: Ascendants, Surge Bosses & Create Radar
  if y < h - 2 then
    writeAt(1, y, "-- THREATS & RADAR --", colors.orange, colors.black)
    y = y + 1
    local bosses = (state.threats and state.threats.bosses) or {}
    if #bosses == 0 then
      writeAt(2, y, "Active Bosses: None detected", colors.lime, colors.black)
      y = y + 1
    else
      for i = 1, math.min(2, #bosses) do
        local b = bosses[i]
        writeAt(2, y, string.format("%s [%s] %d%% (%d,%d)", b.name or "Boss", shortDim(b.dim), b.hpPct or 0, b.x or 0, b.z or 0), colors.red, colors.black)
        y = y + 1
        if y < h - 1 then
          drawBar(2, y, math.min(24, w - 4), b.hpPct or 0, colors.red, colors.gray)
          y = y + 1
        end
      end
    end

    if radar and radar.getTracks and y < h then
      local ok, tracks = pcall(radar.getTracks)
      local count = (ok and type(tracks) == "table") and #tracks or 0
      writeAt(2, y, string.format("Create Radar Contacts: %d", count), colors.yellow, colors.black)
    end
  end

  -- Footer Controls
  local age = state.lastRx > 0 and string.format("%ds ago", math.floor(os.clock() - state.lastRx)) or "waiting"
  local footer = string.format("Rx:%s | RS:%s | [Q]uit [M]ute:%s [T]est", age, ALARM_SIDE, state.muted and "ON" or "OFF")
  writeAt(1, h, footer, colors.gray, colors.black)
end

render()
local refreshTimer = os.startTimer(2)

while true do
  local ev, p1, p2, p3, p4 = os.pullEvent()
  if ev == "modem_message" then
    local ch, msg = p2, p4
    if type(msg) == "string" then
      local ok, data = pcall(textutils.unserialiseJSON, msg)
      if ok and type(data) == "table" then
        state.lastRx = os.clock()
        if ch == CH_SURGE then
          state.surge = data
        elseif ch == CH_OPS then
          state.ops = data
        elseif ch == CH_THREATS then
          state.threats = data
        end
        updateAlarm()
        render()
      end
    end
  elseif ev == "timer" and p1 == refreshTimer then
    updateAlarm()
    render()
    refreshTimer = os.startTimer(2)
  elseif ev == "key" then
    if p1 == keys.q then
      pcall(redstone.setOutput, ALARM_SIDE, false)
      display.setBackgroundColor(colors.black)
      display.setTextColor(colors.white)
      display.clear()
      display.setCursorPos(1, 1)
      break
    elseif p1 == keys.m then
      state.muted = not state.muted
      render()
    elseif p1 == keys.t then
      state.testAlarm = not state.testAlarm
      updateAlarm()
      render()
    elseif p1 == keys.r then
      render()
    end
  elseif ev == "monitor_resize" or ev == "term_resize" then
    render()
  end
end
