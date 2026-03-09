"""
Test script to validate the scheduling engine
"""

from src.config_manager import Docente, Asignatura, Curso
from src.scheduler_engine import SchedulerEngine

def test_scheduling():
    # Crear datos de prueba
    docente1 = Docente(
        nombre="Prof. Juan",
        asignaturas=["Matemáticas", "Física"],
        horas_pedagogicas_max=30,
        no_disponible={"Lunes": {"10:00-10:45", "15:00-15:45"}}
    )

    docente2 = Docente(
        nombre="Prof. María",
        asignaturas=["Lenguaje", "Historia"],
        horas_pedagogicas_max=25,
        no_disponible={"Martes": {"11:00-11:45"}}
    )

    asignatura1 = Asignatura("Matemáticas")
    asignatura2 = Asignatura("Lenguaje")

    asignaturas_base = [asignatura1, asignatura2]

    curso = Curso(
        nombre="1° Básico A",
        nivel="Básica",
        grado=1,
        letra="A",
        asignaturas_horas={"Matemáticas": 5, "Lenguaje": 4},
        recreos=["10:00-10:15", "12:00-12:45"],
        horario_inicio="08:00",
        horario_fin="17:30"
    )

    docentes = [docente1, docente2]

    # Generar horario
    engine = SchedulerEngine()
    horario = engine.generar_horario(curso, docentes, asignaturas_base)

    print("Horario generado:")
    for dia, bloques in horario.items():
        print(f"{dia}:")
        for bloque, asignacion in bloques.items():
            print(f"  {bloque}: {asignacion}")

    # Exportar a Excel
    engine.exportar_a_excel(curso, horario)
    print("Horario exportado a 1° Básico.xlsx")

    return horario

if __name__ == "__main__":
    test_scheduling()