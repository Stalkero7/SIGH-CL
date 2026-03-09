#!/usr/bin/env python3
"""
Script de prueba para el nuevo método generar_horarios_todos_cursos
"""

from src.config_manager import Docente, Asignatura, Curso, DIAS_SEMANA
from src.scheduler_engine import SchedulerEngine
from src.data_manager import DataManager

def test_multi_course_scheduling():
    """Prueba la generación simultánea de horarios para múltiples cursos"""

    # Crear datos de prueba
    asignaturas = [
        Asignatura(nombre="Matemáticas"),
        Asignatura(nombre="Lenguaje"),
        Asignatura(nombre="Historia"),
        Asignatura(nombre="Ciencias")
    ]

    docentes = [
        Docente(
            nombre="Prof. García",
            asignaturas=["Matemáticas", "Ciencias"],
            horas_cronologicas_contrato=44,
            horas_hp_max=30,
            no_disponible={dia: set() for dia in DIAS_SEMANA}
        ),
        Docente(
            nombre="Prof. López",
            asignaturas=["Lenguaje", "Historia"],
            horas_cronologicas_contrato=44,
            horas_hp_max=30,
            no_disponible={dia: set() for dia in DIAS_SEMANA}
        ),
        Docente(
            nombre="Prof. Martínez",
            asignaturas=["Matemáticas", "Historia"],
            horas_cronologicas_contrato=44,
            horas_hp_max=30,
            no_disponible={dia: set() for dia in DIAS_SEMANA}
        )
    ]

    cursos = [
        Curso(
            nombre="1° Básico A",
            asignaturas_horas={"Matemáticas": 5, "Lenguaje": 4, "Historia": 3},
            horario_inicio="08:00",
            horario_fin="13:00",
            recreos=["10:00-10:15", "12:00-12:15"]
        ),
        Curso(
            nombre="1° Básico B",
            asignaturas_horas={"Matemáticas": 5, "Lenguaje": 4, "Ciencias": 3},
            horario_inicio="08:00",
            horario_fin="13:00",
            recreos=["10:00-10:15", "12:00-12:15"]
        )
    ]

    # Crear scheduler
    scheduler = SchedulerEngine()

    print("Probando generación simultánea de horarios para múltiples cursos...")
    print("=" * 60)

    try:
        # Generar horarios para todos los cursos
        horarios = scheduler.generar_horarios_todos_cursos(cursos, docentes, asignaturas)

        # Mostrar resultados
        for curso_nombre, horario in horarios.items():
            print(f"\nHORARIO PARA: {curso_nombre}")
            print("-" * 40)
            for dia, bloques in horario.items():
                print(f"\n{dia}:")
                for bloque, asignacion in bloques.items():
                    print(f"  {bloque}: {asignacion}")

        # Verificar que no hay conflictos de docentes
        print("\n" + "=" * 60)
        print("VERIFICACIÓN DE CONFLICTOS DE DOCENTES:")
        print("=" * 60)

        # Crear un diccionario para trackear asignaciones por docente y hora
        asignaciones_por_docente_hora = {docente.nombre: {dia: set() for dia in DIAS_SEMANA} for docente in docentes}

        conflictos = []
        for curso_nombre, horario in horarios.items():
            for dia, bloques in horario.items():
                for bloque, asignacion in bloques.items():
                    if asignacion:
                        asignatura, docente = asignacion.split(" - ")
                        if bloque in asignaciones_por_docente_hora[docente][dia]:
                            conflictos.append(f"Conflicto: {docente} asignado a {bloque} en {dia} para {curso_nombre}")
                        else:
                            asignaciones_por_docente_hora[docente][dia].add(bloque)

        if conflictos:
            print("❌ CONFLICTOS ENCONTRADOS:")
            for conflicto in conflictos:
                print(f"  {conflicto}")
        else:
            print("✅ No se encontraron conflictos de docentes entre cursos")

        # Mostrar resumen de asignaciones por docente
        print("\nRESUMEN DE ASIGNACIONES POR DOCENTE:")
        for docente in docentes:
            total_horas = 0
            for curso in cursos:
                # Contar horas asignadas en cada curso
                for bloque in horario.values():
                    for asignacion in bloque.values():
                        if asignacion and docente.nombre in asignacion:
                            total_horas += 1
            print(f"  {docente.nombre}: {total_horas} horas pedagógicas")

        print("\n✅ Prueba completada exitosamente!")

    except Exception as e:
        print(f"❌ Error durante la prueba: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_multi_course_scheduling()