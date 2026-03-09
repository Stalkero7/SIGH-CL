"""
DataManager: Manejo de persistencia de datos usando JSON
"""

import json
import os
from typing import List, Dict, Any
from .config_manager import Docente, Asignatura, Curso

class DataManager:
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.docentes_file = os.path.join(data_dir, "docentes.json")
        self.asignaturas_file = os.path.join(data_dir, "asignaturas.json")
        self.cursos_file = os.path.join(data_dir, "cursos.json")
        self.horarios_file = os.path.join(data_dir, "horarios.json")

    def guardar_docentes(self, docentes: List[Docente]):
        """Guarda la lista de docentes en JSON"""
        data = []
        for docente in docentes:
            data.append({
                "nombre": docente.nombre,
                "asignaturas": docente.asignaturas,
                "horas_pedagogicas_max": docente.horas_pedagogicas_max,
                "no_disponible": {dia: list(bloques) for dia, bloques in docente.no_disponible.items()},
                "cursos_asignados": docente.cursos_asignados
            })
        with open(self.docentes_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def cargar_docentes(self) -> List[Docente]:
        """Carga la lista de docentes desde JSON"""
        if not os.path.exists(self.docentes_file):
            return []
        with open(self.docentes_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        docentes = []
        for item in data:
            docente = Docente(
                nombre=item["nombre"],
                asignaturas=item["asignaturas"],
                horas_pedagogicas_max=item.get("horas_pedagogicas_max", item.get("horas_hp_max", 0)),  # Backward compatibility
                no_disponible={dia: set(bloques) for dia, bloques in item["no_disponible"].items()},
                cursos_asignados=item.get("cursos_asignados", [])
            )
            docentes.append(docente)
        return docentes

    def guardar_asignaturas(self, asignaturas: List[Asignatura]):
        """Guarda la lista de asignaturas en JSON"""
        data = []
        for asignatura in asignaturas:
            data.append({
                "nombre": asignatura.nombre,
                "descripcion": asignatura.descripcion
            })
        with open(self.asignaturas_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def cargar_asignaturas(self) -> List[Asignatura]:
        """Carga la lista de asignaturas desde JSON"""
        if not os.path.exists(self.asignaturas_file):
            return []
        with open(self.asignaturas_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        asignaturas = []
        for item in data:
            asignatura = Asignatura(
                nombre=item["nombre"],
                descripcion=item.get("descripcion", "")
            )
            asignaturas.append(asignatura)
        return asignaturas

    def guardar_cursos(self, cursos: List[Curso]):
        """Guarda la lista de cursos en JSON"""
        data = []
        for curso in cursos:
            data.append({
                "nombre": curso.nombre,
                "nivel": curso.nivel,
                "grado": curso.grado,
                "letra": curso.letra,
                "asignaturas_horas": curso.asignaturas_horas,
                "recreos": curso.recreos,
                "horario_inicio": curso.horario_inicio,
                "horario_fin": curso.horario_fin
            })
        with open(self.cursos_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def cargar_cursos(self) -> List[Curso]:
        """Carga la lista de cursos desde JSON"""
        if not os.path.exists(self.cursos_file):
            return []
        with open(self.cursos_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        cursos = []
        for item in data:
            curso = Curso(
                nombre=item["nombre"],
                nivel=item.get("nivel", "Básica"),
                grado=item.get("grado", 1),
                letra=item.get("letra", "A"),
                asignaturas_horas=item.get("asignaturas_horas", {}),
                recreos=item["recreos"],
                horario_inicio=item.get("horario_inicio", "08:00"),
                horario_fin=item.get("horario_fin", "17:30")
            )
            cursos.append(curso)
        return cursos

    def guardar_horario(self, curso: str, horario: Dict[str, Dict[str, str]]):
        """
        Guarda el horario generado para un curso
        horario: {dia: {bloque: "Asignatura - Docente"}}
        """
        # Cargar horarios existentes
        data = {}
        if os.path.exists(self.horarios_file):
            with open(self.horarios_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        
        # Actualizar con el nuevo horario
        data[curso] = horario
        
        with open(self.horarios_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def cargar_horario(self, curso: str) -> Dict[str, Dict[str, str]]:
        """Carga el horario de un curso"""
        if not os.path.exists(self.horarios_file):
            return {}
        with open(self.horarios_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get(curso, {})