"""Loads the whole addon with the converted settings in a mocked client with a worn/bags/cursor model.
Equipping in combat is a failure, unknown widget methods are errors, auras are secret in combat."""
import sys,re,pathlib
import lupa.lua51 as lupa
T=pathlib.Path(__file__).resolve().parent
A=T.parent/"ItemRack_Forever"
NAMES={k:set(v.split()) for k,v in re.findall(r"^\[(\w+)\]\n(.*?)(?=^\[|\Z)",(T/"client_names.txt").read_text(encoding="utf-8"),re.M|re.S)}
methods,api=NAMES["methods"],NAMES["functions"]
methods|={"SetBackdrop","SetBackdropColor","SetBackdropBorderColor"}
MOCK=r'''
log={} chat={} now=100 combat=false casting=false swaps=0 made={} undefined={} errors={}
secret=newproxy(true) getmetatable(secret).__tostring=function() return "<secret>" end
function issecretvalue(v) return v==secret end
local W={} local mt={__index=function(t,k)
  if W[k] then return W[k] end
  if METHODS[k] then return function() end end
  if type(k)=="string" and k:match("^Set%u") or type(k)=="string" and k:match("^Get%u") then missing=missing or {} missing[k]=true end
end}
local function widget(kind,name,parent) local w=setmetatable({kind=kind,name=name,parent=parent,shown=true,scripts={},ev={},attr={}},mt) made[#made+1]=w if name then _G[name]=w end return w end
function W:GetName() return self.name end function W:GetParent() return self.parent end function W:SetParent(p) self.parent=p end
function W:CreateTexture(n) return widget("Texture",n,self) end function W:CreateFontString(n) return widget("FontString",n,self) end
function W:CreateMaskTexture(n) return widget("Texture",n,self) end function W:CreateAnimationGroup(n) return widget("AG",n,self) end function W:CreateAnimation(n) return widget("A",n,self) end
function W:Show() local was=self.shown self.shown=true if not was and self.scripts.OnShow then self.scripts.OnShow(self) end end
function W:Hide() local was=self.shown self.shown=false if was and self.scripts.OnHide then self.scripts.OnHide(self) end end
function W:SetShown(v) if v then self:Show() else self:Hide() end end
function W:IsShown() return self.shown end function W:IsVisible() local f=self while f do if not f.shown then return false end f=f.parent end return true end
function W:SetScript(n,f) self.scripts[n]=f end function W:GetScript(n) return self.scripts[n] end
function W:HookScript(n,f) local o=self.scripts[n] self.scripts[n]=o and function(...) o(...) f(...) end or f end
function W:HasScript() return true end
function W:RegisterEvent(e) if e:match("^ITEMRACK_") then error("unknown event "..e) end self.ev[e]=true end
function W:RegisterUnitEvent(e) self.ev[e]=true end function W:UnregisterEvent(e) self.ev[e]=nil end function W:UnregisterAllEvents() self.ev={} end function W:IsEventRegistered(e) return self.ev[e] end
function W:SetAttribute(k,v) assert(not combat,"attribute in combat") self.attr[k]=v end function W:GetAttribute(k) return self.attr[k] end
function W:SetText(t) self.t=t end function W:GetText() return self.t or "" end function W:SetID(i) self.id=i end function W:GetID() return self.id or 0 end
function W:SetSize(w,h) self.w,self.h=w,h end function W:SetWidth(w) self.w=w end function W:SetHeight(h) self.h=h end
function W:GetWidth() return self.w or 100 end function W:GetHeight() return self.h or 20 end function W:GetSize() return self.w or 100,self.h or 20 end
for _,k in ipairs{"GetLeft","GetRight","GetTop","GetBottom","GetStringWidth","GetStringHeight","GetFrameLevel","GetNumPoints"} do W[k]=function() return 1 end end
function W:SetMinMaxValues(a,b) self.lo,self.hi=a,b end function W:GetMinMaxValues() return self.lo or 0,self.hi or 0 end
function W:SetValue(v) self.val=v if self.scripts.OnValueChanged then self.scripts.OnValueChanged(self,v) end end function W:GetValue() return self.val or 0 end
function W:GetScale() return 1 end function W:GetEffectiveScale() return 1 end function W:GetCenter() return 1,1 end
function W:GetFont() return "f",12,"" end function W:GetChecked() return self.checked end function W:SetChecked(v) self.checked=v end
function W:IsMouseOver() return self.over end function W:SetTexture(t) self.tex=t end function W:GetTexture() return self.tex end
function W:NumLines() return 0 end function W:AddLine(t) lines=lines or {} lines[#lines+1]=t end W.AddDoubleLine=W.AddLine
function W:SetBagItem() end function W:SetInventoryItem() end function W:SetHyperlink() end function W:ClearLines() end function W:SetOwner() end
for _,k in ipairs{"SetNormalTexture","SetPushedTexture","SetHighlightTexture","SetDisabledTexture","SetCheckedTexture"} do local z="_"..k W[k]=function(s,t) rawset(s,z,type(t)=="table" and t or widget("Texture",nil,s)) end W[(k:gsub("Set","Get"))]=function(s) if not rawget(s,z) then rawset(s,z,widget("Texture",nil,s)) end return rawget(s,z) end end
function W:GetRegions() end function W:GetChildren() end function W:GetFontString() self.fs=self.fs or widget("FontString",nil,self) return self.fs end
function W:GetThumbTexture() self.th=self.th or widget("Texture",nil,self) return self.th end
function CreateFrame(kind,name,parent) local w=widget(kind,name,parent) if kind=="CheckButton" or kind=="Button" then w.icon=nil end return w end
UIParent=widget("Frame","UIParent") Minimap=widget("Frame","Minimap") WorldFrame=widget("Frame","WorldFrame") GameTooltip=widget("GameTooltip","GameTooltip") UIErrorsFrame=widget("Frame","UIErrorsFrame")
PaperDollFrame=widget("Frame","PaperDollFrame") DEFAULT_CHAT_FRAME={AddMessage=function(_,m) chat[#chat+1]=m end}
for _,n in ipairs{"Head","Neck","Shoulder","Shirt","Chest","Waist","Legs","Feet","Wrist","Hands","Finger0","Finger1","Trinket0","Trinket1","Back","MainHand","SecondaryHand","Ranged","Tabard"} do widget("Button","Character"..n.."Slot",PaperDollFrame) end
function hooksecurefunc(t,k,f) if type(t)=="string" then t,k,f=_G,t,k end local o=t[k] assert(o,"hook of nothing: "..tostring(k)) t[k]=function(...) local r={o(...)} f(...) return unpack(r) end end
timers={} C_Timer={After=function(s,f) timers[#timers+1]={now+s,f} end,NewTimer=function(s,f) local t={now+s,f} timers[#timers+1]=t return {Cancel=function() t[2]=function() end end} end}
function GameTooltip_SetDefaultAnchor() end function securecallfunction(f,...) return f(...) end function geterrorhandler() return function(e) errors[#errors+1]=e end end
strmatch,strfind,strsub,strlen,strlower,strupper,strrep,format,gsub,tinsert,tremove=string.match,string.find,string.sub,string.len,string.lower,string.upper,string.rep,string.format,string.gsub,table.insert,table.remove
function wipe(t) for k in pairs(t) do t[k]=nil end return t end table.wipe=wipe
function strsplit(d,s) local r={} for p in (s..d):gmatch("(.-)"..d) do r[#r+1]=p end return unpack(r) end
function tContains(t,v) for _,x in ipairs(t) do if x==v then return true end end end
function strtrim(s) return (s:gsub("^%s+",""):gsub("%s+$","")) end
function CopyTable(t) local r={} for k,v in pairs(t) do r[k]=type(v)=="table" and CopyTable(v) or v end return r end
function GetTime() return now end function GetBuildInfo() return "1.60.1","1","",16001 end function GetLocale() return "enUS" end function GetRealmName() return "R" end
function UnitName() return "Dorn","Surname" end function UnitClass() return "Paladin","PALADIN",2 end function UnitLevel() return 60 end
function InCombatLockdown() return combat end function UnitAffectingCombat() return combat end function UnitIsDeadOrGhost() return false end function UnitIsFeignDeath() return false end
function UnitCastingInfo() return casting end function UnitChannelInfo() end function CastingInfo() return casting end function ChannelInfo() end
mounted=false buffs={} function IsMounted() return mounted end function UnitOnTaxi() return false end
C_UnitAuras={GetAuraDataByIndex=function(u,i) if combat then return secret end return buffs[i] end}
AuraUtil={FindAuraByName=function(n) if combat then return secret end for _,b in ipairs(buffs) do if b.name==n then return n end end end}
C_Spell={GetSpellName=function(id) return "spell"..id end,GetSpellDescription=function(id) return DESC and DESC[id] or "something" end}
C_MountJournal={GetMountFromSpell=function(id) return id==777001 and 5 or nil end}
function IsInInstance() return false,"none" end function GetNumShapeshiftForms() return 0 end function GetShapeshiftForm() return 0 end function GetShapeshiftFormInfo() end
zone="Elwynn Forest" function GetRealZoneText() return zone end function GetSubZoneText() return "" end C_Map={GetAreaInfo=function() end}
function IsInGuild() return true end function IsInGroup() return false end function IsInRaid() return false end
sent=0 C_ChatInfo={SendAddonMessage=function() sent=sent+1 end,RegisterAddonMessagePrefix=function() end}
function IsShiftKeyDown() return false end IsAltKeyDown=IsShiftKeyDown IsControlKeyDown=IsShiftKeyDown
function SpellIsTargeting() return false end function GetCurrentBindingSet() return 1 end saves=0 function SaveBindings() saves=saves+1 end function SetBindingClick() end function GetBindingKey() end function GetBindingText(k) return k end
function PlaySound() end function GetInventorySlotInfo(n) return 1,"tex"..n end function GetInventoryItemTexture(u,s) return worn[s] and "t" end function GetCursorPosition() return 0,0 end
function IsEquippedAction() end function UseAction() end function GetActionInfo() end function IsSwimming() end function CanDualWield() return false end
invcd={} function GetInventoryItemCooldown(u,s) return invcd[s] or 0,30,1 end function UseInventoryItem() end
Enum={BagIndex={}} INVSLOT_AMMO=0 INVSLOT_RANGED=18 WOW_PROJECT_ID=20 WOW_PROJECT_CLASSIC=2 CUSTOM="Custom" UISpecialFrames={} SlashCmdList={} RAID_CLASS_COLORS={}
C_AddOns={GetAddOnMetadata=function() return "1.1.4" end,IsAddOnLoaded=function() return false end}
C_SpecializationInfo={GetActiveSpecGroup=function() return 1 end,GetNumSpecGroups=function() return 2 end}
C_CVar={GetCVar=function() return "0" end} function GetCVar() return "0" end
-- items ------------------------------------------------------------------------------
worn={} bags={} cursor=nil locked={}
SIZE={[0]=16,16,16,16,16}
for b=0,4 do bags[b]={} end
function link(id,ench,uid) return "|cffa335ee|Hitem:"..id..":"..(ench>0 and ench or "").."::::::"..(uid or "")..":60:0::::|h[Item "..id.."]|h|r" end
function GetInventoryItemLink(u,s) if s>=30 then return "|Hitem:4500::::::::60:0::::|h[Bag]|h" end return worn[s] end
function GetInventoryItemID(u,s) return worn[s] and tonumber(worn[s]:match("item:(%d+)")) end
function IsInventoryItemLocked(s) return cursor and cursor.t==worn and cursor.k==s or locked["w"..s] or false end
EQUIP={}
C_Item={GetItemInfo=function(l) local id=tonumber(tostring(l):match("item:(%d+)") or l) if not id then return end return "Item "..id,link(id,0),4,60,60,"Armor","Misc",1,EQUIP[id] or "INVTYPE_TRINKET","t" end,
 GetItemCount=function(id) id=tonumber(id) local n=0 for _,l in pairs(worn) do if l:find("item:"..id..":") then n=n+1 end end for b=0,4 do for _,l in pairs(bags[b]) do if l:find("item:"..id..":") then n=n+1 end end end return n end,
 IsEquippableItem=function() return true end,GetItemFamily=function() return 0 end,GetItemCooldown=function(id) return itemcd or 0,30,1 end,GetItemSpell=function() end,UseItemByName=function() end,GetItemQualityColor=function() return 1,1,1,"ffffffff" end}
C_Container={GetContainerNumSlots=function(b) return SIZE[b] or 0 end,GetContainerItemLink=function(b,s) return bags[b] and bags[b][s] end,
 GetContainerItemInfo=function(b,s) if bags[b] and bags[b][s] then return {iconFileID=1,stackCount=1,isLocked=(cursor and cursor.t==bags[b] and cursor.k==s) or locked[b..":"..s] or false,hyperlink=bags[b][s]} end end,
 GetContainerItemCooldown=function() return 0,0,1 end,GetItemCooldown=function() return itemcd or 0,30,1 end,ContainerIDToInventoryID=function(b) return 30+b end}
function CursorHasItem() return cursor~=nil end function GetCursorInfo() return cursor and "item" end function ClearCursor() cursor=nil end
local function move(t,k,name)
  if cursor then
    if t==worn or cursor.t==worn then if combat then blocked=(blocked or 0)+1 cursor=nil return end swaps=swaps+1 end
    assert(not locked[name],"moved a locked slot") local a,b=cursor.t[cursor.k],t[k] t[k]=a cursor.t[cursor.k]=b
    locked[name]=true locked[cursor.name]=true cursor=nil unlockAt=now+.15
  elseif t[k] and not locked[name] then cursor={t=t,k=k,name=name} end
end
function PickupInventoryItem(s) move(worn,s,"w"..s) end
C_Container.PickupContainerItem=function(b,s) move(bags[b],s,b..":"..s) end
function fire(e,...) for i=1,#made do local f=made[i] if f.ev[e] and f.scripts.OnEvent then f.scripts.OnEvent(f,e,...) end end end
function run(sec) local stop=now+sec while now<stop do now=now+.05
  if unlockAt and now>=unlockAt then unlockAt=nil wipe(locked) fire("ITEM_LOCK_CHANGED",1) fire("PLAYER_EQUIPMENT_CHANGED",1) end
  local due={} for i=#timers,1,-1 do if timers[i][1]<=now then table.insert(due,1,table.remove(timers,i)) end end
  for _,t in ipairs(due) do t[2]() end
  local f=ItemRackFrame if f:IsShown() then f.scripts.OnUpdate(f,.05) end end end
function id(s) return worn[s] and tonumber(worn[s]:match("item:(%d+)")) or 0 end
function ench(s) return tonumber(worn[s]:match("item:%d+:(%d*)")) or 0 end
function addbag(l,b) for b=b or 0,4 do for s=1,SIZE[b] do if not bags[b][s] then bags[b][s]=l return end end end end
function anywhere(i,e) for b=0,4 do for _,l in pairs(bags[b]) do if l:find("item:"..i..":"..(e>0 and e or "")..":") then return true end end end end
setmetatable(_G,{__index=function(t,k) if type(k)=="string" then undefined[k]=true end end})
'''
def session(gear=None):
    L=lupa.LuaRuntime(unpack_returned_tuples=True)
    L.globals().METHODS=L.table_from({m:True for m in methods})
    L.execute(MOCK)
    L.execute((T/"saved/ItemRack_Forever.lua").read_text(encoding="utf-8"))
    saved=(L.eval("CopyTable(ItemRackSettings)"),L.eval("CopyTable(ItemRackEvents)"),L.eval("CopyTable(ItemRackUser)"))
    L.execute("ItemRackSettings,ItemRackEvents,ItemRackUser=nil,nil,nil") # the files run before saved variables load
    ns=L.table()
    for line in (A/"ItemRack_Forever.toc").read_text(encoding="utf-8").splitlines():
        line=line.strip()
        if line and not line.startswith("#"):
            f=A/line.replace("\\","/")
            chunk=L.eval("function(s,n) return assert(loadstring(s,n)) end")(f.read_text(encoding="utf-8"),"@"+line)
            chunk("ItemRack_Forever",ns)
    L.execute("ItemRackSettings,ItemRackEvents,ItemRackUser=...",*saved)
    L.execute(r'''
-- wears the tank set; a set's other items are in the bags. The mount trinket 9014 isn't owned.
local U=ItemRackUser
local own={}
local function put(slot,s) local i,e=s:match("^(%d+):(%d*)") i,e=tonumber(i),tonumber(e) or 0
  EQUIP[i]=slot==17 and "INVTYPE_SHIELD" or slot==16 and "INVTYPE_WEAPON" or slot>=13 and slot<=14 and "INVTYPE_TRINKET" or "INVTYPE_X"
  local key=i..":"..e if own[key] or i==9014 then return end own[key]=true return link(i,e,1000+i) end
for s,v in pairs(U.Sets.tank.equip) do worn[s]=put(s,v) end
worn[10]=link(3010,310,5) -- its enchant has changed since the set was saved
for n,set in pairs(U.Sets) do if n~="tank" then for s,v in pairs(set.equip) do local l=put(s,v) if l then addbag(l) end end end end
fire("PLAYER_LOGIN") fire("PLAYER_ENTERING_WORLD",true,false) run(3)
''')
    return L
