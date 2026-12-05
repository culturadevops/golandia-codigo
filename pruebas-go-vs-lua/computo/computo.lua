-- Cómputo puro de «¿Go o Lua?», FUERA del servidor: las mismas suma(n) y trabajo(n) que servidor.lua, sin ffi, para
-- correrlas igual en Lua 5.5 (PUC, el intérprete oficial) y en LuaJIT. Reloj: os.clock (CPU del proceso, un hilo).
-- 50 de calentamiento y 300 medidas de cada una; imprime la mediana y el p99 en ms, y el resultado para comprobarlo.
local function suma(n)
  local s = 0
  for i = 1, n do s = s + (i * i) % 1000003 end
  return s
end

local function antes(a, b)
  if a.valor ~= b.valor then return a.valor < b.valor end
  return a.id < b.id
end

local function trabajo(n)
  local m = {}
  for i = 0, n - 1 do
    local it = { id = i, nombre = "item-" .. i, valor = (i * 7919) % 1000 }
    m[it.nombre] = it
  end
  local lista, total, k = {}, 0, 0
  for _, it in pairs(m) do k = k + 1; lista[k] = it; total = total + it.valor end
  table.sort(lista, antes)
  local b = { '{"n":', n, ',"total":', total, ',"primeros":[' }
  for i = 1, math.min(50, k) do
    local it = lista[i]
    if i > 1 then b[#b + 1] = "," end
    b[#b + 1] = '{"id":' .. it.id .. ',"nombre":"' .. it.nombre .. '","valor":' .. it.valor .. '}'
  end
  b[#b + 1] = "]}"
  return table.concat(b), total, lista[2].id
end

local function medir(f, arg)
  local t = {}
  for i = 1, 350 do
    local t0 = os.clock()
    f(arg)
    local d = os.clock() - t0
    if i > 50 then t[#t + 1] = d * 1000 end
  end
  table.sort(t)
  return t[150], t[297]
end

-- trabajo partido en sus cuatro fases, para ver DÓNDE se va el tiempo (mismo código que trabajo)
local function fases(n)
  local c = os.clock
  local t0 = c()
  local m = {}
  for i = 0, n - 1 do
    local it = { id = i, nombre = "item-" .. i, valor = (i * 7919) % 1000 }
    m[it.nombre] = it
  end
  local t1 = c()
  local lista, total, k = {}, 0, 0
  for _, it in pairs(m) do k = k + 1; lista[k] = it; total = total + it.valor end
  local t2 = c()
  table.sort(lista, antes)
  local t3 = c()
  local b = { '{"n":', n, ',"total":', total, ',"primeros":[' }
  for i = 1, math.min(50, k) do
    local it = lista[i]
    if i > 1 then b[#b + 1] = "," end
    b[#b + 1] = '{"id":' .. it.id .. ',"nombre":"' .. it.nombre .. '","valor":' .. it.valor .. '}'
  end
  b[#b + 1] = "]}"
  local _ = table.concat(b)
  local t4 = c()
  return { t1 - t0, t2 - t1, t3 - t2, t4 - t3 }
end

local function medir_fases()
  local cols = { {}, {}, {}, {} }
  for i = 1, 350 do
    local f = fases(20000)
    if i > 50 then for j = 1, 4 do cols[j][#cols[j] + 1] = f[j] * 1000 end end
  end
  for j = 1, 4 do table.sort(cols[j]) end
  return cols[1][150], cols[2][150], cols[3][150], cols[4][150]
end

local quien = (jit and jit.version or _VERSION) .. ((jit and not jit.status()) and " (JIT apagado)" or "")
local _, total, id2 = trabajo(20000)
print(string.format("%s · suma(200000) = %.0f · total = %d · 2.º id = %d", quien, suma(200000), total, id2))
local s50, s99 = medir(suma, 200000)
local t50, t99 = medir(trabajo, 20000)
print(string.format("RESULTADO|%s|%.3f|%.3f|%.3f|%.3f", quien, s50, s99, t50, t99))
print(string.format("FASES|%s|%.3f|%.3f|%.3f|%.3f", quien, medir_fases()))
