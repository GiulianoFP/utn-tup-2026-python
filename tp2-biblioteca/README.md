# Sistema de Biblioteca (FastAPI + SQLModel)

API REST modular para gestionar autores, libros, socios y préstamos con persistencia en SQLite mediante SQLModel y reglas de negocio.

## Instalación y ejecución

1. Crear y activar entorno virtual:
   - Windows (PowerShell):
     ```bash
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   - Linux / macOS:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt