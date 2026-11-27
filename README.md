# 🔎 PrecioVigía

**Descubre qué proveedores te han subido el precio sin que te des cuenta.**
Herramienta gratuita y de código abierto para pequeños negocios (bares, tiendas, talleres, peluquerías...).
Todo se procesa en tu ordenador: sin cuentas, sin nube, sin enviar datos a nadie.

## ¿Qué problema resuelve?
Un pequeño negocio compra a muchos proveedores y los precios suben poco a poco.
Nadie compara albarán con albarán, así que el margen se erosiona sin notarlo.
Las soluciones comerciales existen, pero son de pago y están pensadas para empresas mayores.

## Qué hace
- Importa albaranes/facturas desde **CSV o Excel** (acepta comas decimales, `1.234,50 €`, fechas dd/mm/aaaa).
- **Unifica nombres** de producto: `Aceite Girasol 5 LT.` = `aceite girasol 5L` (sin mezclar 5L con 1L).
- **Detecta subidas** de precio por producto y proveedor con umbral configurable.
- **Estima el impacto mensual** en euros.
- **Compara proveedores** para el mismo producto.
- **Exporta un informe Excel**.

## Instalación en Windows (la más fácil)
1. Instala [Python 3.10+](https://www.python.org/downloads/) (marca *Add Python to PATH*).
2. Descarga este repositorio (*Code → Download ZIP*) y descomprímelo.
3. Haz doble clic en **`run.bat`**. Se abrirá en tu navegador.

## Formato del archivo
| fecha | proveedor | producto | cantidad | precio_unitario |
|---|---|---|---|---|
| 05/09/2026 | Makro | Aceite girasol 5L | 6 | 8,95 |

Hay un ejemplo en [`demo/albaranes_ejemplo.csv`](demo/albaranes_ejemplo.csv).

## Desarrollo
```bash
pip install -r requirements-dev.txt
pytest
streamlit run src/preciovigia/app.py
```

## Roadmap
- [ ] Importar facturas en PDF (con texto)
- [ ] Ejecutable `.exe` con PyInstaller
- [ ] Interfaz en inglés
- [ ] Avisos por email/Telegram
- [ ] Mapeo manual de columnas

Contribuciones bienvenidas. Licencia: MIT.
