# Sistema Integrado de Gestión y Generación de Horarios Escolares (SIGH-CL)

Este proyecto implementa un sistema para la gestión y generación automática de horarios escolares en Chile, utilizando algoritmos de satisfacción de restricciones.

## Características

- Interfaz gráfica intuitiva con Tkinter
- Gestión de docentes, cursos y asignaturas
- Sistema de disponibilidad (veto) para docentes
- Generación automática de horarios respetando restricciones chilenas
- Exportación a Excel por curso

## Requisitos

- Python 3.10+
- Dependencias: pandas, openpyxl

## Instalación

1. Clona o descarga el proyecto
2. Instala las dependencias: `pip install -r requirements.txt`
3. Ejecuta: `python src/main.py`

## Estructura del Proyecto

- `src/config_manager.py`: Constantes y clases de datos
- `src/data_manager.py`: Persistencia de datos
- `src/gui_manager.py`: Interfaz gráfica
- `src/scheduler_engine.py`: Motor de generación de horarios
- `src/main.py`: Punto de entrada de la aplicación