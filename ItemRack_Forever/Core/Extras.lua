-- Local additions to ItemRack (Forever) 1.1.4; not part of the upstream addon.
--  * sets imported from the 1.12 ItemRack (short item IDs, "47016:2584:::")
--  * mounts that are ordinary buffs
--  * the 1.12 script triggers ITEMRACK_ITEMUSED and ITEMRACK_NOTIFY
--  * tooltips after half a second
-- The only edits in upstream files are marked "Extras".
local _, ns = ...
local API = ns.API

-- Imported sets ------------------------------------------------------------------------
-- 1.12 stored item, enchant and suffix only. Such an ID can never equal a whole item link, so
-- upstream would always fall back on "same item". Here: the copy with the same enchant is taken,
-- and from then on the set holds its full ID. Without one, any copy will do, the worn one first
-- (a changed enchant doesn't stop a set), and the ID is left alone.
local function shortID(id)
  if type(id) ~= "string" or select(2, id:gsub(":", "")) >= 8 then return end
  local item, enchant = id:match("^(%d+):(%d*)")
  return item, tonumber(enchant) or 0
end

-- calls fn(id, inv, bag, slot) for what is worn (slot "first" before the others) and carried
local function eachItem(first, fn)
  if first and fn(ItemRack.GetID(first), first) then return end
  for i = 0, 19 do
    if i ~= first and fn(ItemRack.GetID(i), i) then return end
  end
  for bag = 0, 4 do
    for slot = 1, API.GetContainerNumSlots(bag) or 0 do
      if fn(ItemRack.GetID(bag, slot), nil, bag, slot) then return end
    end
  end
end

local function enchantOf(id)
  return tonumber(tostring(id):match("^%d+:(%d*)")) or 0
end

function ItemRack.ResolveImported(setname)
  local set = setname and ItemRackUser.Sets[setname]
  if not set or not set.equip then return end
  for slot, id in pairs(set.equip) do
    local item, enchant = shortID(id)
    if item then
      local match
      eachItem(slot, function(here)
        if here ~= 0 and ItemRack.SameID(here, id) and enchantOf(here) == enchant then
          match = here
          return true
        end
      end)
      if match then set.equip[slot] = match end -- (an existing key: safe while iterating)
    end
  end
end

local findItem = ItemRack.FindItem
function ItemRack.FindItem(id, lock)
  if not shortID(id) then return findItem(id, lock) end
  local locks = ItemRack.LockList
  local inv, bag, slot
  eachItem(nil, function(here, i, b, s)
    if here ~= 0 and ItemRack.SameID(here, id) and not (lock and locks[i and -2 or b][i or s]) then
      inv, bag, slot = i, b, s
      return true
    end
  end)
  if lock and (inv or bag) then locks[inv and -2 or bag][inv or slot] = 1 end
  return inv, bag, slot
end

local equipSet = ItemRack.EquipSet
function ItemRack.EquipSet(setname)
  ItemRack.ResolveImported(setname)
  return equipSet(setname)
end

-- Is an event's set on, as far as it can be? Items that aren't carried don't count, or a set with
-- a missing item would be put on by its event but never taken off again.
function ItemRack.OnExceptMissing(setname)
  local set = ItemRackUser.Sets[setname]
  if not set or not set.old or not next(set.old) then return false end
  local any
  for slot, id in pairs(set.equip) do
    local item = ItemRack.CombatQueue[slot]
    if item == nil then item = ItemRack.GetID(slot) end
    if ItemRack.SameID(id, item) then
      any = true
    else
      if id == 0 then return false end
      local inv, bag = ItemRack.FindItem(id)
      if inv or bag then return false end
    end
  end
  return any or false
end

-- Mounts -------------------------------------------------------------------------------
-- The texts the 1.12 ItemRack looked for, at the start of a mount buff's description.
local MOUNT_TEXTS = { "^Increases speed", "^Speed scales with your Riding skill%.", "^Slow and steady%.%.%." }
local isMountSpell = {}

local function mountSpell(id)
  local known = isMountSpell[id]
  if known ~= nil then return known end
  if ns.MountSpells[id] then
    known = true
  else
    if C_MountJournal and C_MountJournal.GetMountFromSpell then
      local ok, mount = pcall(C_MountJournal.GetMountFromSpell, id)
      if ok and mount then known = true end
    end
    if not known then
      local text = C_Spell and C_Spell.GetSpellDescription and C_Spell.GetSpellDescription(id)
      if type(text) ~= "string" or ItemRack.IsSecret(text) or text == "" then return false end -- not loaded yet: ask again
      known = false
      for _, pattern in ipairs(MOUNT_TEXTS) do
        if text:find(pattern) then known = true end
      end
    end
  end
  isMountSpell[id] = known
  return known
end

-- true, false, or nil when a buff can't be read
local function mountBuff()
  if not (C_UnitAuras and C_UnitAuras.GetAuraDataByIndex) then return false end
  for i = 1, 60 do
    local ok, aura = pcall(C_UnitAuras.GetAuraDataByIndex, "player", i, "HELPFUL")
    if not ok or ItemRack.IsSecret(aura) then return nil end
    if not aura then return false end
    local id = aura.spellId
    if ItemRack.IsSecret(id) then return nil end
    if id and mountSpell(id) then return true end
  end
  return false
end

local mounted = ItemRack.Mounted
local onBuffMount = false
function ItemRack.Mounted()
  local state = mounted()
  if state ~= false then
    if state then onBuffMount = false end
    return state
  end
  if ItemRack.Flag(UnitOnTaxi("player")) then return false end
  if ItemRack.InCombat() then
    -- buffs can't be read now: a buff mount keeps its last known state until combat ends
    if onBuffMount then return nil end
    return false
  end
  local buff = mountBuff()
  if buff ~= nil then onBuffMount = buff end
  return buff
end

-- 1.12 script triggers ------------------------------------------------------------------
-- ITEMRACK_ITEMUSED (name, slot): a worn item was used. ITEMRACK_NOTIFY (name): its cooldown ended.
local function fire(event, ...)
  if ItemRackUser.EnableEvents ~= "OFF" then ItemRack.ProcessingFrameOnEvent(nil, event, ...) end
end

local reflectItemUse = ItemRack.ReflectItemUse
function ItemRack.ReflectItemUse(slot)
  reflectItemUse(slot)
  local start = ItemRack.ReadCooldown(GetInventoryItemCooldown("player", slot))
  local link = GetInventoryItemLink("player", slot)
  local name = link and API.GetItemInfo(link)
  if start == 0 and name then fire("ITEMRACK_ITEMUSED", name, slot) end
end

local cooldownUpdate = ItemRack.CooldownUpdate
function ItemRack.CooldownUpdate()
  local waiting = {}
  for id, state in pairs(ItemRackUser.ItemsUsed) do
    if state >= 5 then waiting[#waiting + 1] = id end
  end
  cooldownUpdate()
  for _, id in ipairs(waiting) do
    if not ItemRackUser.ItemsUsed[id] then
      local name = API.GetItemInfo(id)
      if name then fire("ITEMRACK_NOTIFY", name) end
    end
  end
end

-- Class events of other characters: the default ones are only loaded for the class of the first
-- character that logs in. Each character adds those of its own class once.
local loadEvents = ItemRack.LoadEvents
function ItemRack.LoadEvents(...)
  loadEvents(...)
  if ItemRackUser.ClassEventsLoaded then return end
  ItemRackUser.ClassEventsLoaded = 1
  local _, class = UnitClass("player")
  for name, default in pairs(ItemRack.DefaultEvents) do
    if default.Class == class and not ItemRackEvents[name] then ItemRack.CopyDefaultEvent(name) end
  end
end

-- Tooltips after half a second -----------------------------------------------------------
local pending = 0
local showing -- inside a tooltip that already waited: those it calls show at once
function ns.DelayTooltips()
  for _, name in ipairs({ "OnTooltip", "SetTooltip", "InventoryTooltip", "MenuTooltip" }) do
    local show = ItemRack[name]
    ItemRack[name] = function(owner, ...)
      if showing then return show(owner, ...) end
      pending = pending + 1
      local mine, args, n = pending, { ... }, select("#", ...)
      C_Timer.After(.5, function()
        if mine == pending and owner:IsVisible() and ItemRack.MouseIsOver(owner) then
          showing = true
          local ok, err = pcall(show, owner, unpack(args, 1, n))
          showing = nil
          if not ok then geterrorhandler()(err) end
        end
      end)
    end
  end
  local clear = ItemRack.ClearTooltip
  function ItemRack.ClearTooltip(...)
    pending = pending + 1
    return clear(...)
  end
end

-- Key bindings: upstream saves the game's bindings at every login and logout. Without a key on
-- any set there is nothing to bind, so they are left alone. (Once the options window is built the
-- call may come from removing a key there, which has to be saved.)
local setSetBindings = ItemRack.SetSetBindings
function ItemRack.SetSetBindings()
  if ItemRackOptBindFrame then return setSetBindings() end
  for _, set in pairs(ItemRackUser.Sets) do
    if set.key then return setSetBindings() end
  end
end
