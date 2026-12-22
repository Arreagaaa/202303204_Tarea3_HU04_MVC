using HU04_MenuMVC.Services;
using Microsoft.AspNetCore.Mvc;

namespace HU04_MenuMVC.Controllers;

public class MenuController(CatalogoProductos catalogo) : Controller
{
    [HttpGet]
    public IActionResult Index()
    {
        return View(catalogo.ObtenerActivos());
    }
}
