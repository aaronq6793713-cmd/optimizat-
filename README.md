# OptimizaT — Dashboard de Optimización Personal

## Instalación
```bash
pip install flask flask-login werkzeug
```

## Ejecución
```bash
python app.py
```
Abrir en el navegador: http://127.0.0.1:5000

## Estructura
- app.py          → Backend Flask (lógica de rutinas, hábitos, autenticación)
- templates/      → HTML con Jinja2
- static/style.css → CSS Mobile First (sin Bootstrap)
- gym.db          → SQLite (se crea automáticamente al correr)
