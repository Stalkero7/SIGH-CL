"""
SchedulerEngine: Motor de generación de horarios usando backtracking con prioridades
"""

import pandas as pd
from typing import List, Dict, Set, Optional
from .config_manager import Docente, Asignatura, Curso, DIAS_SEMANA, generar_bloques_horarios, HORARIO_INICIO, HORARIO_FIN, es_recreo, DURACION_HP_MINUTOS

class SchedulerEngine:
    def __init__(self):
        pass  # Los bloques se generan por curso ahora

    def generar_bloques_horarios_curso(self, curso: Curso) -> List[str]:
        """Genera bloques horários para un curso específico"""
        return generar_bloques_horarios(curso.horario_inicio, curso.horario_fin)

    def generar_bloques_dobles_curso(self, curso: Curso) -> List[List[str]]:
        """Genera bloques de 90 minutos para un curso específico"""
        bloques = self.generar_bloques_horarios_curso(curso)
        bloques_dobles = []
        for i in range(len(bloques) - 1):
            bloque1 = bloques[i]
            bloque2 = bloques[i + 1]
            # Verificar si son consecutivos
            hora1_fin = bloque1.split('-')[1]
            hora2_inicio = bloque2.split('-')[0]
            if hora1_fin == hora2_inicio:
                bloques_dobles.append([bloque1, bloque2])
        return bloques_dobles

    def generar_horario(self, curso: Curso, docentes: List[Docente], asignaturas_base: List[Asignatura]) -> Dict[str, Dict[str, str]]:
        """
        Genera horario para un curso usando backtracking con prioridades
        Retorna: {dia: {bloque: "Asignatura - Docente"}}
        """
        # Generar bloques para este curso
        bloques = self.generar_bloques_horarios_curso(curso)
        bloques_dobles = self.generar_bloques_dobles_curso(curso)

        # Crear estructura para tracking de asignaciones
        horario = {dia: {} for dia in DIAS_SEMANA}
        asignaciones_docente = {d.nombre: 0 for d in docentes}  # HP asignadas por docente
        asignaciones_asignatura = {nombre: 0 for nombre in curso.asignaturas_horas.keys()}  # HP asignadas por asignatura
        asignaciones_dia_asignatura = {dia: {nombre: 0 for nombre in curso.asignaturas_horas.keys()} for dia in DIAS_SEMANA}  # Para límite de 4 por día

        # Función auxiliar para verificar si se puede asignar sin violar consecutivos
        def puede_asignar_sin_consecutivos(dia: str, bloque: str, asignatura: str, horario_dia: Dict[str, str]) -> bool:
            """Verifica que no haya más de 2 bloques consecutivos de la misma asignatura"""
            if not horario_dia:
                return True
            
            # Encontrar el índice del bloque actual
            try:
                idx = bloques.index(bloque)
            except ValueError:
                return True
            
            # Verificar bloques anteriores consecutivos
            consecutivos = 0
            for i in range(max(0, idx-2), idx):
                bloque_ant = bloques[i] if i < len(bloques) else None
                if bloque_ant and horario_dia.get(bloque_ant, "").startswith(asignatura):
                    consecutivos += 1
                    if consecutivos >= 2:
                        return False
                else:
                    consecutivos = 0
            
            return True

        # Intentar asignar bloques dobles primero (prioridad)
        for bloque_doble in bloques_dobles:
            for asignatura_nombre, horas_requeridas in curso.asignaturas_horas.items():
                if asignaciones_asignatura[asignatura_nombre] >= horas_requeridas:
                    continue
                
                docente = self.encontrar_docente_disponible(asignatura_nombre, docentes, asignaciones_docente)
                if docente:
                    # Intentar asignar en cada día
                    for dia in DIAS_SEMANA:
                        if (asignaciones_dia_asignatura[dia][asignatura_nombre] + 2 <= 4 and 
                            self.puede_asignar_bloque_doble(dia, bloque_doble, docente, curso.recreos, horario) and
                            puede_asignar_sin_consecutivos(dia, bloque_doble[0], asignatura_nombre, horario[dia]) and
                            puede_asignar_sin_consecutivos(dia, bloque_doble[1], asignatura_nombre, horario[dia])):
                            
                            # Asignar el bloque doble
                            for bloque in bloque_doble:
                                horario[dia][bloque] = f"{asignatura_nombre} - {docente.nombre}"
                            asignaciones_docente[docente.nombre] += 2
                            asignaciones_asignatura[asignatura_nombre] += 2
                            asignaciones_dia_asignatura[dia][asignatura_nombre] += 2
                            break

        # Asignar bloques individuales restantes
        for asignatura_nombre, horas_requeridas in curso.asignaturas_horas.items():
            horas_faltantes = horas_requeridas - asignaciones_asignatura[asignatura_nombre]
            for _ in range(horas_faltantes):
                asignado = False
                for dia in DIAS_SEMANA:
                    if asignaciones_dia_asignatura[dia][asignatura_nombre] >= 4:
                        continue
                    for bloque in bloques:
                        if bloque in horario[dia]:
                            continue
                        if es_recreo(bloque, curso.recreos):
                            continue
                        if not puede_asignar_sin_consecutivos(dia, bloque, asignatura_nombre, horario[dia]):
                            continue
                            
                        docente = self.encontrar_docente_disponible(asignatura_nombre, docentes, asignaciones_docente)
                        if docente and bloque not in docente.no_disponible.get(dia, set()):
                            horario[dia][bloque] = f"{asignatura_nombre} - {docente.nombre}"
                            asignaciones_docente[docente.nombre] += 1
                        else:
                            horario[dia][bloque] = asignatura_nombre
                        asignaciones_asignatura[asignatura_nombre] += 1
                        asignaciones_dia_asignatura[dia][asignatura_nombre] += 1
                        asignado = True
                        break
                    if asignado:
                        break

        return horario

    def generar_horarios_todos_cursos(self, cursos: List[Curso], docentes: List[Docente], asignaturas_base: List[Asignatura]) -> Dict[str, Dict[str, Dict[str, str]]]:
        """
        Genera horarios para todos los cursos simultáneamente para evitar conflictos de docentes
        Retorna: {curso.nombre: {dia: {bloque: "Asignatura - Docente"}}}
        """
        # Crear estructura para tracking global de asignaciones
        horarios = {curso.nombre: {dia: {} for dia in DIAS_SEMANA} for curso in cursos}
        asignaciones_docente_global = {d.nombre: 0 for d in docentes}  # HP asignadas por docente globalmente
        asignaciones_docente_por_curso = {curso.nombre: {d.nombre: 0 for d in docentes} for curso in cursos}  # HP por docente por curso
        
        # Para cada curso, generar sus bloques
        bloques_por_curso = {curso.nombre: self.generar_bloques_horarios_curso(curso) for curso in cursos}
        bloques_dobles_por_curso = {curso.nombre: self.generar_bloques_dobles_curso(curso) for curso in cursos}
        
        # Tracking por asignatura por curso
        asignaciones_asignatura_por_curso = {curso.nombre: {nombre: 0 for nombre in curso.asignaturas_horas.keys()} for curso in cursos}
        asignaciones_dia_asignatura_por_curso = {curso.nombre: {dia: {nombre: 0 for nombre in curso.asignaturas_horas.keys()} for dia in DIAS_SEMANA} for curso in cursos}
        
        # Función auxiliar para verificar consecutivos (igual que en generar_horario)
        def puede_asignar_sin_consecutivos(curso: Curso, dia: str, bloque: str, asignatura: str, horario_dia: Dict[str, str]) -> bool:
            """Verifica que no haya más de 2 bloques consecutivos de la misma asignatura"""
            if not horario_dia:
                return True
                
            bloques = bloques_por_curso[curso.nombre]
            try:
                idx = bloques.index(bloque)
            except ValueError:
                return True
            
            consecutivos = 0
            for i in range(max(0, idx-2), idx):
                bloque_ant = bloques[i] if i < len(bloques) else None
                if bloque_ant and horario_dia.get(bloque_ant, "").startswith(asignatura):
                    consecutivos += 1
                    if consecutivos >= 2:
                        return False
                else:
                    consecutivos = 0
            
            return True

        # Función auxiliar para verificar conflictos globales de tiempo
        def docente_disponible_en_bloque(docente: Docente, dia: str, bloque: str) -> bool:
            """Verifica si un docente está disponible en un bloque específico de tiempo"""
            # Verificar indisponibilidad declarada
            if bloque in docente.no_disponible.get(dia, set()):
                return False
            
            # Verificar si ya está asignado en este bloque en cualquier curso
            for curso_horario in horarios.values():
                if curso_horario[dia].get(bloque):
                    asignacion = curso_horario[dia][bloque]
                    if docente.nombre in asignacion:
                        return False
            
            return True

        # Asignar bloques dobles primero (prioridad) para todos los cursos
        for curso in cursos:
            for bloque_doble in bloques_dobles_por_curso[curso.nombre]:
                for asignatura_nombre, horas_requeridas in curso.asignaturas_horas.items():
                    if asignaciones_asignatura_por_curso[curso.nombre][asignatura_nombre] >= horas_requeridas:
                        continue
                    
                    docente = self.encontrar_docente_disponible(asignatura_nombre, docentes, asignaciones_docente_global)
                    if docente and asignaciones_docente_por_curso[curso.nombre][docente.nombre] < docente.horas_pedagogicas_max:
                        # Intentar asignar en cada día
                        for dia in DIAS_SEMANA:
                            # Verificar que el docente esté disponible en ambos bloques del doble
                            disponible_bloque1 = docente_disponible_en_bloque(docente, dia, bloque_doble[0])
                            disponible_bloque2 = docente_disponible_en_bloque(docente, dia, bloque_doble[1])
                            
                            if (asignaciones_dia_asignatura_por_curso[curso.nombre][dia][asignatura_nombre] + 2 <= 4 and 
                                self.puede_asignar_bloque_doble(dia, bloque_doble, docente, curso.recreos, horarios[curso.nombre]) and
                                puede_asignar_sin_consecutivos(curso, dia, bloque_doble[0], asignatura_nombre, horarios[curso.nombre][dia]) and
                                puede_asignar_sin_consecutivos(curso, dia, bloque_doble[1], asignatura_nombre, horarios[curso.nombre][dia]) and
                                disponible_bloque1 and disponible_bloque2):
                                
                                # Asignar el bloque doble
                                for bloque in bloque_doble:
                                    horarios[curso.nombre][dia][bloque] = f"{asignatura_nombre} - {docente.nombre}"
                                asignaciones_docente_global[docente.nombre] += 2
                                asignaciones_docente_por_curso[curso.nombre][docente.nombre] += 2
                                asignaciones_asignatura_por_curso[curso.nombre][asignatura_nombre] += 2
                                asignaciones_dia_asignatura_por_curso[curso.nombre][dia][asignatura_nombre] += 2
                                break

        # Asignar bloques individuales restantes para todos los cursos
        for curso in cursos:
            for asignatura_nombre, horas_requeridas in curso.asignaturas_horas.items():
                horas_faltantes = horas_requeridas - asignaciones_asignatura_por_curso[curso.nombre][asignatura_nombre]
                for _ in range(horas_faltantes):
                    asignado = False
                    for dia in DIAS_SEMANA:
                        if asignaciones_dia_asignatura_por_curso[curso.nombre][dia][asignatura_nombre] >= 4:
                            continue
                        for bloque in bloques_por_curso[curso.nombre]:
                            if bloque in horarios[curso.nombre][dia]:
                                continue
                            if es_recreo(bloque, curso.recreos):
                                continue
                            if not puede_asignar_sin_consecutivos(curso, dia, bloque, asignatura_nombre, horarios[curso.nombre][dia]):
                                continue
                                
                            docente = self.encontrar_docente_disponible(asignatura_nombre, docentes, asignaciones_docente_global)
                            if docente and asignaciones_docente_por_curso[curso.nombre][docente.nombre] < docente.horas_pedagogicas_max and docente_disponible_en_bloque(docente, dia, bloque):
                                horarios[curso.nombre][dia][bloque] = f"{asignatura_nombre} - {docente.nombre}"
                                asignaciones_docente_global[docente.nombre] += 1
                                asignaciones_docente_por_curso[curso.nombre][docente.nombre] += 1
                            else:
                                horarios[curso.nombre][dia][bloque] = asignatura_nombre
                            asignaciones_asignatura_por_curso[curso.nombre][asignatura_nombre] += 1
                            asignaciones_dia_asignatura_por_curso[curso.nombre][dia][asignatura_nombre] += 1
                            asignado = True
                            break
                        if asignado:
                            break

        return horarios

    def puede_asignar_bloque_doble(self, dia: str, bloque_doble: List[str], docente: Docente, recreos: List[str], horario: Dict[str, Dict[str, str]]) -> bool:
        """Verifica si se puede asignar un bloque doble en un día"""
        for bloque in bloque_doble:
            if bloque in docente.no_disponible.get(dia, set()):
                return False
            if es_recreo(bloque, recreos):
                return False
            if bloque in horario[dia]:
                return False
        return True

    def encontrar_docente_disponible(self, asignatura: str, docentes: List[Docente], asignaciones_docente: Dict[str, int]) -> Optional[Docente]:
        """Encuentra un docente disponible que imparta la asignatura y tenga capacidad"""
        for docente in docentes:
            if asignatura not in docente.asignaturas:
                continue
            if asignaciones_docente[docente.nombre] >= docente.horas_pedagogicas_max:
                continue
            return docente
        return None

    def obtener_bloques_ordenados(self, curso: Curso) -> List[str]:
        """Obtiene todos los bloques de tiempo ordenados por hora, incluyendo recreos"""
        bloques_clase = self.generar_bloques_horarios_curso(curso)
        todos_bloques = set(bloques_clase)
        for recreo in curso.recreos:
            todos_bloques.add(recreo)
        from datetime import datetime
        return sorted(todos_bloques, key=lambda b: datetime.strptime(b.split('-')[0], "%H:%M"))

    def exportar_a_excel(self, curso: Curso, horario: Dict[str, Dict[str, str]], directorio: str = "."):
        """Exporta el horario a un archivo Excel usando pandas"""
        import os
        bloques_ordenados = self.obtener_bloques_ordenados(curso)
        
        data = []
        for dia in DIAS_SEMANA:
            for bloque in bloques_ordenados:
                asignacion = horario.get(dia, {}).get(bloque, "")
                if es_recreo(bloque, curso.recreos):
                    data.append({
                        "Día": dia,
                        "Hora (Bloque)": bloque,
                        "Asignatura": "Recreo",
                        "Profesor": ""
                    })
                elif asignacion:
                    if " - " in asignacion:
                        asignatura, docente = asignacion.split(" - ")
                    else:
                        asignatura = asignacion
                        docente = ""
                    data.append({
                        "Día": dia,
                        "Hora (Bloque)": bloque,
                        "Asignatura": asignatura,
                        "Profesor": docente
                    })
                else:
                    data.append({
                        "Día": dia,
                        "Hora (Bloque)": bloque,
                        "Asignatura": "Sin asignatura",
                        "Profesor": ""
                    })

        df = pd.DataFrame(data)
        ruta_completa = os.path.join(directorio, f"{curso.nombre}.xlsx")
        df.to_excel(ruta_completa, index=False)