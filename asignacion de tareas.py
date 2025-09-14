import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import sqlite3
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
from PIL import Image, ImageTk
import hashlib
import re

class SistemaGestionTareas:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión de Tareas - Empresa Petrolera")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f0f0')
        
        # Configuración de la base de datos
        self.conn = sqlite3.connect('petrolera.db')
        self.cursor = self.conn.cursor()
        self.inicializar_bd()
        
        # Configuración de email (modificar con datos reales)
        self.email_config = {
            'smtp_server': 'smtp.gmail.com',
            'smtp_port': 587,
            'email': 'tu_email@gmail.com',
            'password': 'tu_contraseña'
        }
        
        # Variables de estado
        self.usuario_actual = None
        
        # Mostrar ventana de login
        self.mostrar_login()
    
    def inicializar_bd(self):
        # Tabla de usuarios
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            nombre TEXT NOT NULL,
            email TEXT NOT NULL,
            rol TEXT CHECK(rol IN ('Administrador', 'Supervisor', 'Empleado')) NOT NULL,
            departamento TEXT NOT NULL
        )
        ''')
        
        # Tabla de empleados
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS empleados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            puesto TEXT NOT NULL,
            departamento TEXT NOT NULL,
            especialidad TEXT,
            telefono TEXT,
            email TEXT NOT NULL,
            activo INTEGER DEFAULT 1
        )
        ''')
        
        # Tabla de tareas
        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS tareas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descripcion TEXT NOT NULL,
            categoria TEXT CHECK(categoria IN (
                'Perforación', 'Mantenimiento', 'Producción', 'Seguridad', 
                'Logística', 'Análisis', 'Emergencia', 'Otros'
            )) NOT NULL,
            prioridad TEXT CHECK(prioridad IN ('Alta', 'Media', 'Baja')) NOT NULL,
            estado TEXT CHECK(estado IN ('Pendiente', 'En Progreso', 'Completada', 'Cancelada')) DEFAULT 'Pendiente',
            fecha_creacion DATE DEFAULT CURRENT_DATE,
            fecha_limite DATE,
            empleado_id INTEGER,
            supervisor_id INTEGER,
            ubicacion TEXT,
            equipo TEXT,
            observaciones TEXT,
            FOREIGN KEY (empleado_id) REFERENCES empleados (id),
            FOREIGN KEY (supervisor_id) REFERENCES usuarios (id)
        )
        ''')
        
        # Insertar datos de ejemplo si no existen
        self.cursor.execute("SELECT COUNT(*) FROM usuarios")
        if self.cursor.fetchone()[0] == 0:
            self.insertar_datos_ejemplo()
        
        self.conn.commit()
    
    def insertar_datos_ejemplo(self):
        # Insertar usuarios de ejemplo
        usuarios = [
            ('admin', self.hash_password('admin123'), 'Administrador Principal', 'admin@petrolera.com', 'Administrador', 'Gerencia'),
            ('supervisor1', self.hash_password('sup123'), 'Juan Pérez', 'jperez@petrolera.com', 'Supervisor', 'Operaciones'),
            ('empleado1', self.hash_password('emp123'), 'Carlos Rodríguez', 'crodriguez@petrolera.com', 'Empleado', 'Perforación')
        ]
        
        for usuario in usuarios:
            self.cursor.execute(
                "INSERT INTO usuarios (username, password, nombre, email, rol, departamento) VALUES (?, ?, ?, ?, ?, ?)",
                usuario
            )
        
        # Insertar empleados de ejemplo
        empleados = [
            ('Carlos Rodríguez', 'Ingeniero de Perforación', 'Perforación', 'Perforación Direccional', '+123456789', 'crodriguez@petrolera.com'),
            ('María García', 'Supervisora de Seguridad', 'Seguridad', 'HSE', '+123456788', 'mgarcia@petrolera.com'),
            ('Luis Martínez', 'Operador de Producción', 'Producción', 'Optimización de producción', '+123456787', 'lmartinez@petrolera.com'),
            ('Ana López', 'Geóloga', 'Exploración', 'Análisis de muestras', '+123456786', 'alopez@petrolera.com')
        ]
        
        for empleado in empleados:
            self.cursor.execute(
                "INSERT INTO empleados (nombre, puesto, departamento, especialidad, telefono, email) VALUES (?, ?, ?, ?, ?, ?)",
                empleado
            )
        
        self.conn.commit()
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def mostrar_login(self):
        # Limpiar ventana
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Configurar ventana de login
        self.root.geometry("500x400")
        
        # Frame principal
        frame = tk.Frame(self.root, bg='#f0f0f0')
        frame.pack(expand=True, fill='both', padx=50, pady=50)
        
        # Título
        titulo = tk.Label(frame, text="Sistema de Gestión Petrolera", font=('Arial', 18, 'bold'), bg='#f0f0f0')
        titulo.pack(pady=20)
        
        # Logo (usando texto como placeholder)
        logo_text = tk.Label(frame, text="⛽", font=('Arial', 40), bg='#f0f0f0')
        logo_text.pack(pady=10)
        
        # Campos de login
        tk.Label(frame, text="Usuario:", bg='#f0f0f0').pack(anchor='w', pady=(20, 5))
        self.username_entry = tk.Entry(frame, width=30)
        self.username_entry.pack(pady=5, fill='x')
        
        tk.Label(frame, text="Contraseña:", bg='#f0f0f0').pack(anchor='w', pady=(10, 5))
        self.password_entry = tk.Entry(frame, width=30, show='*')
        self.password_entry.pack(pady=5, fill='x')
        
        # Botón de login
        login_btn = tk.Button(frame, text="Iniciar Sesión", command=self.verificar_login, 
                             bg='#0078D7', fg='white', font=('Arial', 10, 'bold'))
        login_btn.pack(pady=20, fill='x')
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda event: self.verificar_login())
    
    def verificar_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Por favor, complete todos los campos")
            return
        
        hashed_password = self.hash_password(password)
        
        self.cursor.execute("SELECT * FROM usuarios WHERE username = ? AND password = ?", 
                           (username, hashed_password))
        usuario = self.cursor.fetchone()
        
        if usuario:
            self.usuario_actual = {
                'id': usuario[0],
                'username': usuario[1],
                'nombre': usuario[3],
                'email': usuario[4],
                'rol': usuario[5],
                'departamento': usuario[6]
            }
            self.mostrar_interfaz_principal()
        else:
            messagebox.showerror("Error", "Credenciales incorrectas")
    
    def mostrar_interfaz_principal(self):
        # Limpiar ventana
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Configurar ventana principal
        self.root.geometry("1200x700")
        
        # Crear menú superior
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Menú Archivo
        menu_archivo = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Archivo", menu=menu_archivo)
        menu_archivo.add_command(label="Cerrar Sesión", command=self.mostrar_login)
        menu_archivo.add_separator()
        menu_archivo.add_command(label="Salir", command=self.root.quit)
        
        # Menú Tareas
        menu_tareas = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Tareas", menu=menu_tareas)
        menu_tareas.add_command(label="Nueva Tarea", command=self.mostrar_formulario_tarea)
        menu_tareas.add_command(label="Ver Todas las Tareas", command=lambda: self.mostrar_tareas())
        
        # Menú Empleados
        if self.usuario_actual['rol'] in ['Administrador', 'Supervisor']:
            menu_empleados = tk.Menu(menubar, tearoff=0)
            menubar.add_cascade(label="Empleados", menu=menu_empleados)
            menu_empleados.add_command(label="Gestionar Empleados", command=self.mostrar_gestion_empleados)
        
        # Menú Reportes
        menu_reportes = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Reportes", menu=menu_reportes)
        menu_reportes.add_command(label="Estadísticas", command=self.mostrar_estadisticas)
        menu_reportes.add_command(label="Exportar Datos", command=self.exportar_datos)
        
        # Frame principal con notebook (pestañas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Pestaña de Dashboard
        self.dashboard_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_frame, text="Dashboard")
        
        # Pestaña de Tareas
        self.tareas_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.tareas_frame, text="Tareas")
        
        # Pestaña de Empleados (solo para administradores y supervisores)
        if self.usuario_actual['rol'] in ['Administrador', 'Supervisor']:
            self.empleados_frame = ttk.Frame(self.notebook)
            self.notebook.add(self.empleados_frame, text="Empleados")
        
        # Configurar cada pestaña
        self.configurar_dashboard()
        self.mostrar_tareas()
        
        if self.usuario_actual['rol'] in ['Administrador', 'Supervisor']:
            self.mostrar_gestion_empleados()
    
    def configurar_dashboard(self):
        # Limpiar dashboard
        for widget in self.dashboard_frame.winfo_children():
            widget.destroy()
        
        # Título
        titulo = tk.Label(self.dashboard_frame, text=f"Bienvenido, {self.usuario_actual['nombre']}", 
                         font=('Arial', 16, 'bold'))
        titulo.pack(pady=10)
        
        # Frame para estadísticas
        stats_frame = tk.Frame(self.dashboard_frame)
        stats_frame.pack(pady=10, fill='x')
        
        # Obtener estadísticas
        self.cursor.execute("SELECT COUNT(*) FROM tareas")
        total_tareas = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM tareas WHERE estado = 'Pendiente'")
        tareas_pendientes = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM tareas WHERE estado = 'En Progreso'")
        tareas_progreso = self.cursor.fetchone()[0]
        
        self.cursor.execute("SELECT COUNT(*) FROM tareas WHERE estado = 'Completada'")
        tareas_completadas = self.cursor.fetchone()[0]
        
        # Mostrar estadísticas
        tk.Label(stats_frame, text=f"Total Tareas: {total_tareas}", 
                font=('Arial', 12), bg='#E1E1E1', relief='solid', padx=10, pady=5).grid(row=0, column=0, padx=5, pady=5)
        
        tk.Label(stats_frame, text=f"Pendientes: {tareas_pendientes}", 
                font=('Arial', 12), bg='#FFCCCB', relief='solid', padx=10, pady=5).grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(stats_frame, text=f"En Progreso: {tareas_progreso}", 
                font=('Arial', 12), bg='#ADD8E6', relief='solid', padx=10, pady=5).grid(row=0, column=2, padx=5, pady=5)
        
        tk.Label(stats_frame, text=f"Completadas: {tareas_completadas}", 
                font=('Arial', 12), bg='#90EE90', relief='solid', padx=10, pady=5).grid(row=0, column=3, padx=5, pady=5)
        
        # Frame para gráfico
        chart_frame = tk.Frame(self.dashboard_frame)
        chart_frame.pack(pady=10, fill='both', expand=True)
        
        # Crear gráfico de tareas por estado
        fig, ax = plt.subplots(figsize=(6, 4))
        estados = ['Pendientes', 'En Progreso', 'Completadas']
        valores = [tareas_pendientes, tareas_progreso, tareas_completadas]
        colores = ['#FFCCCB', '#ADD8E6', '#90EE90']
        
        ax.bar(estados, valores, color=colores)
        ax.set_ylabel('Cantidad')
        ax.set_title('Tareas por Estado')
        
        # Integrar gráfico en Tkinter
        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        
        # Tareas pendientes del usuario actual
        if self.usuario_actual['rol'] == 'Empleado':
            self.cursor.execute('''
            SELECT t.id, t.titulo, t.prioridad, t.fecha_limite 
            FROM tareas t 
            JOIN empleados e ON t.empleado_id = e.id 
            WHERE e.email = ? AND t.estado IN ('Pendiente', 'En Progreso')
            ''', (self.usuario_actual['email'],))
            
            tareas_usuario = self.cursor.fetchall()
            
            if tareas_usuario:
                tk.Label(self.dashboard_frame, text="Mis Tareas Pendientes:", 
                        font=('Arial', 12, 'bold')).pack(pady=(20, 5))
                
                for tarea in tareas_usuario:
                    tarea_str = f"Tarea #{tarea[0]}: {tarea[1]} (Prioridad: {tarea[2]}, Vence: {tarea[3]})"
                    tk.Label(self.dashboard_frame, text=tarea_str, 
                            font=('Arial', 10), bg='#F0F0F0', relief='solid', padx=5, pady=2).pack(pady=2, fill='x', padx=20)
    
    def mostrar_tareas(self):
        # Limpiar frame de tareas
        for widget in self.tareas_frame.winfo_children():
            widget.destroy()
        
        # Frame para controles de búsqueda/filtro
        controls_frame = tk.Frame(self.tareas_frame)
        controls_frame.pack(pady=10, fill='x')
        
        tk.Label(controls_frame, text="Filtrar por:").grid(row=0, column=0, padx=5)
        
        # Filtro de estado
        tk.Label(controls_frame, text="Estado:").grid(row=0, column=1, padx=5)
        estado_var = tk.StringVar()
        estado_combo = ttk.Combobox(controls_frame, textvariable=estado_var, 
                                   values=['Todos', 'Pendiente', 'En Progreso', 'Completada', 'Cancelada'])
        estado_combo.set('Todos')
        estado_combo.grid(row=0, column=2, padx=5)
        
        # Filtro de prioridad
        tk.Label(controls_frame, text="Prioridad:").grid(row=0, column=3, padx=5)
        prioridad_var = tk.StringVar()
        prioridad_combo = ttk.Combobox(controls_frame, textvariable=prioridad_var, 
                                      values=['Todos', 'Alta', 'Media', 'Baja'])
        prioridad_combo.set('Todos')
        prioridad_combo.grid(row=0, column=4, padx=5)
        
        # Botón de aplicar filtros
        filtrar_btn = tk.Button(controls_frame, text="Aplicar Filtros", 
                               command=lambda: self.aplicar_filtros_tareas(estado_var.get(), prioridad_var.get()))
        filtrar_btn.grid(row=0, column=5, padx=10)
        
        # Botón para nueva tarea (solo para supervisores y administradores)
        if self.usuario_actual['rol'] in ['Administrador', 'Supervisor']:
            nueva_tarea_btn = tk.Button(controls_frame, text="Nueva Tarea", 
                                       command=self.mostrar_formulario_tarea)
            nueva_tarea_btn.grid(row=0, column=6, padx=10)
        
        # Treeview para mostrar tareas
        columns = ('ID', 'Título', 'Categoría', 'Prioridad', 'Estado', 'Fecha Límite', 'Empleado')
        self.tareas_tree = ttk.Treeview(self.tareas_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.tareas_tree.heading(col, text=col)
            self.tareas_tree.column(col, width=120)
        
        self.tareas_tree.pack(pady=10, fill='both', expand=True)
        
        # Scrollbar para el treeview
        scrollbar = ttk.Scrollbar(self.tareas_tree, orient="vertical", command=self.tareas_tree.yview)
        self.tareas_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        
        # Cargar tareas
        self.cargar_tareas_en_treeview()
        
        # Botones de acción para tareas seleccionadas
        action_frame = tk.Frame(self.tareas_frame)
        action_frame.pack(pady=10)
        
        if self.usuario_actual['rol'] in ['Administrador', 'Supervisor']:
            editar_btn = tk.Button(action_frame, text="Editar Tarea", command=self.editar_tarea)
            editar_btn.grid(row=0, column=0, padx=5)
            
            eliminar_btn = tk.Button(action_frame, text="Eliminar Tarea", command=self.eliminar_tarea)
            eliminar_btn.grid(row=0, column=1, padx=5)
        
        if self.usuario_actual['rol'] == 'Empleado':
            cambiar_estado_btn = tk.Button(action_frame, text="Cambiar Estado", command=self.cambiar_estado_tarea)
            cambiar_estado_btn.grid(row=0, column=0, padx=5)
        
        ver_detalles_btn = tk.Button(action_frame, text="Ver Detalles", command=self.ver_detalles_tarea)
        ver_detalles_btn.grid(row=0, column=2, padx=5)
    
    def cargar_tareas_en_treeview(self, estado_filter='Todos', prioridad_filter='Todos'):
        # Limpiar treeview
        for item in self.tareas_tree.get_children():
            self.tareas_tree.delete(item)
        
        # Construir consulta con filtros
        query = '''
        SELECT t.id, t.titulo, t.categoria, t.prioridad, t.estado, t.fecha_limite, e.nombre
        FROM tareas t
        LEFT JOIN empleados e ON t.empleado_id = e.id
        '''
        
        conditions = []
        if estado_filter != 'Todos':
            conditions.append(f"t.estado = '{estado_filter}'")
        if prioridad_filter != 'Todos':
            conditions.append(f"t.prioridad = '{prioridad_filter}'")
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY t.fecha_limite ASC"
        
        self.cursor.execute(query)
        tareas = self.cursor.fetchall()
        
        for tarea in tareas:
            self.tareas_tree.insert('', 'end', values=tarea)
    
    def aplicar_filtros_tareas(self, estado, prioridad):
        self.cargar_tareas_en_treeview(estado, prioridad)
    
    def mostrar_formulario_tarea(self, tarea_id=None):
        # Crear ventana de formulario
        form_window = tk.Toplevel(self.root)
        form_window.title("Nueva Tarea" if not tarea_id else "Editar Tarea")
        form_window.geometry("600x700")
        form_window.grab_set()  # Hacer modal
        
        # Variables del formulario
        titulo_var = tk.StringVar()
        descripcion_var = tk.StringVar()
        categoria_var = tk.StringVar()
        prioridad_var = tk.StringVar()
        estado_var = tk.StringVar()
        fecha_limite_var = tk.StringVar()
        empleado_var = tk.StringVar()
        ubicacion_var = tk.StringVar()
        equipo_var = tk.StringVar()
        observaciones_var = tk.StringVar()
        
        # Si estamos editando, cargar datos existentes
        if tarea_id:
            self.cursor.execute("SELECT * FROM tareas WHERE id = ?", (tarea_id,))
            tarea = self.cursor.fetchone()
            
            if tarea:
                titulo_var.set(tarea[1])
                descripcion_var.set(tarea[2])
                categoria_var.set(tarea[3])
                prioridad_var.set(tarea[4])
                estado_var.set(tarea[5])
                fecha_limite_var.set(tarea[7])
                ubicacion_var.set(tarea[10] if tarea[10] else "")
                equipo_var.set(tarea[11] if tarea[11] else "")
                observaciones_var.set(tarea[12] if tarea[12] else "")
                
                # Obtener nombre del empleado asignado
                if tarea[8]:
                    self.cursor.execute("SELECT nombre FROM empleados WHERE id = ?", (tarea[8],))
                    empleado_nombre = self.cursor.fetchone()
                    if empleado_nombre:
                        empleado_var.set(empleado_nombre[0])
        
        # Frame principal con scrollbar
        main_frame = tk.Frame(form_window)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Campos del formulario
        tk.Label(scrollable_frame, text="Título *:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', pady=5)
        tk.Entry(scrollable_frame, textvariable=titulo_var, width=40).grid(row=0, column=1, pady=5, sticky='ew')
        
        tk.Label(scrollable_frame, text="Descripción *:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky='w', pady=5)
        desc_text = scrolledtext.ScrolledText(scrollable_frame, width=40, height=5)
        desc_text.grid(row=1, column=1, pady=5, sticky='ew')
        if descripcion_var.get():
            desc_text.insert('1.0', descripcion_var.get())
        
        tk.Label(scrollable_frame, text="Categoría *:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky='w', pady=5)
        categorias = ['Perforación', 'Mantenimiento', 'Producción', 'Seguridad', 'Logística', 'Análisis', 'Emergencia', 'Otros']
        ttk.Combobox(scrollable_frame, textvariable=categoria_var, values=categorias, state="readonly").grid(row=2, column=1, pady=5, sticky='ew')
        
        tk.Label(scrollable_frame, text="Prioridad *:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky='w', pady=5)
        ttk.Combobox(scrollable_frame, textvariable=prioridad_var, values=['Alta', 'Media', 'Baja'], state="readonly").grid(row=3, column=1, pady=5, sticky='ew')
        
        # Solo mostrar estado para edición o para supervisores/administradores
        if tarea_id or self.usuario_actual['rol'] in ['Administrador', 'Supervisor']:
            tk.Label(scrollable_frame, text="Estado:", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky='w', pady=5)
            ttk.Combobox(scrollable_frame, textvariable=estado_var, 
                        values=['Pendiente', 'En Progreso', 'Completada', 'Cancelada'], state="readonly").grid(row=4, column=1, pady=5, sticky='ew')
        
        tk.Label(scrollable_frame, text="Fecha Límite *:", font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky='w', pady=5)
        tk.Entry(scrollable_frame, textvariable=fecha_limite_var, width=40).grid(row=5, column=1, pady=5, sticky='ew')
        tk.Label(scrollable_frame, text="Formato: YYYY-MM-DD", font=('Arial', 8)).grid(row=6, column=1, sticky='w')
        
        # Solo supervisores y administradores pueden asignar empleados
        if self.usuario_actual['rol'] in ['Administrador', 'Supervisor']:
            tk.Label(scrollable_frame, text="Asignar a:", font=('Arial', 10, 'bold')).grid(row=7, column=0, sticky='w', pady=5)
            
            # Obtener lista de empleados
            self.cursor.execute("SELECT id, nombre FROM empleados WHERE activo = 1")
            empleados = self.cursor.fetchall()
            empleados_dict = {nombre: id for id, nombre in empleados}
            
            ttk.Combobox(scrollable_frame, textvariable=empleado_var, 
                        values=list(empleados_dict.keys()), state="readonly").grid(row=7, column=1, pady=5, sticky='ew')
        
        tk.Label(scrollable_frame, text="Ubicación:", font=('Arial', 10, 'bold')).grid(row=8, column=0, sticky='w', pady=5)
        tk.Entry(scrollable_frame, textvariable=ubicacion_var, width=40).grid(row=8, column=1, pady=5, sticky='ew')
        
        tk.Label(scrollable_frame, text="Equipo:", font=('Arial', 10, 'bold')).grid(row=9, column=0, sticky='w', pady=5)
        tk.Entry(scrollable_frame, textvariable=equipo_var, width=40).grid(row=9, column=1, pady=5, sticky='ew')
        
        tk.Label(scrollable_frame, text="Observaciones:", font=('Arial', 10, 'bold')).grid(row=10, column=0, sticky='w', pady=5)
        obs_text = scrolledtext.ScrolledText(scrollable_frame, width=40, height=3)
        obs_text.grid(row=10, column=1, pady=5, sticky='ew')
        if observaciones_var.get():
            obs_text.insert('1.0', observaciones_var.get())
        
        # Botones
        button_frame = tk.Frame(scrollable_frame)
        button_frame.grid(row=11, column=0, columnspan=2, pady=20)
        
        def guardar_tarea():
            # Validar campos obligatorios
            if not titulo_var.get() or not descripcion_var.get() or not categoria_var.get() or not prioridad_var.get() or not fecha_limite_var.get():
                messagebox.showerror("Error", "Por favor, complete todos los campos obligatorios (*)")
                return
            
            # Validar fecha
            try:
                datetime.strptime(fecha_limite_var.get(), '%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Formato de fecha incorrecto. Use YYYY-MM-DD")
                return
            
            # Obtener ID del empleado si se asignó uno
            empleado_id = None
            if empleado_var.get():
                empleado_id = empleados_dict[empleado_var.get()]
            
            # Obtener texto de los campos de texto
            descripcion = desc_text.get('1.0', 'end-1c')
            observaciones = obs_text.get('1.0', 'end-1c')
            
            if tarea_id:
                # Actualizar tarea existente
                self.cursor.execute('''
                UPDATE tareas 
                SET titulo=?, descripcion=?, categoria=?, prioridad=?, estado=?, fecha_limite=?, 
                    empleado_id=?, ubicacion=?, equipo=?, observaciones=?
                WHERE id=?
                ''', (titulo_var.get(), descripcion, categoria_var.get(), prioridad_var.get(), 
                     estado_var.get() if estado_var.get() else 'Pendiente', fecha_limite_var.get(),
                     empleado_id, ubicacion_var.get(), equipo_var.get(), observaciones, tarea_id))
                
                messagebox.showinfo("Éxito", "Tarea actualizada correctamente")
            else:
                # Insertar nueva tarea
                self.cursor.execute('''
                INSERT INTO tareas 
                (titulo, descripcion, categoria, prioridad, estado, fecha_limite, empleado_id, supervisor_id, ubicacion, equipo, observaciones)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (titulo_var.get(), descripcion, categoria_var.get(), prioridad_var.get(), 
                     estado_var.get() if estado_var.get() else 'Pendiente', fecha_limite_var.get(),
                     empleado_id, self.usuario_actual['id'], ubicacion_var.get(), equipo_var.get(), observaciones))
                
                messagebox.showinfo("Éxito", "Tarea creada correctamente")
                
                # Enviar email de notificación si se asignó a un empleado
                if empleado_id:
                    self.cursor.execute("SELECT email FROM empleados WHERE id = ?", (empleado_id,))
                    empleado_email = self.cursor.fetchone()[0]
                    self.enviar_email_notificacion(empleado_email, titulo_var.get(), descripcion, fecha_limite_var.get())
            
            self.conn.commit()
            form_window.destroy()
            self.mostrar_tareas()  # Refrescar lista de tareas
            self.configurar_dashboard()  # Actualizar dashboard
        
        tk.Button(button_frame, text="Guardar", command=guardar_tarea, bg='#4CAF50', fg='white').grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Cancelar", command=form_window.destroy).grid(row=0, column=1, padx=10)
        
        # Configurar scrollable area
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def enviar_email_notificacion(self, destinatario, titulo, descripcion, fecha_limite):
        try:
            # Configurar el mensaje
            mensaje = MIMEMultipart()
            mensaje['From'] = self.email_config['email']
            mensaje['To'] = destinatario
            mensaje['Subject'] = f"Nueva tarea asignada: {titulo}"
            
            cuerpo = f"""
            Se le ha asignado una nueva tarea en el sistema de gestión de tareas.
            
            Título: {titulo}
            Descripción: {descripcion}
            Fecha Límite: {fecha_limite}
            
            Por favor, inicie sesión en el sistema para más detalles.
            """
            
            mensaje.attach(MIMEText(cuerpo, 'plain'))
            
            # Conectar y enviar
            server = smtplib.SMTP(self.email_config['smtp_server'], self.email_config['smtp_port'])
            server.starttls()
            server.login(self.email_config['email'], self.email_config['password'])
            server.send_message(mensaje)
            server.quit()
            
            print("Email de notificación enviado")
        except Exception as e:
            print(f"Error enviando email: {e}")
    
    def editar_tarea(self):
        selected = self.tareas_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Por favor, seleccione una tarea para editar")
            return
        
        item = self.tareas_tree.item(selected[0])
        tarea_id = item['values'][0]
        self.mostrar_formulario_tarea(tarea_id)
    
    def eliminar_tarea(self):
        selected = self.tareas_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Por favor, seleccione una tarea para eliminar")
            return
        
        item = self.tareas_tree.item(selected[0])
        tarea_id = item['values'][0]
        tarea_titulo = item['values'][1]
        
        confirmar = messagebox.askyesno("Confirmar", f"¿Está seguro de que desea eliminar la tarea '{tarea_titulo}'?")
        if confirmar:
            self.cursor.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
            self.conn.commit()
            messagebox.showinfo("Éxito", "Tarea eliminada correctamente")
            self.mostrar_tareas()  # Refrescar lista
    
    def cambiar_estado_tarea(self):
        selected = self.tareas_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Por favor, seleccione una tarea")
            return
        
        item = self.tareas_tree.item(selected[0])
        tarea_id = item['values'][0]
        estado_actual = item['values'][4]
        
        # Crear ventana para cambiar estado
        estado_window = tk.Toplevel(self.root)
        estado_window.title("Cambiar Estado de Tarea")
        estado_window.geometry("300x200")
        
        tk.Label(estado_window, text="Seleccione el nuevo estado:").pack(pady=10)
        
        nuevo_estado = tk.StringVar(value=estado_actual)
        ttk.Combobox(estado_window, textvariable=nuevo_estado, 
                    values=['Pendiente', 'En Progreso', 'Completada', 'Cancelada'], state="readonly").pack(pady=10)
        
        def guardar_estado():
            self.cursor.execute("UPDATE tareas SET estado = ? WHERE id = ?", (nuevo_estado.get(), tarea_id))
            self.conn.commit()
            messagebox.showinfo("Éxito", "Estado actualizado correctamente")
            estado_window.destroy()
            self.mostrar_tareas()  # Refrescar lista
        
        tk.Button(estado_window, text="Guardar", command=guardar_estado).pack(pady=10)
    
    def ver_detalles_tarea(self):
        selected = self.tareas_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Por favor, seleccione una tarea")
            return
        
        item = self.tareas_tree.item(selected[0])
        tarea_id = item['values'][0]
        
        # Obtener detalles completos de la tarea
        self.cursor.execute('''
        SELECT t.*, e.nombre as empleado, u.nombre as supervisor
        FROM tareas t
        LEFT JOIN empleados e ON t.empleado_id = e.id
        LEFT JOIN usuarios u ON t.supervisor_id = u.id
        WHERE t.id = ?
        ''', (tarea_id,))
        
        tarea = self.cursor.fetchone()
        
        # Crear ventana de detalles
        detalles_window = tk.Toplevel(self.root)
        detalles_window.title(f"Detalles de Tarea #{tarea_id}")
        detalles_window.geometry("500x600")
        
        # Frame con scroll
        main_frame = tk.Frame(detalles_window)
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mostrar detalles
        detalles = [
            ("ID", tarea[0]),
            ("Título", tarea[1]),
            ("Descripción", tarea[2]),
            ("Categoría", tarea[3]),
            ("Prioridad", tarea[4]),
            ("Estado", tarea[5]),
            ("Fecha Creación", tarea[6]),
            ("Fecha Límite", tarea[7]),
            ("Empleado Asignado", tarea[13] if tarea[13] else "No asignado"),
            ("Supervisor", tarea[14]),
            ("Ubicación", tarea[10] if tarea[10] else "No especificada"),
            ("Equipo", tarea[11] if tarea[11] else "No especificado"),
            ("Observaciones", tarea[12] if tarea[12] else "Ninguna")
        ]
        
        for i, (campo, valor) in enumerate(detalles):
            tk.Label(scrollable_frame, text=f"{campo}:", font=('Arial', 10, 'bold')).grid(row=i, column=0, sticky='w', pady=5)
            # Usar Text widget para campos largos
            if campo in ['Descripción', 'Observaciones']:
                text_widget = scrolledtext.ScrolledText(scrollable_frame, width=40, height=4)
                text_widget.insert('1.0', valor)
                text_widget.config(state='disabled')
                text_widget.grid(row=i, column=1, pady=5, sticky='ew')
            else:
                tk.Label(scrollable_frame, text=valor, wraplength=300).grid(row=i, column=1, sticky='w', pady=5)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def mostrar_gestion_empleados(self):
        # Limpiar frame de empleados
        for widget in self.empleados_frame.winfo_children():
            widget.destroy()
        
        # Título
        tk.Label(self.empleados_frame, text="Gestión de Empleados", font=('Arial', 16, 'bold')).pack(pady=10)
        
        # Frame para controles
        controls_frame = tk.Frame(self.empleados_frame)
        controls_frame.pack(pady=10, fill='x')
        
        # Botón para agregar empleado
        agregar_btn = tk.Button(controls_frame, text="Agregar Empleado", command=self.mostrar_formulario_empleado)
        agregar_btn.pack(side='left', padx=10)
        
        # Treeview para mostrar empleados
        columns = ('ID', 'Nombre', 'Puesto', 'Departamento', 'Especialidad', 'Teléfono', 'Email')
        self.empleados_tree = ttk.Treeview(self.empleados_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.empleados_tree.heading(col, text=col)
            self.empleados_tree.column(col, width=120)
        
        self.empleados_tree.pack(pady=10, fill='both', expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.empleados_tree, orient="vertical", command=self.empleados_tree.yview)
        self.empleados_tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        
        # Cargar empleados
        self.cargar_empleados_en_treeview()
        
        # Frame para botones de acción
        action_frame = tk.Frame(self.empleados_frame)
        action_frame.pack(pady=10)
        
        editar_btn = tk.Button(action_frame, text="Editar Empleado", command=self.editar_empleado)
        editar_btn.grid(row=0, column=0, padx=5)
        
        eliminar_btn = tk.Button(action_frame, text="Desactivar Empleado", command=self.desactivar_empleado)
        eliminar_btn.grid(row=0, column=1, padx=5)
        
        reactivar_btn = tk.Button(action_frame, text="Reactivar Empleado", command=self.reactivar_empleado)
        reactivar_btn.grid(row=0, column=2, padx=5)
    
    def cargar_empleados_en_treeview(self, activos=True):
        # Limpiar treeview
        for item in self.empleados_tree.get_children():
            self.empleados_tree.delete(item)
        
        # Cargar empleados
        if activos:
            self.cursor.execute("SELECT id, nombre, puesto, departamento, especialidad, telefono, email FROM empleados WHERE activo = 1")
        else:
            self.cursor.execute("SELECT id, nombre, puesto, departamento, especialidad, telefono, email FROM empleados WHERE activo = 0")
        
        empleados = self.cursor.fetchall()
        
        for emp in empleados:
            self.empleados_tree.insert('', 'end', values=emp)
    
    def mostrar_formulario_empleado(self, empleado_id=None):
        # Crear ventana de formulario
        form_window = tk.Toplevel(self.root)
        form_window.title("Nuevo Empleado" if not empleado_id else "Editar Empleado")
        form_window.geometry("500x500")
        form_window.grab_set()
        
        # Variables del formulario
        nombre_var = tk.StringVar()
        puesto_var = tk.StringVar()
        departamento_var = tk.StringVar()
        especialidad_var = tk.StringVar()
        telefono_var = tk.StringVar()
        email_var = tk.StringVar()
        
        # Si estamos editando, cargar datos existentes
        if empleado_id:
            self.cursor.execute("SELECT * FROM empleados WHERE id = ?", (empleado_id,))
            empleado = self.cursor.fetchone()
            
            if empleado:
                nombre_var.set(empleado[1])
                puesto_var.set(empleado[2])
                departamento_var.set(empleado[3])
                especialidad_var.set(empleado[4] if empleado[4] else "")
                telefono_var.set(empleado[5] if empleado[5] else "")
                email_var.set(empleado[6])
        
        # Campos del formulario
        tk.Label(form_window, text="Nombre *:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky='w', padx=20, pady=10)
        tk.Entry(form_window, textvariable=nombre_var, width=30).grid(row=0, column=1, pady=10, sticky='ew')
        
        tk.Label(form_window, text="Puesto *:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky='w', padx=20, pady=10)
        tk.Entry(form_window, textvariable=puesto_var, width=30).grid(row=1, column=1, pady=10, sticky='ew')
        
        tk.Label(form_window, text="Departamento *:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky='w', padx=20, pady=10)
        departamentos = ['Perforación', 'Producción', 'Mantenimiento', 'Seguridad', 'Logística', 'Exploración', 'Gerencia']
        ttk.Combobox(form_window, textvariable=departamento_var, values=departamentos, state="readonly").grid(row=2, column=1, pady=10, sticky='ew')
        
        tk.Label(form_window, text="Especialidad:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky='w', padx=20, pady=10)
        tk.Entry(form_window, textvariable=especialidad_var, width=30).grid(row=3, column=1, pady=10, sticky='ew')
        
        tk.Label(form_window, text="Teléfono:", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky='w', padx=20, pady=10)
        tk.Entry(form_window, textvariable=telefono_var, width=30).grid(row=4, column=1, pady=10, sticky='ew')
        
        tk.Label(form_window, text="Email *:", font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky='w', padx=20, pady=10)
        tk.Entry(form_window, textvariable=email_var, width=30).grid(row=5, column=1, pady=10, sticky='ew')
        
        # Botones
        button_frame = tk.Frame(form_window)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        def guardar_empleado():
            # Validar campos obligatorios
            if not nombre_var.get() or not puesto_var.get() or not departamento_var.get() or not email_var.get():
                messagebox.showerror("Error", "Por favor, complete todos los campos obligatorios (*)")
                return
            
            # Validar email
            if not re.match(r"[^@]+@[^@]+\.[^@]+", email_var.get()):
                messagebox.showerror("Error", "Por favor, ingrese un email válido")
                return
            
            if empleado_id:
                # Actualizar empleado existente
                self.cursor.execute('''
                UPDATE empleados 
                SET nombre=?, puesto=?, departamento=?, especialidad=?, telefono=?, email=?
                WHERE id=?
                ''', (nombre_var.get(), puesto_var.get(), departamento_var.get(), 
                     especialidad_var.get(), telefono_var.get(), email_var.get(), empleado_id))
                
                messagebox.showinfo("Éxito", "Empleado actualizado correctamente")
            else:
                # Insertar nuevo empleado
                self.cursor.execute('''
                INSERT INTO empleados (nombre, puesto, departamento, especialidad, telefono, email)
                VALUES (?, ?, ?, ?, ?, ?)
                ''', (nombre_var.get(), puesto_var.get(), departamento_var.get(), 
                     especialidad_var.get(), telefono_var.get(), email_var.get()))
                
                messagebox.showinfo("Éxito", "Empleado agregado correctamente")
            
            self.conn.commit()
            form_window.destroy()
            self.mostrar_gestion_empleados()  # Refrescar lista
        
        tk.Button(button_frame, text="Guardar", command=guardar_empleado, bg='#4CAF50', fg='white').grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Cancelar", command=form_window.destroy).grid(row=0, column=1, padx=10)
    
    def editar_empleado(self):
        selected = self.empleados_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Por favor, seleccione un empleado para editar")
            return
        
        item = self.empleados_tree.item(selected[0])
        empleado_id = item['values'][0]
        self.mostrar_formulario_empleado(empleado_id)
    
    def desactivar_empleado(self):
        selected = self.empleados_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Por favor, seleccione un empleado para desactivar")
            return
        
        item = self.empleados_tree.item(selected[0])
        empleado_id = item['values'][0]
        empleado_nombre = item['values'][1]
        
        confirmar = messagebox.askyesno("Confirmar", f"¿Está seguro de que desea desactivar al empleado '{empleado_nombre}'?")
        if confirmar:
            # Verificar si el empleado tiene tareas pendientes
            self.cursor.execute("SELECT COUNT(*) FROM tareas WHERE empleado_id = ? AND estado IN ('Pendiente', 'En Progreso')", (empleado_id,))
            tareas_pendientes = self.cursor.fetchone()[0]
            
            if tareas_pendientes > 0:
                messagebox.showwarning("Advertencia", 
                                      f"Este empleado tiene {tareas_pendientes} tarea(s) pendiente(s). "
                                      f"Reasigne las tareas antes de desactivarlo.")
                return
            
            self.cursor.execute("UPDATE empleados SET activo = 0 WHERE id = ?", (empleado_id,))
            self.conn.commit()
            messagebox.showinfo("Éxito", "Empleado desactivado correctamente")
            self.mostrar_gestion_empleados()  # Refrescar lista
    
    def reactivar_empleado(self):
        # Mostrar empleados desactivados
        self.cargar_empleados_en_treeview(activos=False)
        
        selected = self.empleados_tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Por favor, seleccione un empleado para reactivar")
            # Volver a mostrar empleados activos
            self.cargar_empleados_en_treeview(activos=True)
            return
        
        item = self.empleados_tree.item(selected[0])
        empleado_id = item['values'][0]
        empleado_nombre = item['values'][1]
        
        confirmar = messagebox.askyesno("Confirmar", f"¿Está seguro de que desea reactivar al empleado '{empleado_nombre}'?")
        if confirmar:
            self.cursor.execute("UPDATE empleados SET activo = 1 WHERE id = ?", (empleado_id,))
            self.conn.commit()
            messagebox.showinfo("Éxito", "Empleado reactivado correctamente")
            # Volver a mostrar empleados activos
            self.cargar_empleados_en_treeview(activos=True)
    
    def mostrar_estadisticas(self):
        # Crear ventana de estadísticas
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Estadísticas del Sistema")
        stats_window.geometry("800x600")
        
        # Frame con notebook para diferentes estadísticas
        notebook = ttk.Notebook(stats_window)
        notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Pestaña de tareas por estado
        frame_estado = ttk.Frame(notebook)
        notebook.add(frame_estado, text="Tareas por Estado")
        
        self.cursor.execute("SELECT estado, COUNT(*) FROM tareas GROUP BY estado")
        datos_estado = self.cursor.fetchall()
        
        fig1, ax1 = plt.subplots(figsize=(6, 4))
        estados = [d[0] for d in datos_estado]
        valores = [d[1] for d in datos_estado]
        
        ax1.pie(valores, labels=estados, autopct='%1.1f%%', startangle=90)
        ax1.axis('equal')
        ax1.set_title('Distribución de Tareas por Estado')
        
        canvas1 = FigureCanvasTkAgg(fig1, frame_estado)
        canvas1.draw()
        canvas1.get_tk_widget().pack(fill='both', expand=True)
        
        # Pestaña de tareas por categoría
        frame_categoria = ttk.Frame(notebook)
        notebook.add(frame_categoria, text="Tareas por Categoría")
        
        self.cursor.execute("SELECT categoria, COUNT(*) FROM tareas GROUP BY categoria")
        datos_categoria = self.cursor.fetchall()
        
        fig2, ax2 = plt.subplots(figsize=(6, 4))
        categorias = [d[0] for d in datos_categoria]
        valores = [d[1] for d in datos_categoria]
        
        ax2.bar(categorias, valores)
        ax2.set_ylabel('Cantidad')
        ax2.set_title('Tareas por Categoría')
        plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45, ha='right')
        
        canvas2 = FigureCanvasTkAgg(fig2, frame_categoria)
        canvas2.draw()
        canvas2.get_tk_widget().pack(fill='both', expand=True)
        
        # Pestaña de tareas por prioridad
        frame_prioridad = ttk.Frame(notebook)
        notebook.add(frame_prioridad, text="Tareas por Prioridad")
        
        self.cursor.execute("SELECT prioridad, COUNT(*) FROM tareas GROUP BY prioridad")
        datos_prioridad = self.cursor.fetchall()
        
        fig3, ax3 = plt.subplots(figsize=(6, 4))
        prioridades = [d[0] for d in datos_prioridad]
        valores = [d[1] for d in datos_prioridad]
        colores = ['red', 'orange', 'green']
        
        ax3.bar(prioridades, valores, color=colores)
        ax3.set_ylabel('Cantidad')
        ax3.set_title('Tareas por Prioridad')
        
        canvas3 = FigureCanvasTkAgg(fig3, frame_prioridad)
        canvas3.draw()
        canvas3.get_tk_widget().pack(fill='both', expand=True)
    
    def exportar_datos(self):
        # Obtener todas las tareas
        self.cursor.execute('''
        SELECT t.id, t.titulo, t.categoria, t.prioridad, t.estado, t.fecha_creacion, 
               t.fecha_limite, e.nombre as empleado, u.nombre as supervisor
        FROM tareas t
        LEFT JOIN empleados e ON t.empleado_id = e.id
        LEFT JOIN usuarios u ON t.supervisor_id = u.id
        ''')
        
        tareas = self.cursor.fetchall()
        
        # Crear DataFrame
        df = pd.DataFrame(tareas, columns=['ID', 'Título', 'Categoría', 'Prioridad', 'Estado', 
                                          'Fecha Creación', 'Fecha Límite', 'Empleado', 'Supervisor'])
        
        # Guardar como Excel
        try:
            df.to_excel('reporte_tareas.xlsx', index=False)
            messagebox.showinfo("Éxito", "Datos exportados correctamente a 'reporte_tareas.xlsx'")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar los datos: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaGestionTareas(root)
    root.mainloop()