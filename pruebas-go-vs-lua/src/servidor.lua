-- El servidor de «¿Go o Lua?» (golandia). Mismo contrato que toda la serie «¿Go o X? Lo medí»: /suma (CPU) y
-- /trabajo (20.000 objetos, mapa, orden y JSON armado a mano), con el mismo resultado que el servidor de Go
-- (recursos/pruebas-go-java-revancha/go/main.go). Lua no trae servidor HTTP: se usa OpenResty (nginx + LuaJIT),
-- la forma más usada de servir HTTP con Lua. Los procesos los decide WORKERS (worker_processes de nginx).
local ffi = require "ffi"
ffi.cdef [[
typedef struct { long tv_sec; long tv_nsec; } gl_ts;
int clock_gettime(int clk, gl_ts *tp);
]]
local ts = ffi.new("gl_ts")
local function ahora_ns()
  ffi.C.clock_gettime(1, ts)  -- CLOCK_MONOTONIC
  return tonumber(ts.tv_sec) * 1e9 + tonumber(ts.tv_nsec)
end

local M = {}

function M.suma(n)
  local t0 = ahora_ns()
  local s = 0
  for i = 1, n do
    s = s + (i * i) % 1000003
  end
  local ns = ahora_ns() - t0
  return string.format('{"lang":"lua","n":%d,"suma":%.0f,"ns":%.0f}', n, s, ns)
end

local function antes(a, b)
  if a.valor ~= b.valor then return a.valor < b.valor end
  return a.id < b.id
end

function M.trabajo(n)
  local t0 = ahora_ns()
  local m = {}
  for i = 0, n - 1 do
    local it = { id = i, nombre = "item-" .. i, valor = (i * 7919) % 1000 }
    m[it.nombre] = it
  end
  local lista, total, k = {}, 0, 0
  for _, it in pairs(m) do
    k = k + 1
    lista[k] = it
    total = total + it.valor
  end
  table.sort(lista, antes)
  local b = { '{"lang":"lua","n":', n, ',"total":', total, ',"primeros":[' }
  for i = 1, math.min(50, k) do
    local it = lista[i]
    if i > 1 then b[#b + 1] = "," end
    b[#b + 1] = '{"id":' .. it.id .. ',"nombre":"' .. it.nombre .. '","valor":' .. it.valor .. '}'
  end
  b[#b + 1] = '],"ns":' .. string.format("%.0f", ahora_ns() - t0) .. '}'
  return table.concat(b)
end

function M.atender()
  local n = tonumber(ngx.var.arg_n) or 0
  n = math.floor(n)
  local uri = ngx.var.uri
  local cuerpo
  if uri == "/suma" then
    cuerpo = M.suma(n)
  elseif uri == "/trabajo" then
    cuerpo = M.trabajo(n)
  else
    return ngx.exit(404)
  end
  ngx.header["Content-Type"] = "application/json"
  ngx.print(cuerpo)
end

return M