ok=0
def check(L,what,cond):
    global ok
    if not L.eval(cond):
        print("FAILED:",what,"|",cond); print(list(L.eval("chat").values())[-8:]); sys.exit(1)
    errs=list(L.globals().errors.values())
    if errs: print("ERROR in",what,errs); sys.exit(1)
    ok+=1
L=session()
g=L.execute
check(L,"login leaves gear alone","swaps==0 and id(10)==3010 and id(14)==3014")
check(L,"default and converted events are both there",'ItemRackEvents.Mounted and ItemRackEvents.Plaguelands and ItemRackEvents["Low Mana"] and ItemRackEvents.Drinking')
check(L,"only Mounted is on",'next(ItemRackUser.Events.Enabled)=="Mounted" and next(ItemRackUser.Events.Enabled,"Mounted")==nil')
check(L,"no version broadcast","sent==0")
check(L,"minimap button","LibDBIcon10_ItemRack and LibDBIcon10_ItemRack:IsShown() and LibDBIcon10_ItemRack:GetParent()==Minimap")
# mounting with one item of the set not owned
g("mounted=true run(3)")
check(L,"mount puts on what is owned","id(10)==4010 and ench(10)==410 and id(13)==4013 and id(14)==3014 and id(16)==3016")
check(L,"the set now holds the full ID","select(2,ItemRackUser.Sets.mount.equip[10]:gsub(':',''))>=8 and ItemRackUser.Sets.mount.equip[14]=='9014:0:::::'")
g("mounted=false run(3)")
check(L,"dismount restores with an unowned item in the set","id(10)==3010 and ench(10)==310 and id(13)==3013 and id(14)==3014 and ItemRackUser.CurrentSet=='tank'")
g("mounted=true run(3) mounted=false run(3) told=0 for _,m in ipairs(chat) do if m:find('9014') then told=told+1 end end")
check(L,"the missing item is named once","told==1 and id(10)==3010")
# dismounted by combat: nothing moves until it ends
g("mounted=true run(3) before=swaps combat=true fire('PLAYER_REGEN_DISABLED') mounted=false run(3)")
check(L,"nothing moves in combat","swaps==before and not blocked and id(10)==4010 and next(ItemRack.CombatQueue)~=nil")
g("combat=false fire('PLAYER_REGEN_ENABLED') run(3)")
check(L,"gear is back after combat","id(10)==3010 and id(13)==3013 and next(ItemRack.CombatQueue)==nil")
# reload while mounted, combat starting mid-swap
g("mounted=true run(3) fire('PLAYER_ENTERING_WORLD',false,true) run(3) mounted=false run(3)")
check(L,"mounted reload","id(10)==3010 and id(13)==3013")
g("mounted=true run(.55) combat=true fire('PLAYER_REGEN_DISABLED') run(2) combat=false fire('PLAYER_REGEN_ENABLED') run(3) mounted=false run(3)")
check(L,"combat in the middle of a swap","not blocked and id(10)==3010 and id(13)==3013 and not cursor")
# mounts that are buffs: known spell, mount journal, description
for spell in ("57576","777001","999001"):
    g(f"DESC={{[999001]='Speed scales with your Riding skill.'}} buffs={{{{name='x',spellId=5}},{{name='m',spellId={spell}}}}} run(3)")
    check(L,"buff mount "+spell,"id(10)==4010")
    g("before=swaps combat=true fire('PLAYER_REGEN_DISABLED') buffs={} run(2)")
    check(L,"buff mount in combat: no change","swaps==before and not blocked")
    g("combat=false fire('PLAYER_REGEN_ENABLED') run(3)")
    check(L,"buff mount restore "+spell,"id(10)==3010 and id(13)==3013")
