-- Mesen2 test-runner harness. Env: EMU_OUT (abs dir) EMU_FRAMES EMU_EVERY (shot period) EMU_SHOTS="f1,f2" (extra shots)
-- EMU_KEYS="300-310:run;900-905:i+right"  EMU_MASH="i:2000-9000:40"  EMU_SAVE="frame:/abs.mss" EMU_LOAD="frame:/abs.mss"
-- EMU_TRACE="E060,4A1F" log exec of CPU addrs (frame, regs, MPRs, return addr, zp F8-FF)  EMU_TRACEMAX=n lines
-- EMU_DUMP=1 dump cpu-visible 64K + work/cd/scd ram + vram at the end   EMU_POKE="frame:addr:hexbytes;..." (CPU address space)
local OUT = os.getenv("EMU_OUT")
local FRAMES = tonumber(os.getenv("EMU_FRAMES") or "1800")
local EVERY = tonumber(os.getenv("EMU_EVERY") or "300")
local n = 0
local keys, shots, pokes = {}, {}, {}
for lo, hi, b in (os.getenv("EMU_KEYS") or ""):gmatch("(%d+)-(%d+):([%w+]+)") do keys[#keys + 1] = { tonumber(lo), tonumber(hi), b } end
for f in (os.getenv("EMU_SHOTS") or ""):gmatch("%d+") do shots[tonumber(f)] = true end
for f, a, h in (os.getenv("EMU_POKE") or ""):gmatch("(%d+):(%x+):(%x+)") do pokes[#pokes + 1] = { tonumber(f), tonumber(a, 16), h } end
local mb, mlo, mhi, mper = (os.getenv("EMU_MASH") or ""):match("(%w+):(%d+)-(%d+):(%d+)")
local sfr, spath = (os.getenv("EMU_SAVE") or ""):match("(%d+):(.+)")
local lfr, lpath = (os.getenv("EMU_LOAD") or ""):match("(%d+):(.+)")
local function in_exec(fn)  -- savestate calls are only allowed inside an exec callback
  local ref
  ref = emu.addMemoryCallback(function() emu.removeMemoryCallback(ref, emu.callbackType.exec, 0, 0xFFFF); fn() end, emu.callbackType.exec, 0, 0xFFFF)
end
if lpath then in_exec(function() local f = assert(io.open(lpath, "rb")); emu.loadSavestate(f:read("a")); f:close(); n = tonumber(lfr) end) end
emu.addEventCallback(function()
  if spath and n == tonumber(sfr) then local p = spath; spath = nil
    in_exec(function() local f = assert(io.open(p, "wb")); f:write(emu.createSavestate()); f:close() end) end
  for _, p in ipairs(pokes) do if p[1] == n then
    for i = 0, #p[3] // 2 - 1 do emu.write(p[2] + i, tonumber(p[3]:sub(2 * i + 1, 2 * i + 2), 16), emu.memType.pceMemory) end end end
end, emu.eventType.startFrame)
emu.addEventCallback(function()
  local inp = {}
  for _, k in ipairs(keys) do if n >= k[1] and n <= k[2] then for b in k[3]:gmatch("[^+]+") do inp[b] = true end end end
  if mb and n >= tonumber(mlo) and n <= tonumber(mhi) and n % tonumber(mper) < 4 then inp[mb] = true end
  if next(inp) then emu.setInput(inp, 0) end
end, emu.eventType.inputPolled)
local tmax, tn = tonumber(os.getenv("EMU_TRACEMAX") or "4000"), 0
if os.getenv("EMU_TRACE") then
  local tf = io.open(OUT .. "/trace.txt", "w")
  local M = emu.memType.pceMemory
  for a in os.getenv("EMU_TRACE"):gmatch("%x+") do
    a = tonumber(a, 16)
    emu.addMemoryCallback(function()
      if tn >= tmax then return end; tn = tn + 1
      local s = emu.getState(); local sp = 0x2100 + s["cpu.sp"]; local st, zp, mp = {}, {}, {}
      for i = 1, 8 do st[#st + 1] = string.format("%02X", emu.read(sp + i, M)) end
      for i = 0xF8, 0xFF do zp[#zp + 1] = string.format("%02X", emu.read(0x2000 + i, M)) end
      for i = 0, 7 do mp[#mp + 1] = string.format("%02X", s["cpu.memoryManager.mpr[" .. i .. "]"] or s["memoryManager.mpr[" .. i .. "]"] or 0) end
      tf:write(string.format("f%d pc %04X A%02X X%02X Y%02X mpr %s stack %s zp %s p30 %02X%02X\n", n, a, s["cpu.a"], s["cpu.x"], s["cpu.y"],
        table.concat(mp, " "), table.concat(st, " "), table.concat(zp, " "), emu.read(0x2031, M), emu.read(0x2030, M))); tf:flush()
    end, emu.callbackType.exec, a, a)
  end
end
-- EMU_RW="r:9890:98A0" (or w:) log accesses to a CPU address range: frame, addr, value, PC (unique PC/addr pairs) to rw.txt
if os.getenv("EMU_RW") then
  local k, lo, hi = os.getenv("EMU_RW"):match("(%a):(%x+):(%x+)")
  local rf = io.open(OUT .. "/rw.txt", "w"); local seen, cnt = {}, 0
  emu.addMemoryCallback(function(addr, value)
    local pc = emu.getState()["cpu.pc"]; local key = pc * 65536 + addr
    if seen[key] or cnt > 20000 then return end; seen[key] = true; cnt = cnt + 1
    rf:write(string.format("f%d %04X=%02X pc %04X\n", n, addr, value, pc)); rf:flush()
  end, k == "w" and emu.callbackType.write or emu.callbackType.read, tonumber(lo, 16), tonumber(hi, 16))
end
local function dump(name, mt, size)
  local t = {}; for i = 0, size - 1 do t[#t + 1] = string.char(emu.read(i, mt)) end
  local f = io.open(OUT .. "/" .. name, "wb"); f:write(table.concat(t)); f:close()
end
emu.addEventCallback(function()
  n = n + 1
  if n % EVERY == 0 or shots[n] then local f = io.open(string.format("%s/f%06d.png", OUT, n), "wb"); f:write(emu.takeScreenshot()); f:close() end
  if n >= FRAMES then
    if os.getenv("EMU_DUMP") then
      dump("mem.bin", emu.memType.pceMemory, 0x10000); dump("vram.bin", emu.memType.pceVideoRam, 0x10000)
      local f = io.open(OUT .. "/state.txt", "w"); for k, v in pairs(emu.getState()) do f:write(k, "=", tostring(v), "\n") end; f:close()
    end
    emu.stop(0)
  end
end, emu.eventType.endFrame)
