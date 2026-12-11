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
