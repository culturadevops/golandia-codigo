<?php

use App\Http\Controllers\ProductoController;
use Illuminate\Support\Facades\Route;

Route::get('/hola', [ProductoController::class, 'hola']);
Route::get('/productos/{producto}', [ProductoController::class, 'show']);
Route::post('/productos', [ProductoController::class, 'store']);
Route::post('/productos/{producto}/avisar', [ProductoController::class, 'avisar']);
