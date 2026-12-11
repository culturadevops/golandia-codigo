#!/bin/bash
# app-php.sh — golandia 1090, «Laravel PHP contra Laravel Go». Escribe la app «tienda» encima del esqueleto de
# `composer create-project laravel/laravel tienda` (Laravel 13): la MISMA app que app-go.sh (golandia 1087).
# Los archivos los crean los generadores de artisan (make:model -m, make:job, make:request, make:controller, install:api)
# y luego se les escribe el contenido. Lo llama crear-php.sh desde la app.
set -eu
php artisan install:api --no-interaction >/dev/null 2>&1
php artisan make:model Producto -m >/dev/null
php artisan make:model Aviso -m >/dev/null
php artisan make:job AvisarStockBajo >/dev/null
php artisan make:request GuardarProducto >/dev/null
php artisan make:controller ProductoController >/dev/null

cat > "$(ls database/migrations/*_create_productos_table.php)" <<'PHP'
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('productos', function (Blueprint $table) {
            $table->id();
            $table->string('nombre');
            $table->string('sku')->unique();
            $table->integer('stock')->default(0);
            $table->decimal('precio', 10, 2);
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('productos');
    }
};
PHP
cat > "$(ls database/migrations/*_create_avisos_table.php)" <<'PHP'
<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration
{
    public function up(): void
    {
        Schema::create('avisos', function (Blueprint $table) {
            $table->id();
            $table->foreignId('producto_id')->constrained()->cascadeOnDelete();
            $table->string('mensaje');
            $table->timestamps();
        });
    }

    public function down(): void
    {
        Schema::dropIfExists('avisos');
    }
};
PHP

cat > app/Models/Producto.php <<'PHP'
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Producto extends Model
{
    protected $fillable = ['nombre', 'sku', 'stock', 'precio'];

    protected function casts(): array
    {
        return ['precio' => 'decimal:2'];
    }
}
PHP
cat > app/Models/Aviso.php <<'PHP'
<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Aviso extends Model
{
    protected $fillable = ['producto_id', 'mensaje'];
}
PHP

cat > app/Jobs/AvisarStockBajo.php <<'PHP'
<?php

namespace App\Jobs;

use App\Models\Aviso;
use App\Models\Producto;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Queue\Queueable;

class AvisarStockBajo implements ShouldQueue
{
    use Queueable;

    public function __construct(public Producto $producto) {}

    public function handle(): void
    {
        $p = $this->producto;
        Aviso::create(['producto_id' => $p->id, 'mensaje' => "Quedan {$p->stock} unidades de {$p->sku}"]);
    }
}
PHP

cat > app/Http/Requests/GuardarProducto.php <<'PHP'
<?php

namespace App\Http\Requests;

use Illuminate\Foundation\Http\FormRequest;

class GuardarProducto extends FormRequest
{
    protected function prepareForValidation(): void
    {
        $this->merge(['sku' => strtoupper((string) $this->input('sku')), 'stock' => $this->input('stock', 0)]);
    }

    public function rules(): array
    {
        return [
            'nombre' => ['required', 'max:100'],
            'sku' => ['required', 'max:20', 'unique:productos,sku'],
            'stock' => ['integer', 'min:0'],
            'precio' => ['required', 'decimal:2', 'min:0'],
        ];
    }
}
PHP

cat > app/Http/Controllers/ProductoController.php <<'PHP'
<?php

namespace App\Http\Controllers;

use App\Http\Requests\GuardarProducto;
use App\Jobs\AvisarStockBajo;
use App\Models\Producto;

class ProductoController extends Controller
{
    public function hola()
    {
        return ['hola' => 'mundo'];
    }

    public function show(Producto $producto)
    {
        return $producto;
    }

    public function store(GuardarProducto $request)
    {
        return Producto::create($request->validated());
    }

    public function avisar(Producto $producto)
    {
        AvisarStockBajo::dispatch($producto);

        return ['encolado' => true, 'producto' => $producto->id];
    }
}
PHP

# PHP-FPM mide con conexiones persistentes de PDO (DB_PERSISTENT=true en su imagen): ver SALIDA-diagnostico-fpm.md
php <<'EOPHP'
<?php
$f = 'config/database.php';
$s = file_get_contents($f);
$a = "            'sslmode' => env('DB_SSLMODE', 'prefer'),\n        ],\n\n        'sqlsrv'";
$b = "            'sslmode' => env('DB_SSLMODE', 'prefer'),\n            // golandia 1090 (como cd 1089): PHP-FPM con conexiones persistentes (DB_PERSISTENT=true); ver SALIDA-diagnostico-fpm.md\n            'options' => [PDO::ATTR_PERSISTENT => (bool) env('DB_PERSISTENT', false)],\n        ],\n\n        'sqlsrv'";
file_put_contents($f, str_replace($a, $b, $s));
EOPHP

cat > routes/api.php <<'PHP'
<?php

use App\Http\Controllers\ProductoController;
use Illuminate\Support\Facades\Route;

Route::get('/hola', [ProductoController::class, 'hola']);
Route::get('/productos/{producto}', [ProductoController::class, 'show']);
Route::post('/productos', [ProductoController::class, 'store']);
Route::post('/productos/{producto}/avisar', [ProductoController::class, 'avisar']);
PHP
