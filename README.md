# Panel de propagación para QRZ — EA7JCL

Genera cada hora una imagen con los datos de propagación de HamQSL (N0NBH),
con el diseño de la página QRZ de EA7JCL, y la publica con GitHub Pages:

- Imagen en vivo: `https://jackychania.github.io/qrz-solar/solar_ea7jcl.png`
- Waterfall animado: `https://jackychania.github.io/qrz-solar/waterfall_EA7JCL.gif`
- Imagen de reserva («sin datos»), para subir a la galería de QRZ: `solar_reserva.png`

Cómo funciona:

- `solar_ea7jcl.py` descarga `https://www.hamqsl.com/solarxml.php` y dibuja la imagen.
- `.github/workflows/solar.yml` lo ejecuta cada hora (minuto 23) y publica el resultado.
- Si HamQSL no responde, la tarea falla y se sigue viendo la última imagen buena.
- El día 1 de cada mes la tarea hace un commit pequeño para que GitHub no la desactive
  por inactividad.

Para lanzarla a mano: pestaña **Actions** → «Panel de propagación» → **Run workflow**.

Datos: Paul L Herrman, N0NBH — www.hamqsl.com.
