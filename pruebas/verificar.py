"""Pruebas de HU-04 contra la aplicación ASP.NET Core realmente ejecutada."""
import argparse
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://localhost:5080")
    parser.add_argument("--capturas", type=Path, default=Path("evidencias"))
    parser.add_argument("--chromium", help="Ruta de un Chromium instalado (opcional)")
    args = parser.parse_args()
    base = args.url.rstrip("/")
    args.capturas.mkdir(parents=True, exist_ok=True)
    admin = base + "/MenuAdmin/Index"
    menu = base + "/Menu/Index"
    post = base + "/MenuAdmin/CambiarEstado"

    def ids(page):
        return [int(el.get_attribute("data-producto-id"))
                for el in page.locator("tbody tr").all()]

    def estados(page, esperado):
        assert ids(page) == sorted(esperado), ids(page)
        for producto_id, activo in esperado.items():
            fila = page.locator(f'tr[data-producto-id="{producto_id}"]')
            assert fila.locator(".estado").inner_text() == ("Activo" if activo else "Inactivo")
            assert fila.get_by_role("button").inner_text().strip() == (
                "Desactivar" if activo else "Activar")

    def cambiar(page, producto_id, accion):
        fila = page.locator(f'tr[data-producto-id="{producto_id}"]')
        with page.expect_response(
            lambda r: r.request.method == "POST" and
            urlparse(r.url).path.lower() == "/menuadmin/cambiarestado"
        ) as respuesta:
            fila.get_by_role("button", name=accion, exact=True).click()
        assert respuesta.value.status == 302, respuesta.value.status
        destino = respuesta.value.headers["location"]
        assert urlparse(destino).path.lower() in ("/menuadmin", "/menuadmin/index"), destino
        page.wait_for_load_state("networkidle")
        assert page.get_by_role("heading", name="Administrar menú").is_visible()

    def captura(page, nombre):
        page.screenshot(path=str(args.capturas / nombre), full_page=True)

    with sync_playwright() as p:
        opciones = {"headless": True}
        if args.chromium:
            opciones["executable_path"] = args.chromium
        browser = p.chromium.launch(**opciones)
        page = browser.new_page(viewport={"width": 930, "height": 530}, device_scale_factor=2)

        inicial = {1: True, 2: True, 3: False, 4: True}
        assert page.goto(admin).status == 200
        estados(page, inicial)
        assert page.locator("body").evaluate("el => getComputedStyle(el).fontFamily").startswith("Arial")
        captura(page, "01_administracion_inicial.png")
        print("OK: GET de administración lista todos los productos, con estado y botón por fila.")

        assert page.goto(menu).status == 200
        assert ids(page) == [1, 2, 4]
        print("OK: GET del estudiante excluye el producto inicialmente inactivo.")

        page.goto(admin)
        cambiar(page, 2, "Desactivar")
        estados(page, {1: True, 2: False, 3: False, 4: True})
        print("OK: POST desactiva el producto 2 y responde con redirección HTTP 302.")

        cambiar(page, 3, "Activar")
        estados(page, {1: True, 2: False, 3: True, 4: True})
        captura(page, "02_administracion_editada.png")
        print("OK: POST activa el producto 3 y responde con redirección HTTP 302.")

        assert page.goto(menu).status == 200
        assert ids(page) == [1, 3, 4]
        assert page.get_by_text("Sándwich de pollo").count() == 0
        assert page.get_by_text("Jugo de naranja").is_visible()
        captura(page, "03_menu_estudiante.png")
        print("OK: el menú del estudiante refleja ambos cambios y solo muestra los activos.")

        page.goto(admin)
        token = page.locator('input[name="__RequestVerificationToken"]').first.input_value()
        respuesta = page.request.post(post, form={"id": "999", "__RequestVerificationToken": token},
                                      max_redirects=0)
        assert respuesta.status == 404, respuesta.status
        estados(page, {1: True, 2: False, 3: True, 4: True})
        print("OK: identificador inexistente devuelve HTTP 404 sin modificar el catálogo.")

        respuesta = page.request.post(post, form={"id": "1"}, max_redirects=0)
        assert respuesta.status == 400, respuesta.status
        respuesta_get = page.request.get(post, max_redirects=0)
        assert respuesta_get.status in (404, 405), respuesta_get.status
        page.reload()
        estados(page, {1: True, 2: False, 3: True, 4: True})
        print(f"OK: POST sin token devuelve HTTP 400 y GET de modificación devuelve HTTP {respuesta_get.status}.")

        for producto_id in [1, 3, 4]:
            cambiar(page, producto_id, "Desactivar")
        page.goto(menu)
        assert ids(page) == []
        assert page.get_by_text("Por el momento no hay productos disponibles.").is_visible()
        print("OK: si no hay productos activos se muestra el mensaje de menú vacío.")

        page.goto(admin)
        for producto_id in [1, 2, 4]:
            cambiar(page, producto_id, "Activar")
        estados(page, inicial)
        print("OK: catálogo restaurado a su estado inicial.")
        browser.close()


if __name__ == "__main__":
    main()
