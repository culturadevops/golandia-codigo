<?php

use App\Models\Tarea;
use Illuminate\Support\Facades\Route;

Route::get('/hola', fn () => ['hola' => 'mundo']);
Route::get('/tareas/{tarea}', fn (Tarea $tarea) => $tarea);
