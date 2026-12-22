using HU04_MenuMVC.Services;
using Microsoft.AspNetCore.Mvc;

namespace HU04_MenuMVC.Controllers;

public class MenuAdminController(CatalogoProductos catalogo) : Controller
{
    [HttpGet]
    public IActionResult Index()
    {
        return View(catalogo.ObtenerTodos());
    }

    [HttpPost]
    [ValidateAntiForgeryToken]
    public IActionResult CambiarEstado(int id)
    {
        if (!catalogo.CambiarEstado(id))
            return NotFound();

        return RedirectToAction(nameof(Index));
    }
}
