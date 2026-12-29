-- made up for the test. Items are "id:enchant:::::"; the same item with another enchant is another copy of it.
ItemRackSettings = { ShowMinimap = "ON", ShowTooltips = "ON", AllowEmpty = "ON", Notify = "OFF", NotifyThirty = "OFF", HideTradables = "OFF", AllowHidden = "OFF", MenuOnShift = "OFF",
	MenuOnRight = "OFF", CooldownCount = "OFF", TooltipFollow = "OFF", TinyTooltips = "OFF", LargeNumbers = "OFF", ShowHotKeys = "OFF", noVersionCheck = true }
local function set(icon, items)
	local equip = {}
	for slot, item in pairs(items) do equip[slot] = item .. ":::::" end
	return { icon = "Interface\\Icons\\" .. icon, equip = equip }
end
ItemRackUser = { MainScale = 1, Locked = "OFF", CurrentSet = "tank", Buttons = {}, Events = { Enabled = { Mounted = true }, Set = { Mounted = "mount" } }, Sets = {
	tank = set("INV_Shield_06", { "3001:201", "3002:202", "3003:203", "3004:0", "3005:204", "3006:0", "5007:206", "3008:0", "3009:209", "3010:0", "3011:211", "3012:212", "3013:0", "3014:0", "3015:0",
		"3016:216", "3017:217", "3018:0" }),
	fire = set("Spell_Fire_Fire", { "5001:0", "5002:0", "5003:0", "3004:0", "5005:0", "5006:0", "5007:0", "5008:0", "5009:209", "5010:0", "5011:0", "5012:0", "5013:0", "3014:0", "5015:0",
		"3016:216", "5017:0", "3018:0" }),
	fire2 = set("Spell_Fire_Fire", { "3001:201", "3002:202", "3003:203", "3004:0", "3005:204", "3006:0", "7007:207", "3008:0", "7009:209", "7010:0", "3011:211", "7012:212", "5013:0", "7014:0", "7015:0",
		"3016:216", "5017:217", "7018:0" }),
	trash = set("INV_Sword_27", { "8001:0", "8002:202", "5003:0", "3004:0", "5005:205", "5006:0", "5007:207", "8008:208", "5009:209", "5010:210", "8011:0", "3012:212", "5013:0", "3013:0", "8015:0",
		"3016:216", "3017:217", "3018:0" }),
	mount = set("Ability_Mount_RidingHorse", { [10] = "4010:410", [13] = "4013:0", [14] = "9014:0" }), -- 9014 isn't owned
	mining = set("Trade_Mining", { [10] = "6010:406", [16] = "6016:406" }),
} }
local function script(trigger, text) return { Type = "Script", Trigger = trigger, Script = 'local set = "Name of set"\n' .. text } end
ItemRackEvents = {
	Eating = { Type = "Buff", Buff = "Food", Unequip = 1 },
	Plaguelands = { Type = "Zone", Unequip = 1, Zones = { ["Western Plaguelands"] = 1, ["Eastern Plaguelands"] = 1, Stratholme = 1, Scholomance = 1 } },
	["Mount (not ZG/AQ)"] = { Type = "Buff", Anymount = 1, NotInPVE = 1, Unequip = 1 },
	["Brainwashing 1"] = script("ACTIVE_TALENT_GROUP_CHANGED", "if arg1 == 1 then EquipSet(set) end"),
	["Brainwashing 2"] = script("ACTIVE_TALENT_GROUP_CHANGED", "if arg1 == 2 then EquipSet(set) end"),
	["Insignia Used"] = script("ITEMRACK_ITEMUSED", 'if arg1 == "Insignia of the Alliance" then EquipSet(set) end'),
	Insignia = script("ITEMRACK_NOTIFY", 'if arg1 == "Insignia of the Alliance" then EquipSet(set) end'),
	["About Town"] = script("PLAYER_UPDATE_RESTING", "if IsResting() and not IR_TOWN then EquipSet(set) IR_TOWN = 1 elseif not IsResting() and IR_TOWN then UnequipSet(set) IR_TOWN = nil end"),
	["Low Mana"] = script("UNIT_POWER_UPDATE", [[
if arg1 ~= "player" then return end
local mana, max = ItemRack.Num(UnitPower("player", 0)), ItemRack.Num(UnitPowerMax("player", 0))
if not mana or not max or max == 0 then return end
if mana / max < .5 and not IR_OOM then EquipSet(set) IR_OOM = 1 elseif IR_OOM and mana / max > .75 then UnequipSet(set) IR_OOM = nil end]]),
}
