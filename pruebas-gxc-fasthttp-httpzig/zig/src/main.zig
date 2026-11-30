// http.zig (httpz): el mismo endpoint que el de fasthttp. GET /usuarios/:id → el usuario en JSON; GET /contador.
// Configuración: la de fábrica (1 worker, 32 hilos en el pool), salvo que se pidan otros con WORKERS e HILOS.
const std = @import("std");
const httpz = @import("httpz");

const Usuario = struct {
    id: u32,
    nombre: []const u8,
    email: []const u8,
    edad: u32,
};

var usuarios: [1000]Usuario = undefined;
var peticiones = std.atomic.Value(u64).init(0);

fn numero(env: *std.process.Environ.Map, nombre: []const u8) ?u16 {
    const v = env.get(nombre) orelse return null;
    return std.fmt.parseInt(u16, v, 10) catch null;
}

pub fn main(init: std.process.Init) !void {
    const a = init.arena.allocator();
    for (&usuarios, 0..) |*u, i| {
        const n: u32 = @intCast(i + 1);
        u.* = .{ .id = n, .nombre = try std.fmt.allocPrint(a, "Usuario {d}", .{n}),
                 .email = try std.fmt.allocPrint(a, "usuario{d}@ejemplo.com", .{n}), .edad = 18 + (n - 1) % 60 };
    }
    var cfg: httpz.Config = .{ .address = .all(8080) };
    if (numero(init.environ_map, "WORKERS")) |w| cfg.workers.count = w;
    if (numero(init.environ_map, "HILOS")) |h| cfg.thread_pool.count = h;

    var server = try httpz.Server(void).init(init.io, init.gpa, cfg, {});
    defer {
        server.stop();
        server.deinit();
    }
    var router = try server.router(.{});
    router.get("/usuarios/:id", usuario, .{});
    router.get("/contador", contador, .{});
    try server.listen();
}

fn usuario(req: *httpz.Request, res: *httpz.Response) !void {
    _ = peticiones.fetchAdd(1, .monotonic);
    const id = std.fmt.parseInt(u32, req.param("id").?, 10) catch {
        res.status = 400;
        return res.json(.{ .@"error" = "Bad Request" }, .{});
    };
    if (id < 1 or id > usuarios.len) {
        res.status = 404;
        return res.json(.{ .@"error" = "Not Found" }, .{});
    }
    try res.json(usuarios[id - 1], .{});
}

fn contador(_: *httpz.Request, res: *httpz.Response) !void {
    const n = peticiones.fetchAdd(1, .monotonic) + 1;
    try res.json(.{ .peticiones = n }, .{});
}
