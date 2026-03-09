"""
GUI_Manager: Interfaz gráfica con Tkinter para el sistema SIGH-CL
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import List, Dict, Set, Callable
from .config_manager import Docente, Asignatura, Curso, DIAS_SEMANA, generar_bloques_horarios, HORARIO_INICIO, HORARIO_FIN

class GUIManager:
    def __init__(self, root: tk.Tk, data_manager, scheduler_engine):
        self.root = root
        self.data_manager = data_manager
        self.scheduler_engine = scheduler_engine
        self.docentes: List[Docente] = []
        self.asignaturas: List[Asignatura] = []
        self.cursos: List[Curso] = []

        self.setup_ui()

    def setup_ui(self):
        self.root.title("SIGH-CL - Sistema de Horarios Escolares")
        self.root.geometry("800x600")

        # Menú principal
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Pestañas
        self.tab_docentes = ttk.Frame(self.notebook)
        self.tab_cursos = ttk.Frame(self.notebook)
        self.tab_horarios = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_docentes, text="Docentes")
        self.notebook.add(self.tab_cursos, text="Cursos y Asignaturas")
        self.notebook.add(self.tab_horarios, text="Generar Horarios")

        self.setup_tab_docentes()
        self.setup_tab_cursos()
        self.setup_tab_horarios()

        # Cargar datos existentes
        self.cargar_datos()

    def setup_tab_docentes(self):
        # Frame para lista de docentes
        frame_lista = ttk.LabelFrame(self.tab_docentes, text="Docentes Registrados")
        frame_lista.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.tree_docentes = ttk.Treeview(frame_lista, columns=("Nombre", "Asignaturas", "HC", "HP Max"), show="headings")
        self.tree_docentes.heading("Nombre", text="Nombre")
        self.tree_docentes.heading("Asignaturas", text="Asignaturas")
        self.tree_docentes.heading("HC", text="Horas Contrato")
        self.tree_docentes.heading("HP Max", text="HP Máximas")
        self.tree_docentes.pack(fill=tk.BOTH, expand=True)

        # Frame para botones
        frame_botones = ttk.Frame(self.tab_docentes)
        frame_botones.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(frame_botones, text="Agregar Docente", command=self.agregar_docente).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Editar Disponibilidad", command=self.editar_disponibilidad).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Eliminar Docente", command=self.eliminar_docente).pack(side=tk.LEFT, padx=5)

    def setup_tab_cursos(self):
        # Frame para cursos
        frame_cursos = ttk.LabelFrame(self.tab_cursos, text="Cursos y Asignaturas")
        frame_cursos.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.tree_cursos = ttk.Treeview(frame_cursos, columns=(), show="tree")
        self.tree_cursos.pack(fill=tk.BOTH, expand=True)

        # Frame para botones cursos
        frame_botones_cursos = ttk.Frame(self.tab_cursos)
        frame_botones_cursos.pack(fill=tk.X, padx=5, pady=5)

        ttk.Button(frame_botones_cursos, text="Agregar Curso", command=self.agregar_curso).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones_cursos, text="Editar Curso", command=self.editar_curso).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones_cursos, text="Gestionar Asignaturas", command=self.agregar_asignatura).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones_cursos, text="Eliminar Curso", command=self.eliminar_curso).pack(side=tk.LEFT, padx=5)

    def setup_tab_horarios(self):
        frame_generar = ttk.LabelFrame(self.tab_horarios, text="Generar Horarios")
        frame_generar.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        ttk.Button(frame_generar, text="Generar Horarios para Todos los Cursos", command=self.generar_horario).pack(pady=10)

        # Frame para selección de cursos para exportar
        frame_exportar = ttk.LabelFrame(frame_generar, text="Exportar Horarios a Excel")
        frame_exportar.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        ttk.Label(frame_exportar, text="Seleccionar Cursos:").pack(pady=5)
        self.listbox_cursos = tk.Listbox(frame_exportar, selectmode=tk.MULTIPLE, height=8)
        self.listbox_cursos.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Botones para selección
        frame_botones_sel = ttk.Frame(frame_exportar)
        frame_botones_sel.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(frame_botones_sel, text="Seleccionar Todos", command=self.seleccionar_todos_cursos).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones_sel, text="Deseleccionar Todos", command=self.deseleccionar_todos_cursos).pack(side=tk.LEFT, padx=5)

        ttk.Button(frame_exportar, text="Exportar Seleccionados a Excel", command=self.exportar_excel).pack(pady=5)

        # Área de texto para mostrar resultados
        self.text_resultados = tk.Text(frame_generar, height=10)
        self.text_resultados.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

    def cargar_datos(self):
        self.docentes = self.data_manager.cargar_docentes()
        self.asignaturas = self.data_manager.cargar_asignaturas()
        self.cursos = self.data_manager.cargar_cursos()
        self.actualizar_lista_docentes()
        self.actualizar_lista_cursos()
        self.actualizar_combo_cursos()

    def actualizar_lista_docentes(self):
        for item in self.tree_docentes.get_children():
            self.tree_docentes.delete(item)
        for docente in self.docentes:
            asignaturas_str = ", ".join(docente.asignaturas)
            self.tree_docentes.insert("", tk.END, values=(docente.nombre, asignaturas_str, "", docente.horas_pedagogicas_max))

    def actualizar_lista_cursos(self):
        for item in self.tree_cursos.get_children():
            self.tree_cursos.delete(item)
        for curso in self.cursos:
            curso_item = self.tree_cursos.insert("", tk.END, text=f"{curso.nombre} ({curso.nivel} {curso.grado}° {curso.letra})")
            for asignatura, horas in curso.asignaturas_horas.items():
                self.tree_cursos.insert(curso_item, tk.END, text=f"{asignatura} ({horas} horas)")

    def actualizar_combo_cursos(self):
        self.listbox_cursos.delete(0, tk.END)
        for curso in self.cursos:
            self.listbox_cursos.insert(tk.END, curso.nombre)

    def seleccionar_todos_cursos(self):
        self.listbox_cursos.select_set(0, tk.END)

    def deseleccionar_todos_cursos(self):
        self.listbox_cursos.selection_clear(0, tk.END)

    def agregar_docente(self):
        dialog = DialogoDocente(self.root, self.asignaturas)
        if dialog.result:
            nombre, asignaturas_seleccionadas, hc = dialog.result
            from .config_manager import calcular_max_hp
            hp_max = calcular_max_hp(hc)
            docente = Docente(
                nombre=nombre,
                asignaturas=asignaturas_seleccionadas,
                horas_pedagogicas_max=hp_max,
                no_disponible={dia: set() for dia in DIAS_SEMANA}
            )
            self.docentes.append(docente)
            self.data_manager.guardar_docentes(self.docentes)
            self.actualizar_lista_docentes()

    def editar_disponibilidad(self):
        selected = self.tree_docentes.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un docente")
            return
        item = self.tree_docentes.item(selected[0])
        nombre = item['values'][0]
        docente = next(d for d in self.docentes if d.nombre == nombre)

        dialog = DialogoDisponibilidad(self.root, docente)
        if dialog.result:
            docente.no_disponible = dialog.result
            self.data_manager.guardar_docentes(self.docentes)

    def eliminar_docente(self):
        selected = self.tree_docentes.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un docente")
            return
        if messagebox.askyesno("Confirmar", "¿Eliminar docente?"):
            item = self.tree_docentes.item(selected[0])
            nombre = item['values'][0]
            self.docentes = [d for d in self.docentes if d.nombre != nombre]
            self.data_manager.guardar_docentes(self.docentes)
            self.actualizar_lista_docentes()

    def agregar_curso(self):
        dialog = DialogoAgregarCurso(self.root)
        if dialog.result:
            nivel, grado, letra = dialog.result
            nombre = f"{grado}° {nivel[0]}{letra}"  # Ej: 1° BA, 2° MA
            from .config_manager import obtener_asignaturas_por_grado
            asignaturas_horas = obtener_asignaturas_por_grado(nivel, grado)
            curso = Curso(
                nombre=nombre,
                nivel=nivel,
                grado=grado,
                letra=letra,
                asignaturas_horas=asignaturas_horas,
                recreos=["10:00-10:15", "12:00-12:45", "15:00-15:15"],
                horario_inicio="08:00",
                horario_fin="17:30"
            )
            self.cursos.append(curso)
            self.data_manager.guardar_cursos(self.cursos)
            self.actualizar_lista_cursos()
            self.actualizar_combo_cursos()

    def editar_curso(self):
        selected = self.tree_cursos.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un curso")
            return
        item_id = selected[0]
        if self.tree_cursos.get_children(item_id):
            # Es un curso
            item = self.tree_cursos.item(item_id)
            curso_nombre = item['text'].split(' (')[0]
            curso = next(c for c in self.cursos if c.nombre == curso_nombre)

            dialog = DialogoEditarCurso(self.root, curso)
            if dialog.result:
                curso.recreos = dialog.result["recreos"]
                curso.horario_inicio = dialog.result["horario_inicio"]
                curso.horario_fin = dialog.result["horario_fin"]
                self.data_manager.guardar_cursos(self.cursos)
                self.actualizar_lista_cursos()
        else:
            messagebox.showwarning("Advertencia", "Seleccione un curso, no una asignatura")

    def agregar_asignatura(self):
        selected = self.tree_cursos.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un curso")
            return
        item_id = selected[0]
        if self.tree_cursos.get_children(item_id):
            # Es un curso
            item = self.tree_cursos.item(item_id)
            curso_nombre = item['text'].split(' (')[0]
            curso = next(c for c in self.cursos if c.nombre == curso_nombre)

            dialog = DialogoGestionarAsignaturas(self.root, curso)
            if dialog.result:
                # dialog.result is a dict of changes: {'add': [(asig, horas)], 'remove': [asig]}
                for asig, horas in dialog.result.get('add', []):
                    if not any(a.nombre == asig for a in self.asignaturas):
                        asignatura = Asignatura(nombre=asig)
                        self.asignaturas.append(asignatura)
                        self.data_manager.guardar_asignaturas(self.asignaturas)
                    curso.asignaturas_horas[asig] = horas
                for asig in dialog.result.get('remove', []):
                    if asig in curso.asignaturas_horas:
                        del curso.asignaturas_horas[asig]
                self.data_manager.guardar_cursos(self.cursos)
                self.actualizar_lista_cursos()
        else:
            messagebox.showwarning("Advertencia", "Seleccione un curso, no una asignatura")

    def eliminar_curso(self):
        selected = self.tree_cursos.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un curso")
            return
        item_id = selected[0]
        if self.tree_cursos.get_children(item_id):
            # Es un curso
            item = self.tree_cursos.item(item_id)
            curso_nombre = item['text'].split(' (')[0]
            if messagebox.askyesno("Confirmar", f"¿Eliminar el curso {curso_nombre}?"):
                self.cursos = [c for c in self.cursos if c.nombre != curso_nombre]
                self.data_manager.guardar_cursos(self.cursos)
                self.actualizar_lista_cursos()
                self.actualizar_combo_cursos()
        else:
            messagebox.showwarning("Advertencia", "Seleccione un curso, no una asignatura")

    def generar_horario(self):
        if not self.cursos:
            messagebox.showwarning("Advertencia", "No hay cursos registrados")
            return

        try:
            # Generar horarios para todos los cursos simultáneamente
            horarios = self.scheduler_engine.generar_horarios_todos_cursos(self.cursos, self.docentes, self.asignaturas)
            
            # Verificar si se generaron horarios para cada curso
            for curso in self.cursos:
                h = horarios.get(curso.nombre, {})
                if not any(any(bloques.values()) for bloques in h.values()):
                    messagebox.showwarning("Advertencia", f"No se pudo generar horario completo para {curso.nombre}. Verifique que hay docentes disponibles para todas las asignaturas requeridas.")
            
            # Guardar todos los horarios
            for curso_nombre, horario in horarios.items():
                self.data_manager.guardar_horario(curso_nombre, horario)
            
            # Mostrar todos los horarios
            self.mostrar_todos_horarios(horarios)
            messagebox.showinfo("Éxito", "Horarios generados correctamente para todos los cursos")
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar horarios: {str(e)}")

    def mostrar_horario(self, horario):
        self.text_resultados.delete(1.0, tk.END)
        for dia, bloques in horario.items():
            self.text_resultados.insert(tk.END, f"\n{dia}:\n")
            for bloque, asignacion in bloques.items():
                self.text_resultados.insert(tk.END, f"  {bloque}: {asignacion}\n")

    def mostrar_todos_horarios(self, horarios: Dict[str, Dict[str, Dict[str, str]]]):
        """Muestra los horarios de todos los cursos"""
        from .config_manager import es_recreo
        self.text_resultados.delete(1.0, tk.END)
        
        for curso in self.cursos:
            horario = horarios.get(curso.nombre, {})
            self.text_resultados.insert(tk.END, f"\n{'='*50}\nHORARIO: {curso.nombre}\n{'='*50}\n")
            
            bloques_ordenados = self.scheduler_engine.obtener_bloques_ordenados(curso)
            
            for dia in DIAS_SEMANA:
                self.text_resultados.insert(tk.END, f"\n{dia}:\n")
                for bloque in bloques_ordenados:
                    asignacion = horario.get(dia, {}).get(bloque, "")
                    if es_recreo(bloque, curso.recreos):
                        self.text_resultados.insert(tk.END, f"  {bloque}: Recreo\n")
                    elif asignacion:
                        self.text_resultados.insert(tk.END, f"  {bloque}: {asignacion}\n")
                    else:
                        self.text_resultados.insert(tk.END, f"  {bloque}: Sin asignatura\n")

    def exportar_excel(self):
        seleccionados = self.listbox_cursos.curselection()
        if not seleccionados:
            messagebox.showwarning("Advertencia", "Seleccione al menos un curso")
            return

        # Pedir directorio de destino
        directorio = filedialog.askdirectory(title="Seleccionar carpeta para guardar los archivos Excel")
        if not directorio:
            return  # Usuario canceló

        cursos_seleccionados = [self.cursos[i] for i in seleccionados]
        horarios_exportados = []
        horarios_vacios = []

        for curso in cursos_seleccionados:
            horario = self.data_manager.cargar_horario(curso.nombre)
            try:
                self.scheduler_engine.exportar_a_excel(curso, horario, directorio)
                if any(any(bloques.values()) for bloques in horario.values()):
                    horarios_exportados.append(curso.nombre)
                else:
                    horarios_vacios.append(curso.nombre)
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar {curso.nombre}: {str(e)}")
                return

        mensaje = f"Horarios exportados a {directorio}"
        if horarios_exportados:
            mensaje += f"\nCon datos: {', '.join(horarios_exportados)}"
        if horarios_vacios:
            mensaje += f"\nVacíos: {', '.join(horarios_vacios)}"
        messagebox.showinfo("Éxito", mensaje)


class DialogoDocente(tk.Toplevel):
    def __init__(self, parent, asignaturas_disponibles):
        super().__init__(parent)
        self.title("Agregar Docente")
        self.result = None
        self.asignaturas_disponibles = asignaturas_disponibles

        ttk.Label(self, text="Nombre:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_nombre = ttk.Entry(self)
        self.entry_nombre.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self, text="Horas Cronológicas de Contrato:").grid(row=1, column=0, padx=5, pady=5)
        self.entry_hc = ttk.Entry(self)
        self.entry_hc.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self, text="Asignaturas:").grid(row=2, column=0, padx=5, pady=5)
        self.listbox_asignaturas = tk.Listbox(self, selectmode=tk.MULTIPLE, height=8)
        for asignatura in asignaturas_disponibles:
            self.listbox_asignaturas.insert(tk.END, asignatura.nombre)
        self.listbox_asignaturas.grid(row=2, column=1, rowspan=3, padx=5, pady=5)

        # Botones para selección rápida
        frame_botones = ttk.Frame(self)
        frame_botones.grid(row=2, column=2, rowspan=3, padx=5, pady=5)
        ttk.Button(frame_botones, text="Seleccionar Básica", command=self.seleccionar_basica).pack(fill=tk.X, pady=2)
        ttk.Button(frame_botones, text="Seleccionar Media", command=self.seleccionar_media).pack(fill=tk.X, pady=2)
        ttk.Button(frame_botones, text="Deseleccionar Todas", command=self.deseleccionar_todas).pack(fill=tk.X, pady=2)

        ttk.Button(self, text="Aceptar", command=self.aceptar).grid(row=5, column=0, padx=5, pady=5)
        ttk.Button(self, text="Cancelar", command=self.cancelar).grid(row=5, column=1, padx=5, pady=5)

        self.transient(parent)
        self.grab_set()
        parent.wait_window(self)

    def seleccionar_basica(self):
        from .config_manager import CURRICULUM_BASICA
        asignaturas_basicas = set()
        for grades in CURRICULUM_BASICA.values():
            asignaturas_basicas.update(grades.keys())
        self.seleccionar_asignaturas(asignaturas_basicas)

    def seleccionar_media(self):
        from .config_manager import CURRICULUM_MEDIA
        asignaturas_medias = set()
        for grades in CURRICULUM_MEDIA.values():
            asignaturas_medias.update(grades.keys())
        self.seleccionar_asignaturas(asignaturas_medias)

    def seleccionar_asignaturas(self, asignaturas_set):
        self.listbox_asignaturas.selection_clear(0, tk.END)
        for i, asignatura in enumerate(self.asignaturas_disponibles):
            if asignatura.nombre in asignaturas_set:
                self.listbox_asignaturas.selection_set(i)

    def deseleccionar_todas(self):
        self.listbox_asignaturas.selection_clear(0, tk.END)

    def aceptar(self):
        nombre = self.entry_nombre.get()
        try:
            hc = int(self.entry_hc.get())
            if hc <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Horas deben ser un número positivo")
            return
        seleccionados = self.listbox_asignaturas.curselection()
        asignaturas = [self.listbox_asignaturas.get(i) for i in seleccionados]
        if nombre and asignaturas:
            self.result = (nombre, asignaturas, hc)
            self.destroy()
        else:
            messagebox.showerror("Error", "Complete todos los campos")

    def cancelar(self):
        self.destroy()

class DialogoAgregarCurso(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Agregar Nuevo Curso")
        self.result = None

        ttk.Label(self, text="Nivel:").grid(row=0, column=0, padx=5, pady=5)
        self.var_nivel = tk.StringVar(value="Básica")
        ttk.Radiobutton(self, text="Básica", variable=self.var_nivel, value="Básica", command=self.actualizar_grados).grid(row=0, column=1, padx=5, pady=5)
        ttk.Radiobutton(self, text="Media", variable=self.var_nivel, value="Media", command=self.actualizar_grados).grid(row=0, column=2, padx=5, pady=5)

        ttk.Label(self, text="Grado:").grid(row=1, column=0, padx=5, pady=5)
        self.combo_grado = ttk.Combobox(self, state="readonly")
        self.combo_grado.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self, text="Letra:").grid(row=2, column=0, padx=5, pady=5)
        self.entry_letra = ttk.Entry(self)
        self.entry_letra.insert(0, "A")
        self.entry_letra.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(self, text="Aceptar", command=self.aceptar).grid(row=3, column=0, padx=5, pady=5)
        ttk.Button(self, text="Cancelar", command=self.cancelar).grid(row=3, column=1, padx=5, pady=5)

        self.actualizar_grados()
        self.transient(parent)
        self.grab_set()
        parent.wait_window(self)

    def actualizar_grados(self):
        nivel = self.var_nivel.get()
        if nivel == "Básica":
            grados = [str(i) for i in range(1, 9)]
        else:
            grados = [str(i) for i in range(1, 5)]
        self.combo_grado['values'] = grados
        self.combo_grado.set(grados[0] if grados else "")

    def aceptar(self):
        nivel = self.var_nivel.get()
        grado_str = self.combo_grado.get()
        letra = self.entry_letra.get().strip().upper()
        if not grado_str or not letra:
            messagebox.showerror("Error", "Complete todos los campos")
            return
        if len(letra) != 1 or not letra.isalpha():
            messagebox.showerror("Error", "La letra debe ser una sola letra del alfabeto")
            return
        try:
            grado = int(grado_str)
        except ValueError:
            messagebox.showerror("Error", "Grado debe ser un número")
            return
        self.result = (nivel, grado, letra)
        self.destroy()

    def cancelar(self):
        self.destroy()

class DialogoAsignatura(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Agregar Asignatura")
        self.result = None

        ttk.Label(self, text="Nombre:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_nombre = ttk.Entry(self)
        self.entry_nombre.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self, text="Horas Semanales Requeridas:").grid(row=1, column=0, padx=5, pady=5)
        self.entry_horas = ttk.Entry(self)
        self.entry_horas.grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(self, text="Aceptar", command=self.aceptar).grid(row=2, column=0, padx=5, pady=5)
        ttk.Button(self, text="Cancelar", command=self.cancelar).grid(row=2, column=1, padx=5, pady=5)

        self.transient(parent)
        self.grab_set()
        parent.wait_window(self)

    def aceptar(self):
        nombre = self.entry_nombre.get()
        try:
            horas = int(self.entry_horas.get())
        except ValueError:
            messagebox.showerror("Error", "Horas deben ser un número")
            return
        if nombre:
            self.result = (nombre, horas)
            self.destroy()
        else:
            messagebox.showerror("Error", "Complete el nombre")

    def cancelar(self):
        self.destroy()


class DialogoDisponibilidad(tk.Toplevel):
    def __init__(self, parent, docente: Docente):
        super().__init__(parent)
        self.title(f"Disponibilidad - {docente.nombre}")
        self.result = docente.no_disponible.copy()
        self.bloques = generar_bloques_horarios(HORARIO_INICIO, HORARIO_FIN)

        self.setup_ui()

        self.transient(parent)
        self.grab_set()
        parent.wait_window(self)

    def setup_ui(self):
        # Crear matriz de botones
        for i, dia in enumerate(DIAS_SEMANA):
            ttk.Label(self, text=dia).grid(row=0, column=i+1, padx=5, pady=5)

        for j, bloque in enumerate(self.bloques):
            ttk.Label(self, text=bloque).grid(row=j+1, column=0, padx=5, pady=5)
            for i, dia in enumerate(DIAS_SEMANA):
                btn = tk.Button(self, text="✓", bg="green", width=3,
                               command=lambda d=dia, b=bloque, button=None: self.toggle_disponibilidad(d, b, button))
                btn.grid(row=j+1, column=i+1, padx=2, pady=2)
                # Configurar estado inicial
                if bloque in self.result.get(dia, set()):
                    btn.config(text="✗", bg="red")
                btn.config(command=lambda d=dia, b=bloque, button=btn: self.toggle_disponibilidad(d, b, button))

        ttk.Button(self, text="Aceptar", command=self.aceptar).grid(row=len(self.bloques)+1, column=0, columnspan=len(DIAS_SEMANA)+1, pady=10)

    def toggle_disponibilidad(self, dia, bloque, button):
        if bloque in self.result.get(dia, set()):
            self.result[dia].remove(bloque)
            button.config(text="✓", bg="green")
        else:
            if dia not in self.result:
                self.result[dia] = set()
            self.result[dia].add(bloque)
            button.config(text="✗", bg="red")

    def aceptar(self):
        self.destroy()


class DialogoEditarCurso(tk.Toplevel):
    def __init__(self, parent, curso: Curso):
        super().__init__(parent)
        self.title(f"Editar Curso - {curso.nombre}")
        self.result = None
        self.curso = curso

        ttk.Label(self, text="Horario de Inicio (HH:MM):").grid(row=0, column=0, padx=5, pady=5)
        self.entry_inicio = ttk.Entry(self)
        self.entry_inicio.insert(0, curso.horario_inicio)
        self.entry_inicio.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self, text="Horario de Fin (HH:MM):").grid(row=1, column=0, padx=5, pady=5)
        self.entry_fin = ttk.Entry(self)
        self.entry_fin.insert(0, curso.horario_fin)
        self.entry_fin.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self, text="Recreos (uno por línea, formato HH:MM-HH:MM):").grid(row=2, column=0, padx=5, pady=5)
        self.text_recreos = tk.Text(self, height=5, width=30)
        self.text_recreos.insert(tk.END, "\n".join(curso.recreos))
        self.text_recreos.grid(row=2, column=1, padx=5, pady=5)

        ttk.Button(self, text="Aceptar", command=self.aceptar).grid(row=3, column=0, padx=5, pady=5)
        ttk.Button(self, text="Cancelar", command=self.cancelar).grid(row=3, column=1, padx=5, pady=5)

        self.transient(parent)
        self.grab_set()
        parent.wait_window(self)

    def aceptar(self):
        inicio = self.entry_inicio.get()
        fin = self.entry_fin.get()
        recreos_text = self.text_recreos.get(1.0, tk.END).strip()
        recreos = [line.strip() for line in recreos_text.split('\n') if line.strip()]

        # Validar formato de horarios
        try:
            from datetime import datetime
            datetime.strptime(inicio, "%H:%M")
            datetime.strptime(fin, "%H:%M")
            for recreo in recreos:
                if '-' not in recreo:
                    raise ValueError
                r_inicio, r_fin = recreo.split('-')
                datetime.strptime(r_inicio.strip(), "%H:%M")
                datetime.strptime(r_fin.strip(), "%H:%M")
        except ValueError:
            messagebox.showerror("Error", "Formato de horario inválido. Use HH:MM")
            return

    def cancelar(self):
        self.destroy()


class DialogoDocente(tk.Toplevel):
    def __init__(self, parent, asignaturas_disponibles):
        super().__init__(parent)
        self.title("Agregar Docente")
        self.result = None
        self.asignaturas_disponibles = asignaturas_disponibles

        ttk.Label(self, text="Nombre:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_nombre = ttk.Entry(self)
        self.entry_nombre.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self, text="Horas Cronológicas de Contrato:").grid(row=1, column=0, padx=5, pady=5)
        self.entry_hc = ttk.Entry(self)
        self.entry_hc.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self, text="Asignaturas:").grid(row=2, column=0, padx=5, pady=5)
        self.listbox_asignaturas = tk.Listbox(self, selectmode=tk.MULTIPLE, height=8)
        for asignatura in asignaturas_disponibles:
            self.listbox_asignaturas.insert(tk.END, asignatura.nombre)
        self.listbox_asignaturas.grid(row=2, column=1, rowspan=3, padx=5, pady=5)

        # Botones para selección rápida
        frame_botones = ttk.Frame(self)
        frame_botones.grid(row=2, column=2, rowspan=3, padx=5, pady=5)
        ttk.Button(frame_botones, text="Seleccionar Básica", command=self.seleccionar_basica).pack(fill=tk.X, pady=2)
        ttk.Button(frame_botones, text="Seleccionar Media", command=self.seleccionar_media).pack(fill=tk.X, pady=2)
        ttk.Button(frame_botones, text="Deseleccionar Todas", command=self.deseleccionar_todas).pack(fill=tk.X, pady=2)

        ttk.Button(self, text="Aceptar", command=self.aceptar).grid(row=5, column=0, padx=5, pady=5)
        ttk.Button(self, text="Cancelar", command=self.cancelar).grid(row=5, column=1, padx=5, pady=5)

        self.transient(parent)
        self.grab_set()
        parent.wait_window(self)

    def seleccionar_basica(self):
        from .config_manager import CURRICULUM_BASICA
        asignaturas_basicas = set()
        for grades in CURRICULUM_BASICA.values():
            asignaturas_basicas.update(grades.keys())
        self.seleccionar_asignaturas(asignaturas_basicas)

    def seleccionar_media(self):
        from .config_manager import CURRICULUM_MEDIA
        asignaturas_medias = set()
        for grades in CURRICULUM_MEDIA.values():
            asignaturas_medias.update(grades.keys())
        self.seleccionar_asignaturas(asignaturas_medias)

    def seleccionar_asignaturas(self, asignaturas_set):
        self.listbox_asignaturas.selection_clear(0, tk.END)
        for i, asignatura in enumerate(self.asignaturas_disponibles):
            if asignatura.nombre in asignaturas_set:
                self.listbox_asignaturas.selection_set(i)

    def deseleccionar_todas(self):
        self.listbox_asignaturas.selection_clear(0, tk.END)

    def aceptar(self):
        nombre = self.entry_nombre.get().strip()
        hc_str = self.entry_hc.get().strip()
        if not nombre or not hc_str:
            messagebox.showerror("Error", "Nombre y horas contrato son obligatorios")
            return
        try:
            hc = int(hc_str)
        except ValueError:
            messagebox.showerror("Error", "Horas contrato debe ser un número entero")
            return
        seleccionadas = self.listbox_asignaturas.curselection()
        asignaturas_seleccionadas = [self.asignaturas_disponibles[i] for i in seleccionadas]
        self.result = (nombre, asignaturas_seleccionadas, hc)
        self.destroy()

    def cancelar(self):
        self.destroy()


class DialogoGestionarAsignaturas(tk.Toplevel):
    def __init__(self, parent, curso: Curso):
        super().__init__(parent)
        self.title(f"Gestionar Asignaturas de {curso.nombre}")
        self.result = None
        self.curso = curso
        from .config_manager import obtener_asignaturas_por_grado
        self.curriculum_asignaturas = obtener_asignaturas_por_grado(curso.nivel, curso.grado)

        # Frame para agregar del curriculum
        frame_agregar = ttk.LabelFrame(self, text="Agregar del Curriculum")
        frame_agregar.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        ttk.Label(frame_agregar, text="Asignaturas disponibles:").pack(pady=5)
        self.listbox_agregar = tk.Listbox(frame_agregar, selectmode=tk.MULTIPLE, height=8)
        for asig in self.curriculum_asignaturas:
            if asig not in curso.asignaturas_horas:
                self.listbox_agregar.insert(tk.END, f"{asig} ({self.curriculum_asignaturas[asig]}h)")
        self.listbox_agregar.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        ttk.Button(frame_agregar, text="Agregar Seleccionadas", command=self.agregar_seleccionadas).pack(pady=5)

        # Frame para remover actuales
        frame_remover = ttk.LabelFrame(self, text="Remover Asignaturas Actuales")
        frame_remover.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        ttk.Label(frame_remover, text="Asignaturas actuales:").pack(pady=5)
        self.listbox_remover = tk.Listbox(frame_remover, selectmode=tk.MULTIPLE, height=8)
        for asig, horas in curso.asignaturas_horas.items():
            self.listbox_remover.insert(tk.END, f"{asig} ({horas}h)")
        self.listbox_remover.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        ttk.Button(frame_remover, text="Remover Seleccionadas", command=self.remover_seleccionadas).pack(pady=5)

        # Botones aceptar/cancelar
        frame_botones = ttk.Frame(self)
        frame_botones.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(frame_botones, text="Aceptar", command=self.aceptar).pack(side=tk.LEFT, padx=5)
        ttk.Button(frame_botones, text="Cancelar", command=self.cancelar).pack(side=tk.LEFT, padx=5)

        self.agregar = []
        self.remover = []

        self.transient(parent)
        self.grab_set()
        parent.wait_window(self)

    def agregar_seleccionadas(self):
        seleccionadas = self.listbox_agregar.curselection()
        for i in seleccionadas:
            texto = self.listbox_agregar.get(i)
            asig = texto.split(' (')[0]
            horas = self.curriculum_asignaturas[asig]
            if (asig, horas) not in self.agregar:
                self.agregar.append((asig, horas))
        messagebox.showinfo("Info", f"Agregadas {len(seleccionadas)} asignaturas para añadir")

    def remover_seleccionadas(self):
        seleccionadas = self.listbox_remover.curselection()
        for i in seleccionadas:
            texto = self.listbox_remover.get(i)
            asig = texto.split(' (')[0]
            if asig not in self.remover:
                self.remover.append(asig)
        messagebox.showinfo("Info", f"Seleccionadas {len(seleccionadas)} asignaturas para remover")

    def aceptar(self):
        self.result = {'add': self.agregar, 'remove': self.remover}
        self.destroy()

    def cancelar(self):
        self.destroy()