# Plata

Aplicación ficticia para simular el resumen y la evolución de una cuenta de inversión. No se conecta a bancos ni ofrece asesoría financiera.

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

## Publicar en GitHub

Este proyecto ya tiene un repositorio Git local en la carpeta `plata`. Crea un repositorio vacío llamado `plata` en GitHub y enlázalo desde esta carpeta:

```powershell
git remote add origin https://github.com/TU_USUARIO/plata.git
git push -u origin main
```

Reemplaza `TU_USUARIO` por tu usuario de GitHub. Elige privado o público al crear el repositorio.
