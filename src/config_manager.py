"""
ConfigManager: Manejo de constantes y estructuras de datos para el sistema SIGH-CL
"""

from dataclasses import dataclass, field
from typing import List, Dict, Set

# Constantes según normativa chilena
DURACION_HP_MINUTOS = 45  # Hora Pedagógica
DURACION_HC_MINUTOS = 60  # Hora Cronológica

# Configuración de horario escolar
HORARIO_INICIO = "08:00"
HORARIO_FIN = "17:30"
RECREOS = ["10:00-10:15", "12:00-12:45", "15:00-15:15"]  # Ejemplo de recreos

DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

# Curriculum Nacional Chileno - Asignaturas y horas por grado
CURRICULUM_BASICA = {
    1: {
        "Lenguaje y Comunicación": 8,
        "Matemática": 6,
        "Ciencias Naturales": 3,
        "Historia, Geografía y Ciencias Sociales": 3,
        "Artes Visuales": 2,
        "Música": 2,
        "Educación Física": 3,
        "Inglés": 2,
        "Tecnología": 1,
        "Orientación": 1
    },
    2: {
        "Lenguaje y Comunicación": 8,
        "Matemática": 6,
        "Ciencias Naturales": 3,
        "Historia, Geografía y Ciencias Sociales": 3,
        "Artes Visuales": 2,
        "Música": 2,
        "Educación Física": 3,
        "Inglés": 2,
        "Tecnología": 1,
        "Orientación": 1
    },
    3: {
        "Lenguaje y Comunicación": 8,
        "Matemática": 6,
        "Ciencias Naturales": 3,
        "Historia, Geografía y Ciencias Sociales": 3,
        "Artes Visuales": 2,
        "Música": 2,
        "Educación Física": 3,
        "Inglés": 2,
        "Tecnología": 1,
        "Orientación": 1
    },
    4: {
        "Lenguaje y Comunicación": 8,
        "Matemática": 6,
        "Ciencias Naturales": 3,
        "Historia, Geografía y Ciencias Sociales": 3,
        "Artes Visuales": 2,
        "Música": 2,
        "Educación Física": 3,
        "Inglés": 2,
        "Tecnología": 1,
        "Orientación": 1
    },
    5: {
        "Lenguaje y Comunicación": 7,
        "Matemática": 6,
        "Ciencias Naturales": 4,
        "Historia, Geografía y Ciencias Sociales": 4,
        "Artes Visuales": 2,
        "Música": 2,
        "Educación Física": 3,
        "Inglés": 3,
        "Tecnología": 2,
        "Orientación": 1
    },
    6: {
        "Lenguaje y Comunicación": 7,
        "Matemática": 6,
        "Ciencias Naturales": 4,
        "Historia, Geografía y Ciencias Sociales": 4,
        "Artes Visuales": 2,
        "Música": 2,
        "Educación Física": 3,
        "Inglés": 3,
        "Tecnología": 2,
        "Orientación": 1
    },
    7: {
        "Lenguaje y Comunicación": 6,
        "Matemática": 6,
        "Ciencias Naturales": 4,
        "Historia, Geografía y Ciencias Sociales": 4,
        "Artes Visuales": 2,
        "Música": 2,
        "Educación Física": 3,
        "Inglés": 3,
        "Tecnología": 2,
        "Orientación": 1
    },
    8: {
        "Lenguaje y Comunicación": 6,
        "Matemática": 6,
        "Ciencias Naturales": 4,
        "Historia, Geografía y Ciencias Sociales": 4,
        "Artes Visuales": 2,
        "Música": 2,
        "Educación Física": 3,
        "Inglés": 3,
        "Tecnología": 2,
        "Orientación": 1
    }
}

