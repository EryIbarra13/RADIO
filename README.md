# Radio Jhony 23

Radio web con 23 estaciones (22 géneros + 1 extra de noticias + **Mis canciones**, una estación más con tu propia música). Todas las estaciones transmiten en vivo al mismo tiempo (como una radio real): cambiar de estación o silenciar no detiene ni salta nada. Cada una baraja su colección sin repetir hasta que suenen todas, y el narrador aparece en momentos aleatorios. Jhony lee noticias locales y suelta bromas y frases entre canciones.

## Estructura
```
index.html
canciones.json
musica/
  pop-latino/cancion1.mp3
  rock-clasico/...
```
- **Mis canciones** funciona igual que las demás: pon tus mp3 en `musica/mis-canciones/` y regístralos en `canciones.json`.
- Edita `canciones.json`: una lista por estación. Si una estación queda vacía (`[]`), usa canciones sintetizadas de respaldo.
- Usa solo música con derechos o libre de regalías.

## APIs gratuitas de Google (opcionales)
Este proyecto usa APIs gratuitas de Google. Revisa las cuotas actuales de cada una.
1. En Google Cloud Console crea un proyecto y activa **Cloud Text-to-Speech API** y **Google Sheets API**.
2. Crea una **clave de API** y restríngela por **referente HTTP** a tu dominio de GitHub Pages (`https://TU_USUARIO.github.io/*`) y solo a esas dos APIs. La clave queda visible en el código, por eso la restricción es obligatoria.
3. Crea una hoja de Google con pestaña `Noticias`, encabezado `Noticia` en A1 y un titular por fila en la columna A. Compártela como "cualquiera con el enlace puede ver".
4. En `index.html`, bloque `CONFIG`, pega `GOOGLE_API_KEY` y `SHEET_ID` (el texto largo de la URL de la hoja).

## Publicar
Sube la carpeta a GitHub y activa **Settings → Pages** (rama `main`, carpeta raíz). Abre la URL de Pages y pulsa Encender.
