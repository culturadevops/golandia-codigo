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