g("DESC[999002]='Increases mounted speed by 20%.' buffs={{name='aura',spellId=999002}} run(3)")
check(L,"an ordinary buff is not a mount","id(10)==3010")
g("buffs={}")
# every set, by hand
for s in ("fire","fire2","trash","mining","tank"):
    g(f"ItemRack.EquipSet('{s}') run(6)")
    check(L,"set "+s,f"ItemRack.IsSetEquipped('{s}') and ItemRackUser.CurrentSet=='{s}'")
g("ItemRack.EquipSet('fire') run(6)")
check(L,"fire takes the unenchanted copy","id(5)==5005 and ench(5)==0")
g("ItemRack.EquipSet('trash') run(6)")
check(L,"trash takes the enchanted copy","id(5)==5005 and ench(5)==205 and ench(7)==207")
# secondary: weapons in combat are queued for addon code; a cast delays a swap
g("combat=true fire('PLAYER_REGEN_DISABLED') before=swaps ItemRack.EquipSet('mining') run(2)")
check(L,"set in combat is queued","swaps==before and not blocked and ItemRack.CombatQueue[16]")
g("combat=false fire('PLAYER_REGEN_ENABLED') run(4)")
check(L,"and equipped afterwards","ItemRack.IsSetEquipped('mining')")
g("ItemRack.EquipSet('tank') run(6) casting=true fire('UNIT_SPELLCAST_START','player') mounted=true run(1) x=id(10) casting=false fire('UNIT_SPELLCAST_SUCCEEDED','player') run(3)")
check(L,"no swap while casting","x==3010 and id(10)==4010")
g("mounted=false run(3)")
check(L,"restored","id(10)==3010")
# events: all converted ones run
g(r'''for n,e in pairs(ItemRackEvents) do if e.Type=="Script" then local f,err=ItemRack.CompileScript((e.Script:gsub("Name of set","mining"))) assert(f,n..tostring(err)) end end
local function on(n,s) ItemRackUser.Events.Enabled[n]=true ItemRackUser.Events.Set[n]=ItemRackEvents[n].Type~="Script" and s or nil if ItemRackEvents[n].Script then ItemRackEvents[n].Script=ItemRackEvents[n].Script:gsub("Name of set",s) end ItemRack.RegisterEvents() end
function off(n) ItemRackUser.Events.Enabled[n]=nil ItemRackUser.Events.Set[n]=nil ItemRack.RegisterEvents() end on_=on''')
g("on_('Plaguelands','mining') zone='Stratholme' fire('ZONE_CHANGED_NEW_AREA') run(4) x=id(16) zone='Elwynn Forest' fire('ZONE_CHANGED_NEW_AREA') run(4) off('Plaguelands')")
check(L,"Plaguelands","x==6016 and id(16)==3016")
g("resting=true IsResting=function() return resting end on_('About Town','mining') fire('PLAYER_UPDATE_RESTING') run(4) x=id(16) resting=false fire('PLAYER_UPDATE_RESTING') run(4) off('About Town')")
check(L,"About Town","x==6016 and id(16)==3016")
g("mana=40 UnitPower=function() return mana end UnitPowerMax=function() return 100 end on_('Low Mana','mining') fire('UNIT_POWER_UPDATE','player','MANA') run(4) x=id(16) mana=90 fire('UNIT_POWER_UPDATE','player','MANA') run(4) mana=secret fire('UNIT_POWER_UPDATE','player','MANA') run(1) off('Low Mana')")
check(L,"Low Mana, also with secret mana","x==6016 and id(16)==3016")
g("buffs={{name='Food',spellId=433}} on_('Eating','mining') run(1) fire('UNIT_AURA','player') run(4) x=id(16) buffs={} fire('UNIT_AURA','player') run(4) off('Eating')")
check(L,"Eating","x==6016 and id(16)==3016")
g("on_('Brainwashing 2','mining') fire('ACTIVE_TALENT_GROUP_CHANGED',1,2) run(3) x=id(16) fire('ACTIVE_TALENT_GROUP_CHANGED',2,1) run(3) off('Brainwashing 2')")
check(L,"Brainwashing","x==3016 and id(16)==6016")
g("ItemRack.EquipSet('tank') run(6) C_Item.GetItemInfo=C_Item.GetItemInfo oldname='Item 3014' for _,n in ipairs{'Insignia Used','Insignia'} do ItemRackEvents[n].Script=ItemRackEvents[n].Script:gsub('Insignia of the Alliance',oldname) end on_('Insignia Used','mining') UseInventoryItem(14) run(4) x=id(16) off('Insignia Used')")
check(L,"Insignia Used","x==6016")
g("ItemRack.EquipSet('tank') run(6) on_('Insignia','mining') UseInventoryItem(14) itemcd=now-1 run(8) y=id(16) itemcd=0 run(6) off('Insignia')")
check(L,"Insignia ready","y==3016 and id(16)==6016")
g("ItemRack.EquipSet('tank') run(6)")
g("fire('PLAYER_LOGOUT') run(20)")
check(L,"bindings untouched without set keys","saves==0")
g("ItemRackUser.Sets.mining.key='F9' ItemRack.SetSetBindings()")
check(L,"a set key swaps weapons in combat by secure macro","saves==1 and ItemRackDornSurnameRmining.attr.macrotext:find('/equipslot 16 item:6016',1,true)")
# windows and tooltips
g("ItemRack.ToggleOptions() run(1) for i=1,4 do ItemRack.ToggleOptions(true,i) run(.2) end ItemRack.MinimapOnClick(LibDBIcon10_ItemRack,'LeftButton') run(.2)")
check(L,"options and set menu open","#ItemRack.Menu==6 and ItemRackOptFrame")
g("ItemRackUser.Sets.mining.key=nil saves=0 ItemRack.SetSetBindings()")
check(L,"removing the last key is saved","saves==1")
g("lines={} ItemRackMenu1.over=true ItemRackMenuFrame.over=true ItemRackMenu1.scripts.OnEnter(ItemRackMenu1) run(.3) x=#lines run(.4)")
check(L,"tooltip waits half a second","x==0 and #lines>1")
print(ok,"checks passed; set moves:",L.eval("swaps"))
und=sorted(L.globals().undefined.keys())
text="\n".join(p.read_text(encoding="utf-8") for p in A.rglob("*.lua"))
print("read but not in the mock, and not in the client docs:",[u for u in und if u not in api and not u.startswith(("ItemRack","IR_","BINDING"))])
print("widget methods not in the client docs:",sorted((L.globals().missing or L.table()).keys()))
