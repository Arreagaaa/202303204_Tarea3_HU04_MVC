using HU04_MenuMVC.Models;

namespace HU04_MenuMVC.Services;

public sealed class CatalogoProductos
{
    private readonly object _sincronizacion = new();

    private readonly List<Producto> _productos =
    [
        new(1, "Café americano", 12.00m, true),
        new(2, "Sándwich de pollo", 22.50m, true),
        new(3, "Jugo de naranja", 14.00m, false),
        new(4, "Galleta de avena", 8.00m, true)
    ];

    public IReadOnlyList<Producto> ObtenerTodos()
    {
        lock (_sincronizacion)
            return _productos.ToArray();
    }

    public IReadOnlyList<Producto> ObtenerActivos()
    {
        lock (_sincronizacion)
            return _productos.Where(producto => producto.Activo).ToArray();
    }

    public bool CambiarEstado(int id)
    {
        lock (_sincronizacion)
        {
            int indice = _productos.FindIndex(producto => producto.Id == id);
            if (indice < 0)
                return false;

            var producto = _productos[indice];
            _productos[indice] = producto with { Activo = !producto.Activo };
            return true;
        }
    }
}
