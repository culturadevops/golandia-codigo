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
