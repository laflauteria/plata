# Plata

Prototipo ficticio de una vista bancaria en Streamlit para explorar el resumen de una cuenta y simular su crecimiento. No se conecta a bancos ni ofrece asesoría financiera.

## Ejecutar en Windows

Desde esta carpeta:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

La aplicación tiene pestañas de resumen, evolución y configuración. En configuración puedes modificar el monto y la fecha del depósito inicial, y añadir depósitos con su monto y fecha. El saldo se muestra en barras mensuales; un segundo gráfico distingue el depósito inicial de los adicionales. El crecimiento acumulado se calcula aplicando la tasa anual a cada depósito desde su fecha. El historial se guarda en `plata_config.json` (ignorado por Git). Como la app desplegada es pública, los datos se comparten entre visitantes; en Streamlit Community Cloud, el archivo no es almacenamiento persistente y puede perderse cuando la app se reinicia o se vuelve a desplegar. No ingreses información financiera real.

El logo se carga desde `assets/logo_flauteria.png`.

## Desplegar en Streamlit Community Cloud

El repositorio está listo para desplegarse desde GitHub:

1. Inicia sesión en [share.streamlit.io](https://share.streamlit.io/) con la cuenta de GitHub que tiene acceso al repositorio.
2. Selecciona **Create app** y elige `laflauteria/plata`, la rama `main` y el archivo `app.py`.
3. Pulsa **Deploy**. Streamlit instalará las dependencias de `requirements.txt` y publicará la aplicación en una URL de Streamlit.

No hace falta configurar secretos para esta aplicación.

## Repositorio

El proyecto está publicado en [github.com/laflauteria/plata](https://github.com/laflauteria/plata). Para subir cambios nuevos:

```powershell
git push
```
