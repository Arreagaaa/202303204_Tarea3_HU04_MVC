# Tarea 3 – HU-04: administración del menú

Aplicación ASP.NET Core MVC para activar y desactivar los productos de un menú y mostrar al estudiante únicamente los que están activos. El proyecto se creó con `dotnet new mvc --framework net10.0 --no-https --no-restore`.

## Requisitos

- SDK de .NET 10.
- Navegador web.

## Ejecución

Desde la carpeta que contiene `HU04_MenuMVC.csproj`:

```bash
dotnet restore
dotnet run --no-launch-profile --urls http://localhost:5080
```

- Administración: http://localhost:5080/MenuAdmin/Index
- Menú del estudiante: http://localhost:5080/Menu/Index

El catálogo es una lista en memoria registrada como singleton. Los cambios permanecen durante la ejecución, pero se restablecen cuando se reinicia la aplicación. Por el alcance del ejercicio, las pantallas no implementan autenticación ni administración de roles.

## Trazabilidad

| Historia de usuario | Acción | Vista |
| --- | --- | --- |
| HU-04: consultar todos los productos | GET MenuAdmin/Index | Views/MenuAdmin/Index.cshtml |
| HU-04: cambiar el estado de un producto | POST MenuAdmin/CambiarEstado(id) | Redirige a GET MenuAdmin/Index |
| HU-04: consultar el menú disponible | GET Menu/Index | Views/Menu/Index.cshtml |

El modelo `Producto` representa cada elemento del catálogo. `CatalogoProductos` administra el estado y aplica el filtro de activos. Los controladores procesan las solicitudes y las vistas Razor presentan los datos.

## Prueba y evidencias

Las tres capturas en `evidencias/` muestran el listado inicial, el listado después de desactivar el sándwich y activar el jugo, y el menú del estudiante después de ambos cambios. Se obtuvieron de la aplicación ejecutada con .NET 10.

La prueba automatizada `pruebas/verificar.py` verifica el catálogo inicial, ambas transiciones, redirecciones, filtro, protección antifalsificación, identificador inexistente y el menú vacío. Para repetirla, inicia la aplicación recién arrancada y, con Playwright para Python instalado, ejecuta:

```bash
python -m pip install playwright
python -m playwright install chromium
python pruebas/verificar.py --url http://localhost:5080 --capturas evidencias
```

La prueba usa los datos iniciales en memoria. Detén y vuelve a iniciar la aplicación antes de repetirla.
