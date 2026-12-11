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
