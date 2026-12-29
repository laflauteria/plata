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

La aplicación tiene pestañas de resumen, evolución y configuración. Los datos se guardan localmente en `plata_config.json` (ignorado por Git). La tasa anual es solo un parámetro de simulación y el crecimiento ingresado define el aumento acumulado que se representa en la gráfica.

El logo se carga desde `assets/logo_flauteria.png`.

## Repositorio

El proyecto está publicado en [github.com/laflauteria/plata](https://github.com/laflauteria/plata). Para subir cambios nuevos:

```powershell
git push
```