CURRICULUM_MEDIA = {
    1: {
        "Lenguaje y Comunicación": 5,
        "Matemática": 5,
        "Historia y Ciencias Sociales": 4,
        "Ciencias": 4,
        "Inglés": 4,
        "Artes": 2,
        "Educación Física": 3,
        "Tecnología": 2,
        "Orientación": 1,
        "Filosofía": 2
    },
    2: {
        "Lenguaje y Comunicación": 5,
        "Matemática": 5,
        "Historia y Ciencias Sociales": 4,
        "Ciencias": 4,
        "Inglés": 4,
        "Artes": 2,
        "Educación Física": 3,
        "Tecnología": 2,
        "Orientación": 1,
        "Filosofía": 2
    },
    3: {
        "Lenguaje y Comunicación": 5,
        "Matemática": 5,
        "Historia y Ciencias Sociales": 4,
        "Ciencias": 4,
        "Inglés": 4,
        "Artes": 2,
        "Educación Física": 3,
        "Tecnología": 2,
        "Orientación": 1,
        "Filosofía": 2
    },
    4: {
        "Lenguaje y Comunicación": 5,
        "Matemática": 5,
        "Historia y Ciencias Sociales": 4,
        "Ciencias": 4,
        "Inglés": 4,
        "Artes": 2,
        "Educación Física": 3,
        "Tecnología": 2,
        "Orientación": 1,
        "Filosofía": 2
    }
}

def obtener_asignaturas_por_grado(nivel: str, grado: int) -> Dict[str, int]:
    """Retorna las asignaturas y horas para un nivel y grado específico"""
    if nivel == "Básica":
        return CURRICULUM_BASICA.get(grado, {})
    elif nivel == "Media":
        return CURRICULUM_MEDIA.get(grado, {})
    else:
        return {}

@dataclass
class Asignatura:
    """Clase para representar una asignatura base"""
    nombre: str
    descripcion: str = ""  # Descripción opcional de la asignatura

@dataclass
class Docente:
    """Clase para representar un docente"""
    nombre: str
    asignaturas: List[str]  # Lista de nombres de asignaturas que imparte
    horas_pedagogicas_max: int  # Máximo de horas pedagógicas por semana
    no_disponible: Dict[str, Set[str]]  # Día -> Set de bloques horários no disponibles
    cursos_asignados: List[str] = field(default_factory=list)  # Cursos a los que puede asignarse

@dataclass
class Curso:
    """Clase para representar un curso"""
    nombre: str
    nivel: str  # "Básica" o "Media"
    grado: int  # 1-8 para Básica, 1-4 para Media
    letra: str  # Letra del curso, ej. "A", "B"
    asignaturas_horas: Dict[str, int]  # asignatura -> horas semanales requeridas
    recreos: List[str]  # Lista de recreos en formato "HH:MM-HH:MM"
    horario_inicio: str = "08:00"  # Horario de inicio del curso
    horario_fin: str = "17:30"  # Horario de fin del curso

def calcular_max_hp(horas_cronologicas: int) -> int:
    """
    Convierte horas cronológicas a horas pedagógicas máximas disponibles.
    Según normativa chilena: 1 HC = 45 minutos, pero la carga se calcula considerando
    que el docente tiene tiempo para preparación, etc.
    """
    # Simplificación: asumir que 1 HC permite aproximadamente 0.75 HP efectivas
    # Esto es una aproximación; en la realidad depende del contrato
    return int(horas_cronologicas * 0.75)

def generar_bloques_horarios(hora_inicio: str, hora_fin: str, duracion_minutos: int = DURACION_HP_MINUTOS) -> List[str]:
    """
    Genera lista de bloques horários de duración especificada entre hora_inicio y hora_fin.
    Retorna lista de strings en formato "HH:MM-HH:MM"
    """
    from datetime import datetime, timedelta

    bloques = []
    inicio = datetime.strptime(hora_inicio, "%H:%M")
    fin = datetime.strptime(hora_fin, "%H:%M")
    delta = timedelta(minutes=duracion_minutos)

    current = inicio
    while current < fin:
        bloque_fin = current + delta
        if bloque_fin > fin:
            break
        bloques.append(f"{current.strftime('%H:%M')}-{bloque_fin.strftime('%H:%M')}")
        current = bloque_fin

    return bloques

def es_recreo(bloque: str, recreos: List[str]) -> bool:
    """
    Verifica si un bloque horario coincide con algún recreo
    """
    from datetime import datetime

    def parse_time(time_str):
        return datetime.strptime(time_str, "%H:%M")

    bloque_inicio, bloque_fin = bloque.split('-')
    bloque_inicio = parse_time(bloque_inicio)
    bloque_fin = parse_time(bloque_fin)

    for recreo in recreos:
        rec_inicio, rec_fin = recreo.split('-')
        rec_inicio = parse_time(rec_inicio)
        rec_fin = parse_time(rec_fin)

        if bloque_inicio < rec_fin and bloque_fin > rec_inicio:
            return True
    return False