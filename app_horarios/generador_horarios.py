"""mcolegio · Generador de horarios (aplicación de Windows).

Funciona sin internet:
  1. Abra el archivo de datos (.mch) que descargó de la plataforma.
  2. Revise los datos y ponga las reglas: bloques, permanencia, horas extra,
     sedes, espacios, docentes y cursos, reuniones de área, clases simultáneas,
     actividades complementarias, acompañamiento de descansos y prioridades.
  3. Arme el horario: arrastre fichas a mano, genere alternativas o combine
     (fije lo que quiera y deje que el generador complete el resto).
  4. Guarde la alternativa (.mchr) y súbala en la plataforma.
"""
import copy
import multiprocessing
import os
import queue
import re
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(AQUI))

from horarios import especiales, impresion, nucleo         # noqa: E402
from horarios.proyecto import Proyecto, trabajo_en_proceso           # noqa: E402

VERSION = '4.6.0'
TITULO = 'mcolegio · Generador de horarios'
AZUL, AZUL_CLARO, GRIS, BLANCO = '#3730a3', '#e0e7ff', '#f1f5f9', '#ffffff'
VERDE, ROJO, AMARILLO = '#dcfce7', '#fecaca', '#fef08a'
NARANJA = '#fdba74'
FIJA, SUELTA, REUNION = '#c7d2fe', '#ede9fe', '#fde68a'
BLOQUE = '#ddd6fe'
ACTIVIDAD, TURNO = '#bbf7d0', '#a5f3fc'
# Estilo (como la imagen de referencia): fondo gris claro, tarjetas blancas, azul oscuro de acento
FONDO, CARD, BORDE, TINTA = '#eef1f6', '#ffffff', '#d9dee8', '#1e293b'
NAV, NAV_SEL, ACENTO = '#ffffff', '#e0e7ff', '#312e81'
BLOQ_LIBRE, BLOQ_NO = '#4caf50', '#e53935'          # verde / rojo fuertes de las cuadrículas de bloqueo
COLOR_ESTADO = {'libre': BLOQ_LIBRE, 'no_puede': BLOQ_NO, 'prefiere_no': '#fbc02d', 'evitar': '#fb8c00',
                'preferida': '#60a5fa'}
# Colores para distinguir áreas o docentes en la cuadrícula (claros, para que se lea el texto)
PALETA = ['#bfdbfe', '#bbf7d0', '#fde68a', '#fecaca', '#ddd6fe', '#a5f3fc', '#fbcfe8', '#fed7aa', '#d9f99d',
          '#c7d2fe', '#99f6e4', '#f5d0fe', '#e2e8f0', '#fef9c3', '#bae6fd', '#ffe4e6', '#dcfce7', '#e9d5ff',
          '#fcd34d', '#86efac', '#93c5fd', '#fca5a5', '#c4b5fd', '#67e8f9', '#f9a8d4', '#fdba74', '#bef264',
          '#a5b4fc', '#5eead4', '#f0abfc']
COLOR_AREA = {'libre': BLOQ_LIBRE, 'no_puede': BLOQ_NO, 'prefiere_no': '#fbc02d', 'preferida': '#60a5fa'}
TEXTO_AREA = {'libre': '', 'no_puede': 'No van', 'prefiere_no': 'Mejor no', 'preferida': 'Preferible'}
TEXTO_ESTADO = {'libre': '', 'no_puede': 'No puede', 'prefiere_no': 'Mejor no', 'evitar': 'Mejor no +',
                'preferida': 'Preferida'}
ICONO = {'error': '✖ ', 'aviso': '⚠ ', 'info': 'ℹ '}
VERDE_SEL, AMARILLO_SEL, ROJO_SEL = '#4ade80', '#facc15', '#f87171'
COLOR_SEL = {'libre': VERDE_SEL, 'ocupado': AMARILLO_SEL, 'imposible': ROJO_SEL}


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(TITULO)
        self.geometry('1260x800')
        self.minsize(1040, 660)
        try:
            self.state('zoomed')            # pantalla completa en Windows
        except tk.TclError:
            pass
        self.p = None
        self.cola = queue.Queue()
        self.generando = False
        self._arr = None
        self._estilo()
        self._barra()
        cuerpo = tk.Frame(self, bg=FONDO)
        cuerpo.pack(fill='both', expand=True)
        # Menú lateral (como la imagen de referencia): se llena al abrir los datos
        self.menu = tk.Frame(cuerpo, bg=NAV, width=230, highlightthickness=1, highlightbackground=BORDE)
        self.menu.pack(side='left', fill='y', padx=(10, 0), pady=(0, 8))
        self.menu.pack_propagate(False)
        self.items_menu = {}
        self.paginas = {}
        self.nb = ttk.Notebook(cuerpo, style='SinPestanas.TNotebook')
        self.nb.pack(side='left', fill='both', expand=True, padx=10, pady=(0, 8))
        self.estado = ttk.Label(self, text='', anchor='w', padding=(12, 3), style='Estado.TLabel')
        self.estado.pack(fill='x')
        self._bienvenida()
        self.protocol('WM_DELETE_WINDOW', self.salir)
        self._huella_guardada = None          # cómo estaba el proyecto la última vez que se guardó
        self._huella_copia = None             # y la última copia de recuperación
        self.after(400, self._ofrecer_recuperacion)
        self.after(self.CADA_COPIA * 1000, self._copia_automatica)

    # --- Guardado automático y recuperación ------------------------------------------------------------------------
    CADA_COPIA = 120                          # segundos entre copias de recuperación

    @staticmethod
    def carpeta_recuperacion():
        base = (os.environ.get('MCOLEGIO_RECUPERACION') or os.environ.get('LOCALAPPDATA') or
                os.path.join(os.path.expanduser('~'), '.local', 'share'))
        ruta = os.path.join(base, 'mcolegio_horarios') if not os.environ.get('MCOLEGIO_RECUPERACION') else base
        os.makedirs(ruta, exist_ok=True)
        return ruta

    def _rutas_recuperacion(self):
        c = self.carpeta_recuperacion()
        return os.path.join(c, 'recuperacion.mchp'), os.path.join(c, 'recuperacion.json')

    @staticmethod
    def _huella(texto):
        import hashlib
        return hashlib.sha1(texto.encode('utf-8')).hexdigest()

    def _copia_automatica(self):
        """Cada dos minutos, si hubo cambios, guarda una copia aparte (no toca el archivo del usuario)."""
        try:
            if self.p and not self.generando:
                texto = self.p.a_texto()
                h = self._huella(texto)
                if h not in (self._huella_guardada, self._huella_copia):
                    import json
                    rp, rm = self._rutas_recuperacion()
                    self.p.escribir(rp, texto)
                    with open(rm, 'w', encoding='utf-8') as fh:
                        json.dump({'ruta': self.p.ruta, 'fecha': time.strftime('%Y-%m-%d %H:%M'),
                                   'colegio': self.p.datos.colegio.get('nombre', '')}, fh, ensure_ascii=False)
                    self._huella_copia = h
        except Exception:                                  # noqa: BLE001 (una copia fallida no debe molestar)
            pass
        try:
            self.after(self.CADA_COPIA * 1000, self._copia_automatica)
        except tk.TclError:
            pass

    def _borrar_recuperacion(self):
        for r in self._rutas_recuperacion():
            try:
                os.remove(r)
            except OSError:
                pass

    def _ofrecer_recuperacion(self):
        import json
        rp, rm = self._rutas_recuperacion()
        if self.p or not os.path.exists(rp):
            return
        try:
            with open(rm, encoding='utf-8') as fh:
                meta = json.load(fh)
        except (OSError, ValueError):
            meta = {}
        if not messagebox.askyesno(TITULO, 'El programa se cerró sin guardar'
                                   + (f' el {meta["fecha"]}' if meta.get('fecha') else '')
                                   + (f' ({meta["colegio"]})' if meta.get('colegio') else '')
                                   + '.\n\n¿Recuperar ese trabajo?'):
            return self._borrar_recuperacion()
        try:
            p = Proyecto.abrir(rp)
        except (nucleo.ArchivoInvalido, OSError, KeyError, ValueError) as e:
            self._borrar_recuperacion()
            return messagebox.showerror(TITULO, f'No se pudo recuperar: {e}')
        p.ruta = meta.get('ruta') if meta.get('ruta') and os.path.isdir(os.path.dirname(meta['ruta'])) else None
        self.cargar(p)
        self._huella_guardada = None
        self.avisar('Trabajo recuperado. Guárdelo (💾) para no perderlo.' +
                    (f' Se guardará en {p.ruta}' if p.ruta else ''))

    def hay_cambios(self):
        return bool(self.p) and self._huella(self.p.a_texto()) != self._huella_guardada

    def _estilo(self):
        """Tema moderno (Sun Valley, tipo Windows 11) si está; si no, uno claro hecho aquí."""
        self.configure(bg=FONDO)
        estilo = ttk.Style(self)
        self.acento = 'Acento.TButton'
        try:
            import sv_ttk
            sv_ttk.set_theme('light')
            self.acento = 'Accent.TButton'          # el botón azul del tema (letra blanca sobre azul)
        except Exception:
            try:
                estilo.theme_use('clam')
            except tk.TclError:
                pass
            estilo.configure('.', background=FONDO, font=('Segoe UI', 9))
            estilo.configure('TButton', padding=(10, 5), relief='flat', background='#ffffff', bordercolor=BORDE)
            estilo.map('TButton', background=[('active', '#e2e8f0')])
            estilo.configure('TEntry', fieldbackground='#ffffff')
            estilo.configure('Treeview', background='#ffffff', fieldbackground='#ffffff', bordercolor=BORDE)
            estilo.configure('Treeview.Heading', background='#e2e8f0', font=('Segoe UI', 9, 'bold'))
        estilo.configure('TButton', padding=(7, 3))
        estilo.configure('Pagina.TFrame', background=FONDO)
        estilo.configure('Pagina.TLabel', background=FONDO, foreground=TINTA, font=('Segoe UI', 15, 'bold'))
        estilo.configure('AyudaPagina.TLabel', background=FONDO, foreground='#475569')
        estilo.configure('Titulo.TLabel', font=('Segoe UI', 13, 'bold'))
        estilo.configure('Sub.TLabel', font=('Segoe UI', 10, 'bold'))
        estilo.configure('Ayuda.TLabel', foreground='#555')
        estilo.configure('Estado.TLabel', background=FONDO)
        estilo.configure('Treeview', rowheight=26)
        estilo.configure('Acento.TButton', foreground='#ffffff', background=ACENTO, font=('Segoe UI', 10, 'bold'))
        estilo.map('Acento.TButton', background=[('active', '#4338ca')], foreground=[('active', '#ffffff')])
        # Las páginas se escogen con el menú lateral: el cuaderno no muestra pestañas
        try:
            estilo.layout('SinPestanas.TNotebook.Tab', [])
            estilo.configure('SinPestanas.TNotebook', borderwidth=0, background=FONDO)
        except tk.TclError:
            pass

    # --- Menú lateral ----------------------------------------------------------------
    PAGINAS = [('marco', '1. Tiempos y marco', 'tab_marco'), ('materias', '2. Materias', 'tab_materias'),
               ('cursos', '3. Grados y cursos', 'tab_cursos'), ('profesores', '4. Profesores', 'tab_docentes'),
               ('salones', '5. Salones', 'tab_salones'), ('bloques', '6. Bloques y agrupaciones', 'tab_bloques'),
               ('asignacion', '7. Asignación académica', 'tab_datos'),
               ('reglas', '8. Reglas y prioridades', 'tab_reglas'),
               ('reuniones', '9. Reuniones y clases juntas', 'tab_grupos'),
               ('actividades', '10. Actividades, descansos y portería', 'tab_tareas'), ('horario', '11. Horario', 'tab_horario')]

    ICONOS = {'marco': '⏱', 'materias': '📚', 'cursos': '🎓', 'profesores': '👤', 'salones': '🚪', 'bloques': '🏫',
              'asignacion': '📋', 'reglas': '⚙', 'reuniones': '🤝', 'actividades': '🎯', 'horario': '🗓'}

    def _armar_menu(self):
        """Menú lateral. Se puede plegar («): quedan solo los íconos y, al pasar el mouse, dice qué es cada uno."""
        for w in self.menu.winfo_children():
            w.destroy()
        self.items_menu = {}
        plegado = self.__dict__.get('menu_plegado', False)
        self.menu.configure(width=58 if plegado else 230)
        boton = tk.Label(self.menu, text='»' if plegado else '«  Ocultar menú', bg=NAV, fg='#64748b', cursor='hand2',
                         font=('Segoe UI', 10, 'bold'), anchor='center' if plegado else 'w', padx=14, pady=6)
        boton.pack(fill='x', padx=4, pady=(6, 0))
        boton.bind('<Button-1>', lambda e: self.plegar_menu())
        self._ayuda_flotante(boton, 'Mostrar el menú' if plegado else 'Ocultar el menú (deja más espacio)')
        if not plegado:
            tk.Label(self.menu, text='Planificación', bg=NAV, fg='#64748b', font=('Segoe UI', 9, 'bold')).pack(
                anchor='w', padx=14, pady=(8, 4))
        for clave, titulo, _ in self.PAGINAS:
            if clave == 'asignacion' and not plegado:
                tk.Label(self.menu, text='Reglas y horario', bg=NAV, fg='#64748b', font=('Segoe UI', 9, 'bold')).pack(
                    anchor='w', padx=14, pady=(14, 4))
            icono = self.ICONOS.get(clave, '•')
            it = tk.Label(self.menu, text=icono if plegado else f'{icono}  {titulo}', bg=NAV, fg=TINTA,
                          anchor='center' if plegado else 'w', padx=10 if plegado else 12, pady=7, cursor='hand2',
                          font=('Segoe UI Emoji', 13) if plegado else ('Segoe UI', 10))
            it.pack(fill='x', padx=4, pady=1)
            it.bind('<Button-1>', lambda e, c=clave: self.ir(c))
            self._ayuda_flotante(it, titulo)
            self.items_menu[clave] = it
        if not plegado:
            tk.Label(self.menu, text=f'Versión {VERSION}', bg=NAV, fg='#94a3b8').pack(side='bottom', pady=8)
        actual = self.__dict__.get('pagina_actual')
        if actual:
            self._marcar_menu(actual)

    def plegar_menu(self):
        self.menu_plegado = not self.__dict__.get('menu_plegado', False)
        self._armar_menu()

    def _ayuda_flotante(self, w, texto):
        """Un letrerito al pasar el mouse por encima (para los íconos del menú plegado)."""
        def entrar(e):
            salir(None)
            t = tk.Toplevel(self)
            t.overrideredirect(True)
            t.geometry(f'+{e.x_root + 16}+{e.y_root + 8}')
            tk.Label(t, text=texto, bg='#1e293b', fg='white', padx=8, pady=4, font=('Segoe UI', 9)).pack()
            w._letrero = t

        def salir(e):
            t = w.__dict__.get('_letrero')
            if t is not None:
                try:
                    t.destroy()
                except tk.TclError:
                    pass
                w._letrero = None
        w.bind('<Enter>', entrar, add='+')
        w.bind('<Leave>', salir, add='+')
        w.bind('<Button-1>', salir, add='+')

    def _marcar_menu(self, clave):
        for c, it in self.items_menu.items():
            it.configure(bg=NAV_SEL if c == clave else NAV, fg=ACENTO if c == clave else TINTA)

    def ir(self, clave):
        """Muestra una página (por su clave: 'marco', 'materias', …, 'horario'). Todas van dentro del programa;
        el horario además se puede ver en otras ventanas con «🗗»."""
        f = self.paginas.get(clave)
        if f is None:
            return
        try:
            self.nb.select(f)
        except tk.TclError:
            pass
        self.pagina_actual = clave
        self._marcar_menu(clave)

    def _encima(self):
        """La ventana sobre la que deben salir las ventanitas (el horario va dentro de la principal)."""
        return self

    def _ver_principal(self):
        """☰ en el horario: muestra u oculta el menú lateral (más espacio para las cuadrículas)."""
        self.plegar_menu()

    def abrir_horario(self):
        """El horario es una página más (pestaña dentro del programa)."""
        self.ir('horario')

    def _construir_paginas(self, menos=()):
        """Arma las páginas (todas, o todas menos las de `menos`) y las registra para el menú."""
        for clave, _, fn in self.PAGINAS:
            if clave in menos:
                continue
            getattr(self, fn)()
            if clave != 'horario':
                self.paginas[clave] = self.nb.tabs()[-1]

    # ------------------------------------------------------------------
    def avisar(self, texto, error=False):
        self.estado.configure(text=texto, foreground='#b42318' if error else '#14532d')
        e = self.__dict__.get('estado_h')
        if e is not None:
            try:
                e.configure(text=texto, foreground='#b42318' if error else '#14532d')
            except tk.TclError:
                pass

    def _barra(self):
        b = ttk.Frame(self, padding=8)
        b.pack(fill='x')
        ttk.Button(b, text='📂 Abrir datos del colegio (.mch)', command=self.abrir_datos).pack(side='left')
        ttk.Button(b, text='Abrir proyecto', command=self.abrir_proyecto).pack(side='left', padx=4)
        ttk.Button(b, text='💾 Guardar proyecto', command=self.guardar).pack(side='left')
        ttk.Button(b, text='Actualizar datos', command=self.actualizar_datos).pack(side='left', padx=4)
        ttk.Button(b, text='Generar horario ⚡', style=self.acento, command=self._generar_desde_barra).pack(
            side='left', padx=(10, 0))
        self.lbl_colegio = ttk.Label(b, text='Sin datos abiertos', style='Titulo.TLabel')
        self.lbl_colegio.pack(side='right')

    def _generar_desde_barra(self):
        if not self.p:
            return messagebox.showinfo(TITULO, 'Primero abra los datos del colegio (.mch).')
        self.ir('horario')
        self.generar()

    def _bienvenida(self):
        f = ttk.Frame(self.nb, padding=30)
        self.nb.add(f, text='Inicio')
        ttk.Label(f, text='Generador de horarios', style='Titulo.TLabel').pack(anchor='w')
        texto = ('1. En la plataforma, entre a Horarios y descargue «Datos del colegio (.mch)».\n'
                 '   (Si pidió a los docentes su disponibilidad en la plataforma, ya viene en ese archivo.)\n'
                 '2. Aquí, toque «Abrir datos del colegio» y escoja ese archivo.\n'
                 '3. Menú de la izquierda, 1 a 10: revise los datos y ponga las reglas del colegio.\n'
                 '4. «11. Horario»: arrastre fichas a mano, genere alternativas o combine las dos cosas.\n'
                 '5. Guarde la alternativa «para la plataforma» (.mchr) y súbala en Horarios → Importar.\n\n'
                 'Consejo: ponga «no puede» solo cuando de verdad no se pueda. Para lo demás use «mejor no»:\n'
                 'así el generador tiene espacio para moverse y encuentra horarios mejores.\n\n'
                 'Guarde el proyecto (.mchp) para seguir otro día sin perder lo que lleva.')
        ttk.Label(f, text=texto, justify='left').pack(anchor='w', pady=12)
        ttk.Button(f, text='📂 Abrir datos del colegio', command=self.abrir_datos).pack(anchor='w')
        ttk.Label(f, text=f'Versión {VERSION}', style='Ayuda.TLabel').pack(anchor='w', pady=(20, 0))

    def cargar(self, proyecto):
        self.p = proyecto
        self._huella_guardada = self._huella(proyecto.a_texto()) if proyecto.ruta else None
        self.lbl_colegio.config(text=self.p.datos.colegio['nombre'])
        for t in self.nb.tabs():
            self.nb.forget(t)
        self.paginas = {}
        self._construir_paginas()
        self._armar_menu()
        self.ir('marco')
        disp = len(self.p.disponibilidad_plataforma())
        self.avisar('Datos abiertos. Empiece por «1. Tiempos y marco» y siga el menú de la izquierda.' +
                    (f' Trae la disponibilidad que marcaron {disp} docente(s) en la plataforma.' if disp else ''))

    # --- Archivos -------------------------------------------------------
    def abrir_datos(self):
        ruta = filedialog.askopenfilename(title='Datos del colegio', filetypes=[('Datos de mcolegio', '*.mch'), ('Todos', '*.*')])
        if ruta:
            try:
                self.cargar(Proyecto.abrir_datos(ruta))
            except (nucleo.ArchivoInvalido, OSError, KeyError) as e:
                messagebox.showerror(TITULO, f'No se pudo abrir: {e}')

    def abrir_proyecto(self):
        ruta = filedialog.askopenfilename(title='Proyecto', filetypes=[('Proyecto de horario', '*.mchp'), ('Todos', '*.*')])
        if ruta:
            try:
                self.cargar(Proyecto.abrir(ruta))
            except (nucleo.ArchivoInvalido, OSError, KeyError) as e:
                messagebox.showerror(TITULO, f'No se pudo abrir: {e}')

    def guardar(self):
        if not self.p:
            return
        ruta = self.p.ruta or filedialog.asksaveasfilename(title='Guardar proyecto', defaultextension='.mchp',
                                                           filetypes=[('Proyecto de horario', '*.mchp')],
                                                           initialfile='horario.mchp')
        if ruta:
            self.p.guardar(ruta)
            self._huella_guardada = self._huella(self.p.a_texto())
            self._borrar_recuperacion()
            self.avisar(f'Proyecto guardado en {ruta}')

    def actualizar_datos(self):
        if not self.p:
            return self.abrir_datos()
        ruta = filedialog.askopenfilename(title='Datos nuevos del colegio', filetypes=[('Datos de mcolegio', '*.mch')])
        if ruta:
            try:
                self.cargar(self.p.actualizar_datos(ruta))
                self.avisar('Datos actualizados. Se conservaron las reglas.')
            except (nucleo.ArchivoInvalido, OSError) as e:
                messagebox.showerror(TITULO, str(e))

    def salir(self):
        if self.generando and not messagebox.askyesno(TITULO, 'Se está generando un horario. ¿Salir de todas formas?'):
            return
        if self.generando:
            self.detener()
        if self.p and self.hay_cambios():
            r = messagebox.askyesnocancel(TITULO, '¿Guardar los cambios antes de salir?')
            if r is None:
                return
            if r:
                self.guardar()
                if self.hay_cambios():         # canceló el «Guardar como»
                    return
        self._borrar_recuperacion()
        self.destroy()

    # Utilidades de tablas
    def _tabla(self, padre, columnas, alto=None):
        marco = ttk.Frame(padre)
        tv = ttk.Treeview(marco, columns=[c for c, _, _ in columnas], show='headings', height=alto or 10)
        for c, t, w in columnas:
            tv.heading(c, text=t)
            tv.column(c, width=w, anchor='w' if w > 120 else 'center')
        # Las barras van primero: así, aunque se estire una columna, siempre se ven
        sb = ttk.Scrollbar(marco, orient='vertical', command=tv.yview)
        sx = ttk.Scrollbar(marco, orient='horizontal', command=tv.xview)
        tv.configure(yscrollcommand=sb.set, xscrollcommand=sx.set)
        sb.pack(side='right', fill='y')
        sx.pack(side='bottom', fill='x')
        tv.pack(side='left', fill='both', expand=True)
        return marco, tv

    def _numero(self, padre, texto, valor, desde, hasta, al_cambiar, paso=1):
        f = ttk.Frame(padre)
        ttk.Label(f, text=texto).pack(side='left')
        var = tk.StringVar(value=str(valor))
        sp = ttk.Spinbox(f, from_=desde, to=hasta, increment=paso, width=5, textvariable=var)
        sp.pack(side='left', padx=6)

        def cambio(*_):
            try:
                al_cambiar(float(var.get()) if paso != 1 else int(var.get()))
            except ValueError:
                pass
        var.trace_add('write', cambio)
        return f

    def _opcion_dias(self, padre, texto, valor, especial, al_cambiar, hasta=5):
        """Lista: la primera opción es la especial (None: regla general o sin límite); luego 0, 1, 2…
        Así el 0 quiere decir de verdad «ningún día»."""
        f = ttk.Frame(padre)
        ttk.Label(f, text=texto).pack(side='left')
        valores = [None] + list(range(0, hasta + 1))
        cb = ttk.Combobox(f, state='readonly', width=max(14, len(especial) + 2),
                          values=[especial] + [f'{n} día{"s" if n != 1 else ""}' for n in valores[1:]])
        cb.current(valores.index(valor) if valor in valores else 0)
        cb.bind('<<ComboboxSelected>>', lambda e: al_cambiar(valores[cb.current()]))
        cb.pack(side='left', padx=6)
        return f

    # Filtros por grado, área y docente (para las tablas)
    def _filtros(self, padre, cuales, al_cambiar, apilar=False):
        """Una fila de filtros (o uno debajo del otro, con apilar). Devuelve acepta(asignacion) -> bool."""
        D = self.p.datos
        fila = ttk.Frame(padre)
        fila.pack(fill='x', pady=(4, 0))
        ttk.Label(fila, text='Filtrar:').pack(side='top' if apilar else 'left', anchor='w')
        cajas = {}
        opciones = {}
        if 'nivel' in cuales:
            hay = {nucleo.nivel_de_grado(c.get('grado')) for c in D.crudo['cursos']}
            opciones['nivel'] = [('', 'Todos los niveles')] + [
                (k, n) for k, n in nucleo.NIVELES if k in hay or (k == 'BACH' and len(hay & {'BAS', 'MED'}) == 2)]
        if 'grado' in cuales:
            gs = sorted({c.get('grado') for c in D.crudo['cursos']}, key=lambda g: (g is None, g if g is not None else 0))
            opciones['grado'] = [('', 'Todos los grados')] + [(g, nombre_grado(g)) for g in gs]
        if 'area' in cuales:
            opciones['area'] = [('', 'Todas las áreas')] + [(a, a) for a in sorted(D.areas)]
        if 'materia' in cuales:
            usadas = {a['materia'] for a in D.asignaciones.values()}
            opciones['materia'] = [('', 'Todas las materias')] + sorted(
                ((m, D.nombre_materia(m)) for m in usadas), key=lambda x: x[1])
        if 'docente' in cuales:
            con = {a.get('docente') for a in D.asignaciones.values() if a.get('docente')}
            opciones['docente'] = [('', 'Todos los docentes')] + [
                (d['id'], d['nombre']) for d in sorted(D.docentes.values(), key=lambda d: d['nombre']) if d['id'] in con]
        for clave in cuales:
            if clave == 'buscar':
                continue
            cb = ttk.Combobox(fila, state='readonly', width=24 if clave in ('docente', 'materia', 'nivel') else 18,
                              values=[n for _, n in opciones[clave]])
            cb.current(0)
            if apilar:
                cb.pack(side='top', fill='x', pady=1)
            else:
                cb.pack(side='left', padx=3)
            cb.bind('<<ComboboxSelected>>', lambda e: al_cambiar())
            cajas[clave] = cb
        var_buscar = tk.StringVar()
        if 'buscar' in cuales:
            ttk.Label(fila, text='Buscar:').pack(side='left', padx=(8, 2))
            ttk.Entry(fila, textvariable=var_buscar, width=18).pack(side='left')
            var_buscar.trace_add('write', lambda *_: al_cambiar())

        def valor(clave):
            cb = cajas.get(clave)
            if cb is None:
                return ''
            k = cb.current()
            return opciones[clave][k][0] if k is not None and 0 <= k < len(opciones[clave]) else ''

        def acepta(a=None, materia=None, docente=None, curso=None):
            if a is not None:
                materia, docente, curso = a['materia'], a.get('docente'), a['curso']
            g, ar, d, m = valor('grado'), valor('area'), valor('docente'), valor('materia')
            nv = valor('nivel')
            if m != '' and materia is not None and materia != m:
                return False
            if nv != '' and curso is not None and not nucleo.grado_en_nivel(D.cursos.get(curso, {}).get('grado'), nv):
                return False
            if g != '' and curso is not None and D.cursos.get(curso, {}).get('grado') != g:
                return False
            if ar != '' and materia is not None and D.materias.get(materia, {}).get('area') != ar:
                return False
            if d != '' and docente is not None and docente != d:
                return False
            q = (var_buscar.get() or '').strip().lower()
            if q:
                texto = ' '.join([D.nombre_curso(curso) if curso is not None else '',
                                  D.nombre_materia(materia) if materia is not None else '',
                                  D.nombre_docente(docente) if docente else '']).lower()
                if q not in texto:
                    return False
            return True
        acepta.valor = valor
        return acepta

    # --- 1. Datos ---------------------------------------------------------
    def tab_datos(self):
        f = self._pagina('7. Asignación académica')
        ttk.Label(f, text='Doble clic en una columna para cambiarla. «Bloques»: cómo se reparten las horas, '
                          'por ejemplo 2+2+1 (vacío = lo de la materia). «Hora extra»: cuántas de esas horas son extra '
                          '(no cuentan en la permanencia).', style='Ayuda.TLabel').pack(anchor='w')
        bot = ttk.Frame(f)
        bot.pack(anchor='w', pady=(4, 0))
        ttk.Button(bot, text='✂ Dividir en bloques automáticamente (2+2+1…)', command=self._dividir_bloques).pack(side='left')
        ttk.Button(bot, text='Quitar todos los bloques', command=self._quitar_bloques).pack(side='left', padx=4)
        ttk.Label(bot, text='Solo llena las clases que no tienen bloques; las que ya tienen se respetan.',
                  style='Ayuda.TLabel').pack(side='left', padx=6)
        self.filtro_datos = self._filtros(f, ('nivel', 'grado', 'area', 'materia', 'docente', 'buscar'),
                                          lambda: self._llenar_datos())
        cuerpo = ttk.Panedwindow(f, orient='horizontal')
        cuerpo.pack(fill='both', expand=True, pady=6)
        marco, self.tv_asig = self._tabla(cuerpo, [
            ('curso', 'Curso', 80), ('materia', 'Materia', 170), ('docente', 'Docente', 190), ('horas', 'Horas', 55),
            ('bloques', 'Bloques', 80), ('extra', 'Hora extra', 85), ('partir', 'Si no cabe', 90),
            ('salon', 'Salón', 130)], 20)
        cuerpo.add(marco, weight=3)
        self.tv_asig.bind('<Double-1>', self._editar_asig)
        der = ttk.Frame(cuerpo, padding=(10, 0))
        cuerpo.add(der, weight=2)
        ttk.Label(der, text='Revisión', style='Titulo.TLabel').pack(anchor='w')
        self.txt_diag = tk.Text(der, wrap='word', height=20, relief='flat', background=GRIS, font=('Segoe UI', 9))
        self.txt_diag.pack(fill='both', expand=True)
        self._llenar_datos()

    def _llenar_datos(self):
        D, c = self.p.datos, self.p.cond
        self.tv_asig.delete(*self.tv_asig.get_children())
        orden = {x['id']: i for i, x in enumerate(D.crudo['cursos'])}
        filtro = getattr(self, 'filtro_datos', None)
        for a in sorted(D.asignaciones.values(), key=lambda a: (orden.get(a['curso'], 0), D.nombre_materia(a['materia']))):
            if filtro and not filtro(a):
                continue
            r = c['asignaciones'].get(str(a['id']), {})
            self.tv_asig.insert('', 'end', iid=str(a['id']), values=(
                D.nombre_curso(a['curso']), D.nombre_materia(a['materia']), D.nombre_docente(a.get('docente')),
                D.ih(a['id'], c), r.get('bloques') or '',
                (lambda k, n: '' if not k else ('Todas' if k >= n else f'{k} de {n}'))(
                    nucleo.horas_extra(c, a['id'], D.ih(a['id'], c)), D.ih(a['id'], c)),
                'No partir' if r.get('dividir') is False else 'Partir',
                nucleo.nombre_salon(c, r.get('salon')) or ''))
        diag = nucleo.diagnostico(D, c)
        t = self.txt_diag
        t.config(state='normal')
        t.delete('1.0', 'end')
        t.insert('end', f'{len(D.cursos)} cursos · {len(D.docentes)} docentes · {len(D.asignaciones)} asignaciones\n\n')
        t.insert('end', '✔ Todo listo para generar.\n\n' if not diag else '')
        for nivel in ('error', 'aviso', 'info'):
            for n, texto in diag:
                if n == nivel:
                    t.insert('end', ICONO[nivel] + texto + '\n')
        if diag:
            t.insert('end', '\n✖ impide generar completo · ⚠ puede dificultar · ℹ para tener en cuenta\n')
        t.insert('end', '\nCarga de los docentes (clase + extra):\n')
        for d in sorted(D.docentes.values(), key=lambda d: d['nombre']):
            base, extra, sedes = self.p.resumen_docente(d['id'])
            if base or extra:
                t.insert('end', f'  {d["nombre"]}: {base} h' + (f' + {extra} extra' if extra else '') +
                         (f' · sedes: {", ".join(sedes)}' if len(sedes) > 1 else '') + '\n')
        t.config(state='disabled')

    def _dividir_bloques(self):
        n = self.p.dividir_en_bloques()
        self._llenar_datos()
        self.avisar(f'{n} clase(s) quedaron en bloques de 2 horas. Puede cambiar cualquiera con doble clic en «Bloques».')

    def _quitar_bloques(self):
        if messagebox.askyesno(TITULO, '¿Quitar los bloques de todas las clases? Quedan en horas sueltas '
                                       '(o con los bloques de su materia, si los tiene).'):
            n = self.p.quitar_bloques()
            self._llenar_datos()
            self.avisar(f'Se quitaron los bloques de {n} clase(s).')

    def _editar_asig(self, ev):
        aid = self.tv_asig.identify_row(ev.y)
        col = self.tv_asig.identify_column(ev.x)
        if not aid:
            return
        aid = int(aid)
        r = self.p.asig(aid)
        if col == '#4':
            n = simpledialog.askinteger(TITULO, 'Horas semanales:', initialvalue=self.p.datos.ih(aid, self.p.cond),
                                        minvalue=0, maxvalue=20, parent=self)
            if n is not None:
                self.p.poner_ih(aid, n)
        elif col == '#5':
            t = simpledialog.askstring(TITULO, 'Bloques (ej.: 2+2+1). Vacío = lo de la materia:',
                                       initialvalue=r.get('bloques') or '', parent=self)
            if t is not None:
                if t.strip() and not nucleo.patron(t):
                    messagebox.showwarning(TITULO, 'Escríbalo así: 2+2+1 (bloques de 1 a 4 horas).')
                else:
                    r['bloques'] = t.strip()
        elif col == '#6':
            ih = self.p.datos.ih(aid, self.p.cond)
            n = simpledialog.askinteger(TITULO, f'¿Cuántas de las {ih} horas son horas extra? (0 = ninguna)\n'
                                                'Las horas extra no cuentan en la permanencia del docente.',
                                        initialvalue=nucleo.horas_extra(self.p.cond, aid, ih), minvalue=0, maxvalue=ih,
                                        parent=self)
            if n is not None:
                r['extra_horas'] = n
                r.pop('extra', None)
        elif col == '#7':
            r['dividir'] = r.get('dividir') is False
        elif col == '#8':
            return self._salon_de_clase(aid)
        self._llenar_datos()

    def _salon_de_clase(self, aid):
        """Ventanita para escoger el salón de una clase (manda sobre el de la materia, profesor y curso)."""
        D = self.p.datos
        a = D.asignaciones[aid]
        r = self.p.asig(aid)
        v = tk.Toplevel(self)
        v.title('Salón de la clase')
        v.transient(self)
        cuerpo = ttk.Frame(v, padding=12)
        cuerpo.pack(fill='both', expand=True)
        ttk.Label(cuerpo, text=f'{D.nombre_materia(a["materia"])} · {D.nombre_curso(a["curso"])}',
                  style='Sub.TLabel').pack(anchor='w')
        ttk.Label(cuerpo, text='Este salón manda sobre el de la materia, el del profesor y el del curso.',
                  style='Ayuda.TLabel').pack(anchor='w', pady=(2, 6))

        def guardar(val):
            if val:
                r['salon'] = val
            else:
                r.pop('salon', None)
            self._llenar_datos()
        self._combo_salon(cuerpo, r.get('salon'), guardar).pack(anchor='w')
        ttk.Button(cuerpo, text='Cerrar', command=v.destroy).pack(anchor='e', pady=(10, 0))
        return v

    # --- 2. Reglas ---------------------------------------------------------
    def tab_reglas(self):
        c = self.p.cond
        f = self._pagina('8. Reglas y prioridades')
        sub = ttk.Notebook(f)
        sub.pack(fill='both', expand=True)
        hoja_reglas = ttk.Frame(sub, padding=10)
        hoja_prior = ttk.Frame(sub, padding=10)
        sub.add(hoja_reglas, text='  Reglas  ')
        sub.add(hoja_prior, text='  Prioridades  ')
        self.sub_reglas = sub
        gen = ttk.LabelFrame(hoja_reglas, text='Reglas generales', padding=10)
        gen.pack(fill='x')

        def poner(k):
            return lambda v: c.__setitem__(k, v)
        self._numero(gen, 'Permanencia diaria de los docentes (horas, 0 = sin control; oficiales: 6):',
                     c.get('permanencia_horas') or 0, 0, 12, poner('permanencia_horas'), 0.5).grid(row=0, column=0, sticky='w')
        self._numero(gen, 'Minutos para cambiar de sede:', c.get('desplazamiento') or 0, 0, 180,
                     poner('desplazamiento')).grid(row=0, column=1, sticky='w', padx=20)
        self._numero(gen, 'Máximo de horas seguidas de un docente (0 = sin límite):', c.get('max_seguidas') or 0, 0, 10,
                     poner('max_seguidas')).grid(row=1, column=0, sticky='w', pady=4)
        self._numero(gen, 'Máximo de horas de una materia en un día:', c.get('max_por_dia') or 2, 1, 6,
                     poner('max_por_dia')).grid(row=1, column=1, sticky='w', padx=20)
        self._numero(gen, 'Con horas extra, el día del docente puede alargarse hasta (horas más de la permanencia; '
                          '0 = sin límite):', c.get('permanencia_extra', 2) or 0, 0, 6, poner('permanencia_extra'),
                     0.5).grid(row=5, column=0, columnspan=2, sticky='w', pady=(6, 0))
        self._numero(gen, 'Mínimo de clases de un docente los días que viene (0 = sin mínimo; así nadie viene por una '
                          'sola clase):', c.get('min_dia_docente') or 0, 0, 8, poner('min_dia_docente')).grid(
            row=9, column=0, columnspan=2, sticky='w', pady=(8, 0))
        comp = c.setdefault('compensar', {'activa': False, 'max': 1})
        fila_cp = ttk.Frame(gen)
        fila_cp.grid(row=7, column=0, columnspan=2, sticky='w', pady=(8, 0))
        var_cp = tk.BooleanVar(value=bool(comp.get('activa')))
        ttk.Checkbutton(fila_cp, text='Compensar: un docente SIN horas extra puede tener un día hasta',
                        variable=var_cp, command=lambda: comp.__setitem__('activa', var_cp.get())).pack(side='left')
        var_cpm = tk.StringVar(value=f"{float(comp.get('max') or 1):g}")
        ttk.Spinbox(fila_cp, from_=0.5, to=3, increment=0.5, width=4, textvariable=var_cpm).pack(side='left', padx=4)

        def cambio_cpm(*_):
            try:
                comp['max'] = max(0.5, float(var_cpm.get().replace(',', '.')))
            except ValueError:
                pass
        var_cpm.trace_add('write', cambio_cpm)
        ttk.Label(fila_cp, text='hora(s) más largo que su permanencia (o con la 1.ª y la última), si la semana no pasa de '
                                'permanencia × días').pack(side='left')
        bajo_cp = ttk.Frame(gen)
        bajo_cp.grid(row=8, column=0, columnspan=2, sticky='w')
        self._opcion_dias(bajo_cp, '      Máximo de días largos (ej.: días de 7 h de permanencia) a la semana por docente:',
                          nucleo.max_dias_largos_general(c), 'Sin límite (los que quepan)',
                          lambda v: comp.update({'max_dias_largos': v, 'max_dias': 0})).pack(anchor='w', pady=(2, 0))
        ttk.Label(bajo_cp, text='      Ej.: 6 h × 5 días = 30 h a la semana. Dos días de 7 h se pagan con un día de 4 h o con '
                                'dos de 5 h, como mejor encaje. Un día sin clases cuenta 0 h.',
                  style='Ayuda.TLabel').pack(anchor='w')
        ttk.Label(gen, text='Un docente con horas extra puede tener tantos «días largos» (más que su permanencia, o con la '
                            '1.ª y la última hora) como horas extra tenga: con 2 extra, máximo 2 días. Si caben dentro de '
                            'la jornada, mejor.', style='Ayuda.TLabel', wraplength=900).grid(row=6, column=0, columnspan=2,
                                                                                      sticky='w')
        bg = c.setdefault('bloques_general', {'activa': False, 'desde': 2})
        fila_bl = ttk.Frame(gen)
        fila_bl.grid(row=3, column=0, columnspan=2, sticky='w', pady=(6, 0))
        var_bl = tk.BooleanVar(value=bool(bg.get('activa')))

        def cambio_bloques():
            bg['activa'] = var_bl.get()
            self._llenar_materias()
        ttk.Checkbutton(fila_bl, text='Dar prioridad a los bloques: las materias de', variable=var_bl,
                        command=cambio_bloques).pack(side='left')
        var_desde = tk.StringVar(value=str(bg.get('desde') or 2))
        ttk.Spinbox(fila_bl, from_=2, to=10, width=3, textvariable=var_desde).pack(side='left', padx=4)

        def cambio_desde(*_):
            try:
                bg['desde'] = max(2, int(var_desde.get()))
            except ValueError:
                pass
        var_desde.trace_add('write', cambio_desde)
        ttk.Label(fila_bl, text='horas o más van en bloques de 2 horas seguidas (2+2+1…); si no cabe, se parte').pack(side='left')
        ttk.Label(fila_bl, text='· una materia con «1+1+1» en Bloques queda por fuera', style='Ayuda.TLabel').pack(side='left', padx=6)
        fila_bd = ttk.Frame(gen)
        fila_bd.grid(row=4, column=0, columnspan=2, sticky='w', pady=(6, 0))
        ttk.Label(fila_bd, text='¿Un bloque puede quedar partido por el descanso? (ej.: una hora antes y otra después)').pack(side='left')
        self.cb_bd = ttk.Combobox(fila_bd, state='readonly', width=30,
                                  values=['Preguntar al generar', 'Sí, puede quedar partido', 'No, siempre seguidas'])
        self.cb_bd.current({None: 0, True: 1, False: 2}.get(c.get('bloque_descanso'), 0))
        self.cb_bd.pack(side='left', padx=6)
        self.cb_bd.bind('<<ComboboxSelected>>',
                        lambda e: c.__setitem__('bloque_descanso', [None, True, False][self.cb_bd.current()]))
        ex = c.setdefault('excluyente', {'activa': False, 'a': 1, 'b': 7, 'obligatoria': True})
        fila_ex = ttk.Frame(gen)
        fila_ex.grid(row=2, column=0, columnspan=2, sticky='w', pady=(6, 0))
        var_ex = tk.BooleanVar(value=bool(ex.get('activa')))
        ttk.Checkbutton(fila_ex, text='Si un docente tiene la hora', variable=var_ex,
                        command=lambda: ex.__setitem__('activa', var_ex.get())).pack(side='left')
        var_b = tk.StringVar(value=str(ex.get('b') or 7))
        ttk.Spinbox(fila_ex, from_=1, to=12, width=3, textvariable=var_b).pack(side='left', padx=4)
        ttk.Label(fila_ex, text='no tiene la hora').pack(side='left')
        var_a = tk.StringVar(value=str(ex.get('a') or 1))
        ttk.Spinbox(fila_ex, from_=1, to=12, width=3, textvariable=var_a).pack(side='left', padx=4)
        ttk.Label(fila_ex, text='el mismo día ·').pack(side='left')
        cb_ex = ttk.Combobox(fila_ex, state='readonly', width=14, values=['Obligatorio', 'Si se puede'])
        cb_ex.current(0 if ex.get('obligatoria', True) else 1)
        cb_ex.pack(side='left', padx=4)
        cb_ex.bind('<<ComboboxSelected>>', lambda e: ex.__setitem__('obligatoria', cb_ex.current() == 0))

        def horas_ex(*_):
            for clave, var in (('a', var_a), ('b', var_b)):
                try:
                    ex[clave] = max(1, int(var.get()))
                except ValueError:
                    pass
        var_a.trace_add('write', horas_ex)
        var_b.trace_add('write', horas_ex)
        ttk.Label(fila_ex, text='(si la jornada tiene menos horas, cuenta la última)', style='Ayuda.TLabel').pack(side='left', padx=6)
        # Prioridades: dos columnas que se reparten el ancho, y barra para bajar si la pantalla es pequeña
        _, contenido = self._desplazable(hoja_prior)
        pri = tk.Frame(contenido, bg=CARD, highlightthickness=1, highlightbackground=BORDE, padx=14, pady=10)
        pri.pack(fill='x', padx=2, pady=2)
        tk.Label(pri, text='Prioridades al mejorar el horario  (0 = no importa · 5 = normal · 10 = muy importante)',
                 bg=CARD, fg=TINTA, font=('Segoe UI', 10, 'bold')).grid(row=0, column=0, columnspan=4, sticky='w',
                                                                       pady=(0, 6))
        pesos = c.setdefault('pesos', {})
        for k, (clave, texto) in enumerate(nucleo.CRITERIOS):
            fila, col = divmod(k, 2)
            tk.Label(pri, text=texto, bg=CARD, fg=TINTA, wraplength=380, justify='left', anchor='w').grid(
                row=fila + 1, column=col * 2, sticky='we', padx=(0 if col == 0 else 24, 6), pady=3)
            var = tk.IntVar(value=int(pesos.get(clave, 5)))
            esc = tk.Scale(pri, from_=0, to=10, orient='horizontal', length=170, showvalue=True, variable=var,
                           bg=CARD, highlightthickness=0,
                           command=lambda v, clave=clave: pesos.__setitem__(clave, int(float(v))))
            esc.grid(row=fila + 1, column=col * 2 + 1, sticky='w')
        var_sh = tk.BooleanVar(value=bool(self.p.cond.get('sin_huecos')))
        tk.Checkbutton(pri, text='⭐ Sin huecos: las clases de cada docente seguidas, como prioridad máxima '
                                 '(si no hay forma, deja un hueco antes que una clase sin ubicar)', bg=CARD,
                       font=('Segoe UI', 9, 'bold'), variable=var_sh,
                       command=lambda: self.p.cond.__setitem__('sin_huecos', bool(var_sh.get()))
                       ).grid(row=len(nucleo.CRITERIOS) // 2 + 3, column=0, columnspan=4, sticky='w', pady=(4, 0))
        var_pri = tk.BooleanVar(value=bool(self.p.cond.get('dificil_primera')))
        tk.Checkbutton(pri, text='La primera hora también cuenta como hora difícil (se reparte parejo)', bg=CARD,
                       variable=var_pri, command=lambda: self.p.cond.__setitem__('dificil_primera', bool(var_pri.get()))
                       ).grid(row=len(nucleo.CRITERIOS) // 2 + 2, column=0, columnspan=4, sticky='w', pady=(6, 0))
        pri.columnconfigure(0, weight=1)
        pri.columnconfigure(2, weight=1)

    def _modo_curso_mat(self):
        f = getattr(self, 'filtro_mat', None)
        return bool(f and hasattr(f, 'valor') and any(f.valor(k) != '' for k in ('nivel', 'grado', 'docente')))

    def _llenar_materias(self):
        D = self.p.datos
        self.tv_mat.delete(*self.tv_mat.get_children())
        filtro = getattr(self, 'filtro_mat', None)
        if 'tv_mat_c' in self.__dict__:
            por_curso = self._modo_curso_mat()
            if por_curso:
                self.marco_mat.pack_forget()
                self.marco_mat_c.pack(fill='both', expand=True)
                self.lbl_modo_mat.configure(text='Por curso: cada materia con su profesor. Escoja una para marcarle '
                                                 'horas solo en ese curso (lo de toda la materia se cambia con «Todos '
                                                 'los niveles / grados / docentes»).')
                self._llenar_materias_curso()
            else:
                self.marco_mat_c.pack_forget()
                self.marco_mat.pack(fill='both', expand=True)
                self.lbl_modo_mat.configure(text='Toda la materia, en todos los cursos. Para darle condiciones solo en '
                                                 'un grado o curso, escoja arriba el grado (o el nivel o el profesor).')
        for m in sorted(D.materias.values(), key=lambda m: m['nombre']):
            if filtro and not filtro(materia=m['id']):
                continue
            r = self.p.cond['materias'].get(str(m['id']), {})
            self.tv_mat.insert('', 'end', iid=str(m['id']), values=(
                m['nombre'], m.get('area', ''),
                r.get('bloques') or ('2+2…' if r.get('doble') else
                                     '2+2… (general)' if (self.p.cond.get('bloques_general') or {}).get('activa') else '1+1…'),
                r.get('max_dia') or 'General', 'Sí' if r.get('primeras') else '', 'Sí' if r.get('ultimas') else '',
                nucleo.nombre_salon(self.p.cond, r.get('salon')) or r.get('espacio') or '',
                len(r.get('no_puede') or [])))
        if self.__dict__.get('lb_esp') is not None:
            self.lb_esp.delete(0, 'end')
            for e in self.p.cond['espacios']:
                self.lb_esp.insert('end', f"{e['nombre']} · {e.get('capacidad', 1)} curso(s)")

    def _llenar_materias_curso(self):
        D = self.p.datos
        tv = self.tv_mat_c
        tv.delete(*tv.get_children())
        filtro = self.filtro_mat
        orden = {c['id']: k for k, c in enumerate(D.crudo['cursos'])}
        lista = [a for a in D.asignaciones.values() if filtro(a)]
        lista.sort(key=lambda a: (orden.get(a['curso'], 9999), D.nombre_materia(a['materia'])))
        tv.tag_configure('marcada', background='#e0f2fe')
        for a in lista:
            n = self.p.horas_marcadas_asig(a['id'])
            tv.insert('', 'end', iid=str(a['id']), tags=('marcada',) if n else (), values=(
                D.nombre_curso(a['curso']), D.nombre_materia(a['materia']),
                D.nombre_docente(a.get('docente')) if a.get('docente') else '(sin profesor)', D.ih(a['id'], self.p.cond),
                n or ''))

    def _ver_asig_mat(self, aid=None):
        """Panel derecho: una materia en un curso, con su profesor y sus horas propias."""
        D = self.p.datos
        if aid is None:
            sel = self.tv_mat_c.selection()
            aid = int(sel[0]) if sel else None
        a = D.asignaciones.get(aid) if aid is not None else None
        if not a:
            return
        panel = self.panel_mat
        self._limpiar(panel)
        tk.Label(panel, text=f'{D.nombre_materia(a["materia"])} · {D.nombre_curso(a["curso"])}', bg=CARD, fg=TINTA,
                 font=('Segoe UI', 13, 'bold')).pack(anchor='w')
        prof = D.nombre_docente(a.get('docente')) if a.get('docente') else 'sin profesor'
        tk.Label(panel, text=f'Profesor: {prof}', bg=CARD, fg=TINTA, font=('Segoe UI', 10)).pack(anchor='w')
        tk.Label(panel, text=f'{D.ih(a["id"], self.p.cond)} horas a la semana · '
                             f'Área: {D.materias.get(a["materia"], {}).get("area") or "—"}',
                 bg=CARD, fg='#64748b').pack(anchor='w')
        general = self.p.regla(a['materia'])
        n_gen = sum(len(general.get(k) or []) for k in ('no_puede', 'prefiere_no', 'preferida'))
        tk.Label(panel, text='Horas solo para este curso:', bg=CARD, fg=TINTA,
                 font=('Segoe UI', 10, 'bold')).pack(anchor='w', pady=(10, 0))
        tk.Label(panel, text='verde = puede · rojo = no va · amarillo = mejor no · azul = preferible', bg=CARD,
                 fg='#475569', wraplength=360, justify='left').pack(anchor='w', pady=(0, 4))
        if n_gen:
            tk.Label(panel, text=f'Además cuentan las {n_gen} horas marcadas para toda la materia (vista «Todos»).',
                     bg=CARD, fg='#92400e', wraplength=360, justify='left').pack(anchor='w')
        jid = D.jornada_de_curso.get(a['curso'])

        self._rejilla(panel, [D.jornadas[jid]] if jid in D.jornadas else [],
                      lambda d, f: self.p.estado_celda_asig(a['id'], d, f),
                      lambda d, f: self.p.siguiente_estado_asig(a['id'], d, f), COLOR_AREA, TEXTO_AREA,
                      refrescar=lambda: self._refrescar_fila_asig(a['id']))
        hermanos = [b for b in D.asignaciones.values() if b['materia'] == a['materia'] and b['id'] != a['id']
                    and D.cursos.get(b['curso'], {}).get('grado') == D.cursos.get(a['curso'], {}).get('grado')
                    and D.jornada_de_curso.get(b['curso']) == jid]
        bot = tk.Frame(panel, bg=CARD)
        bot.pack(anchor='w', pady=(10, 0), fill='x')

        def copiar():
            r = self.p.asig(a['id'])
            for b in hermanos:
                rb = self.p.asig(b['id'])
                for k in ('no_puede', 'prefiere_no', 'preferida'):
                    rb[k] = list(r.get(k) or [])
            self._llenar_materias()
            self.avisar(f'Horas copiadas a {len(hermanos)} curso(s) del mismo grado.')

        def borrar():
            r = self.p.asig(a['id'])
            for k in ('no_puede', 'prefiere_no', 'preferida'):
                r.pop(k, None)
            self._llenar_materias()
            self._ver_asig_mat(a['id'])
        if hermanos:
            ttk.Button(bot, text=f'Copiar a {", ".join(D.nombre_curso(b["curso"]) for b in hermanos[:5])}'
                                 + ('…' if len(hermanos) > 5 else ''), command=copiar).pack(anchor='w')
        ttk.Button(bot, text='Borrar estas horas', command=borrar).pack(anchor='w', pady=(4, 0))

    def _refrescar_fila_asig(self, aid):
        tv = self.tv_mat_c
        if tv.exists(str(aid)):
            n = self.p.horas_marcadas_asig(aid)
            vals = list(tv.item(str(aid), 'values'))
            vals[-1] = n or ''
            tv.item(str(aid), values=vals, tags=('marcada',) if n else ())

    def _editar_materia(self, ev):
        mid = self.tv_mat.identify_row(ev.y)
        col = self.tv_mat.identify_column(ev.x)
        if not mid:
            return
        r = self.p.regla(int(mid))
        if col == '#3':
            t = simpledialog.askstring(TITULO, 'Bloques de la materia (ej.: 2+2 ó 2+1). Vacío = horas sueltas:',
                                       initialvalue=r.get('bloques') or '', parent=self)
            if t is not None:
                if t.strip() and not nucleo.patron(t):
                    return messagebox.showwarning(TITULO, 'Escríbalo así: 2+2+1 (bloques de 1 a 4 horas).')
                r['bloques'] = t.strip()
                r.pop('doble', None)
        elif col == '#4':
            n = simpledialog.askinteger(TITULO, 'Máximo de horas por día (0 = el general):',
                                        initialvalue=r.get('max_dia') or 0, minvalue=0, maxvalue=6, parent=self)
            if n is not None:
                r['max_dia'] = n or None
        elif col == '#5':
            r['primeras'] = not r.get('primeras')
        elif col == '#6':
            r['ultimas'] = not r.get('ultimas')
        elif col == '#7':
            nombres = [e['nombre'] for e in self.p.cond['espacios']]
            if not nombres:
                return messagebox.showinfo(TITULO, 'Primero agregue los espacios (a la derecha).')
            t = simpledialog.askstring(TITULO, 'Espacio que necesita (vacío = ninguno):\n' + ', '.join(nombres),
                                       initialvalue=r.get('espacio') or '', parent=self)
            if t is not None:
                if t.strip() and t.strip() not in nombres:
                    return messagebox.showwarning(TITULO, 'Escriba el nombre tal como está en la lista de espacios.')
                r['espacio'] = t.strip()
        self._llenar_materias()

    def _agregar_espacio(self):
        n = simpledialog.askstring(TITULO, 'Nombre del espacio (ej.: Sala de sistemas):', parent=self)
        if not n or not n.strip():
            return
        cap = simpledialog.askinteger(TITULO, '¿Cuántos cursos caben a la vez?', initialvalue=1, minvalue=1, maxvalue=10,
                                      parent=self) or 1
        self.p.cond['espacios'].append({'nombre': n.strip(), 'capacidad': cap})
        self._llenar_materias()

    def _quitar_espacio(self):
        sel = self.lb_esp.curselection()
        if sel:
            del self.p.cond['espacios'][sel[0]]
            self._llenar_materias()

    # --- Ayudas de dibujo: tarjetas y cuadrículas de bloqueo ------------------------
    def _pagina(self, titulo, ayuda=''):
        """Una página con su título; devuelve el marco donde va el contenido."""
        f = ttk.Frame(self.nb, padding=(18, 12), style='Pagina.TFrame')
        self.nb.add(f, text=titulo)
        ttk.Label(f, text=titulo, style='Pagina.TLabel').pack(anchor='w')
        if ayuda:
            ttk.Label(f, text=ayuda, style='AyudaPagina.TLabel', wraplength=1100).pack(anchor='w', pady=(2, 8))
        return f

    def _tarjeta(self, padre, titulo='', **pack):
        """Una tarjeta blanca con borde suave (como en la imagen de referencia)."""
        t = tk.Frame(padre, bg=CARD, highlightthickness=1, highlightbackground=BORDE, padx=12, pady=10)
        t.pack(**(pack or {'fill': 'x', 'pady': 6}))
        if titulo:
            tk.Label(t, text=titulo, bg=CARD, fg=TINTA, font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(0, 6))
        return t

    def _rejilla(self, padre, jornadas, estado, siguiente, colores, textos, ancho=10, refrescar=None):
        """Cuadrícula días × horas de cada jornada. estado(dia, fid) -> clave; siguiente(dia, fid) -> nueva clave.
        El nombre de cada día y la hora de cada fila son botones que cambian el día o la hora completa, y el botón
        «Todo» de la esquina cambia toda la cuadrícula: si ya estaba todo bloqueado lo deja libre y si no, lo
        bloquea. refrescar() se llama una sola vez al final de un cambio en grupo (así no se redibuja la lista
        por cada casilla)."""
        D = self.p.datos
        bloqueo = 'no_puede' if 'no_puede' in colores else [k for k in colores if k != 'libre'][0]
        celdas = {}     # (dia, fid) -> etiqueta

        def en_grupo(claves):
            claves = [k for k in claves if k in celdas]
            if not claves:
                return
            meta = 'libre' if all(estado(*k) == bloqueo for k in claves) else bloqueo
            for k in claves:
                for _ in range(len(colores) + 1):
                    if estado(*k) == meta:
                        break
                    siguiente(*k)
                est = estado(*k)
                celdas[k].configure(bg=colores[est], text=textos[est])
            if refrescar:
                refrescar()
        fondo = padre.cget('bg')
        for j in jornadas:
            if len(jornadas) > 1:
                tk.Label(padre, text=j['nombre'], bg=fondo, font=('Segoe UI', 10, 'bold')).pack(
                    anchor='w', pady=(6, 2))
            g = tk.Frame(padre, bg=fondo)
            g.pack(anchor='w')
            franjas = [fr for fr in D.franjas_de(j['id']) if not fr['descanso']]
            todas = [(dia, fr['id']) for dia in j['dias'] for fr in franjas]
            b = tk.Button(g, text='Todo', width=6, relief='groove', bg=fondo, fg=TINTA, cursor='hand2',
                          font=('Segoe UI', 8, 'bold'), command=lambda t=todas: en_grupo(t))
            b.grid(row=0, column=0, padx=(0, 4), pady=(0, 2), sticky='ew')
            self._ayuda_flotante(b, f'Cambiar toda la cuadrícula: «{textos[bloqueo] or bloqueo}» ↔ libre')
            for col, dia in enumerate(j['dias'], start=1):
                b = tk.Button(g, text=nucleo.DIAS[dia], width=ancho, relief='groove', bg=fondo, fg=TINTA,
                              cursor='hand2', font=('Segoe UI', 9, 'bold'),
                              command=lambda dia=dia, frs=franjas: en_grupo([(dia, x['id']) for x in frs]))
                b.grid(row=0, column=col, padx=1, pady=(0, 2), sticky='ew')
                self._ayuda_flotante(b, 'Cambiar el día completo')
            for fila, fr in enumerate(D.franjas_de(j['id']), start=1):
                if fr['descanso']:
                    tk.Label(g, text=fr['inicio'], width=6, anchor='e', bg=fondo, fg='#94a3b8').grid(
                        row=fila, column=0, padx=4)
                else:
                    b = tk.Button(g, text=fr['inicio'], width=6, relief='groove', bg=fondo, fg='#475569',
                                  cursor='hand2', font=('Segoe UI', 8),
                                  command=lambda fid=fr['id'], ds=j['dias']: en_grupo([(d, fid) for d in ds]))
                    b.grid(row=fila, column=0, padx=(0, 4), pady=1, sticky='ew')
                    self._ayuda_flotante(b, 'Cambiar esta hora en todos los días')
                for col, dia in enumerate(j['dias'], start=1):
                    if fr['descanso']:
                        tk.Label(g, text='descanso', fg='#94a3b8', bg=fondo, width=ancho).grid(
                            row=fila, column=col)
                        continue
                    est = estado(dia, fr['id'])
                    c = tk.Label(g, width=ancho, height=1, bg=colores[est], text=textos[est], fg='#0f172a',
                                 cursor='hand2', font=('Segoe UI', 8))

                    def tocar(e=None, c=c, dia=dia, fid=fr['id']):
                        nuevo = siguiente(dia, fid)
                        c.configure(bg=colores[nuevo], text=textos[nuevo])
                        if refrescar:
                            refrescar()
                    c.bind('<Button-1>', tocar)
                    c.tocar = tocar
                    c.grid(row=fila, column=col, padx=1, pady=1, ipady=3)
                    celdas[(dia, fr['id'])] = c
        if jornadas:
            tk.Label(padre, text='Toque el día, la hora o «Todo» para cambiar el grupo completo.', bg=fondo,
                     fg='#64748b', font=('Segoe UI', 8)).pack(anchor='w', pady=(2, 0))

    def _combo_salon(self, padre, actual, guardar, ancho=34):
        """Lista para escoger un salón propio: ninguno, un salón o cualquiera de una agrupación."""
        ops = self.p.opciones_salon()
        cb = ttk.Combobox(padre, state='readonly', width=ancho, values=[t for _, t in ops])
        valores = [v for v, _ in ops]
        cb.current(valores.index(actual) if actual in valores else 0)
        cb.bind('<<ComboboxSelected>>', lambda e: guardar(valores[cb.current()] or None))
        cb.valores = valores
        return cb

    # --- 1. Tiempos y marco ---------------------------------------------------
    def tab_marco(self):
        D = self.p.datos
        f = self._pagina('1. Tiempos y marco', 'Las horas de cada jornada vienen de la plataforma (Horarios → Jornadas). '
                                               'Aquí se ven y se pueden marcar horas SIN CLASE para todo el colegio '
                                               '(izada de bandera, jornada pedagógica…).')
        lienzo, cont = self._desplazable(f)
        for jid in sorted(D.jornadas):
            j = D.jornadas[jid]
            t = self._tarjeta(cont, f'{j["nombre"]} · {", ".join(nucleo.DIAS[d] for d in j["dias"])}')
            fila = tk.Frame(t, bg=CARD)
            fila.pack(fill='x')
            izq = tk.Frame(fila, bg=CARD)
            izq.pack(side='left', anchor='n')
            marco, tv = self._tabla(izq, [('n', 'Hora', 50), ('desde', 'Desde', 70), ('hasta', 'Hasta', 70),
                                           ('min', 'Minutos', 70), ('tipo', 'Tipo', 90)],
                                    len(D.franjas_de(jid)) + 1)
            marco.pack()
            n = 0
            for fr in D.franjas_de(jid):
                minutos = nucleo.minutos(fr['fin']) - nucleo.minutos(fr['inicio'])
                if not fr['descanso']:
                    n += 1
                tv.insert('', 'end', values=('' if fr['descanso'] else n, fr['inicio'], fr['fin'], minutos,
                                             fr.get('etiqueta') or 'Descanso' if fr['descanso'] else 'Clase'))
            der = tk.Frame(fila, bg=CARD)
            der.pack(side='left', anchor='n', padx=(24, 0))
            tk.Label(der, text='Toque una hora para dejarla sin clase en todo el colegio:', bg=CARD, fg='#475569').pack(
                anchor='w', pady=(0, 4))
            self._rejilla(der, [j], lambda d, fid: 'no_puede' if self.p.celda_marco(d, fid) else 'libre',
                          lambda d, fid: 'no_puede' if self.p.alternar_celda_marco(d, fid) else 'libre',
                          {'libre': BLOQ_LIBRE, 'no_puede': BLOQ_NO}, {'libre': 'Clase', 'no_puede': 'Sin clase'})

    def _panel_desplazable(self, padre):
        """Una tarjeta blanca con barras para correr abajo y a los lados (para que nunca se pierdan días).
        Devuelve (tarjeta, interior)."""
        t = tk.Frame(padre, bg=CARD, highlightthickness=1, highlightbackground=BORDE)
        lienzo = tk.Canvas(t, highlightthickness=0, bg=CARD)
        sy = ttk.Scrollbar(t, orient='vertical', command=lienzo.yview)
        sx = ttk.Scrollbar(t, orient='horizontal', command=lienzo.xview)
        lienzo.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        sy.pack(side='right', fill='y')
        sx.pack(side='bottom', fill='x')
        lienzo.pack(side='left', fill='both', expand=True)
        interior = tk.Frame(lienzo, bg=CARD, padx=12, pady=10)
        lienzo.create_window((0, 0), window=interior, anchor='nw')
        interior.bind('<Configure>', lambda e: lienzo.configure(scrollregion=lienzo.bbox('all')))

        def rueda(e):
            lienzo.yview_scroll(-1 if e.delta > 0 else 1, 'units')
        lienzo.bind('<Enter>', lambda e: lienzo.bind_all('<MouseWheel>', rueda))
        lienzo.bind('<Leave>', lambda e: lienzo.unbind_all('<MouseWheel>'))
        return t, interior

    def _desplazable(self, padre):
        """Un área con barra para bajar (para páginas largas). Devuelve (lienzo, marco interior)."""
        caja = ttk.Frame(padre, style='Pagina.TFrame')
        caja.pack(fill='both', expand=True)
        lienzo = tk.Canvas(caja, highlightthickness=0, bg=FONDO)
        sb = ttk.Scrollbar(caja, orient='vertical', command=lienzo.yview)
        lienzo.configure(yscrollcommand=sb.set)
        sb.pack(side='right', fill='y')
        lienzo.pack(side='left', fill='both', expand=True)
        cont = tk.Frame(lienzo, bg=FONDO)
        ventana = lienzo.create_window((0, 0), window=cont, anchor='nw')
        cont.bind('<Configure>', lambda e: lienzo.configure(scrollregion=lienzo.bbox('all')))
        lienzo.bind('<Configure>', lambda e: lienzo.itemconfigure(ventana, width=e.width))
        return lienzo, cont

    # --- 2. Materias ------------------------------------------------------------
    def tab_materias(self):
        f = self._pagina('2. Materias', 'Doble clic en la tabla para cambiar bloques, máximo por día, primeras horas o '
                                        'última hora. Escoja una materia (o un área) para ver su salón y sus horas '
                                        'bloqueadas. Con un grado escogido, cada materia sale por curso con su '
                                        'profesor. La raya del medio se puede arrastrar.')
        bot = ttk.Frame(f, style='Pagina.TFrame')
        bot.pack(fill='x', pady=(0, 6))
        ttk.Button(bot, text='✂ Dividir en bloques automáticamente (2+2+1…)', command=self._dividir_bloques).pack(
            side='left')
        ttk.Button(bot, text='Quitar todos los bloques', command=self._quitar_bloques).pack(side='left', padx=4)
        cuerpo = ttk.Panedwindow(f, orient='horizontal')
        cuerpo.pack(fill='both', expand=True)
        izq = tk.Frame(cuerpo, bg=CARD, highlightthickness=1, highlightbackground=BORDE, padx=12, pady=10)
        cuerpo.add(izq, weight=3)
        tk.Label(izq, text='Materias', bg=CARD, fg=TINTA, font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(0, 6))
        self.filtro_mat = self._filtros(izq, ('nivel', 'grado', 'area', 'docente'), lambda: self._llenar_materias())
        self.lbl_modo_mat = tk.Label(izq, text='', bg=CARD, fg='#475569', anchor='w', justify='left', wraplength=620)
        self.lbl_modo_mat.pack(fill='x', pady=(4, 2))
        caja_tablas = tk.Frame(izq, bg=CARD)
        caja_tablas.pack(fill='both', expand=True)
        self.marco_mat, self.tv_mat = self._tabla(caja_tablas, [
            ('materia', 'Materia', 160), ('area', 'Área', 110), ('bloques', 'Bloques', 70), ('max', 'Máx./día', 65),
            ('primeras', 'Primeras', 65), ('ultima', 'Evitar última', 85), ('salon', 'Salón', 120),
            ('bloq', 'Bloqueadas', 75)], 14)
        self.marco_mat.pack(fill='both', expand=True)
        self.tv_mat.bind('<Double-1>', self._editar_materia)
        self.tv_mat.bind('<<TreeviewSelect>>', lambda e: self._ver_materia())
        # Por curso: cada materia en cada curso, con su profesor (al filtrar por nivel, grado o profesor)
        self.marco_mat_c, self.tv_mat_c = self._tabla(caja_tablas, [
            ('curso', 'Curso', 70), ('materia', 'Materia', 170), ('docente', 'Profesor', 210), ('ih', 'Horas', 55),
            ('marcadas', 'Horas marcadas', 105)], 14)
        self.tv_mat_c.bind('<<TreeviewSelect>>', lambda e: self._ver_asig_mat())
        tk.Label(izq, text='Áreas (bloquear horas para todas sus materias)', bg=CARD, fg=TINTA,
                 font=('Segoe UI', 10, 'bold')).pack(anchor='w', pady=(10, 2))
        self.lb_areas = tk.Listbox(izq, height=6, exportselection=False, relief='flat', highlightthickness=1,
                                   highlightbackground=BORDE)
        self.lb_areas.pack(fill='x')
        self.lb_areas.bind('<<ListboxSelect>>', lambda e: self._ver_area_sel())
        tarjeta, self.panel_mat = self._panel_desplazable(cuerpo)
        cuerpo.add(tarjeta, weight=2)
        tk.Label(self.panel_mat, text='Escoja una materia o un área.', bg=CARD, fg='#64748b').pack(anchor='w')
        self._llenar_materias()
        self._llenar_areas()

    def _llenar_areas(self):
        D = self.p.datos
        self.areas_l = sorted(D.areas)
        self.lb_areas.delete(0, 'end')
        for x in self.areas_l:
            r = (self.p.cond.get('areas') or {}).get(x) or {}
            n = len(r.get('no_puede') or []) + len(r.get('prefiere_no') or [])
            self.lb_areas.insert('end', x + (f'  ({n})' if n else ''))

    def _limpiar(self, panel):
        for w in panel.winfo_children():
            w.destroy()

    def _ver_materia(self, mid=None):
        D = self.p.datos
        if mid is None:
            sel = self.tv_mat.selection() if hasattr(self.tv_mat, 'selection') else ()
            mid = int(sel[0]) if sel else None
        if mid is None or mid not in D.materias:
            return
        panel = self.panel_mat
        self._limpiar(panel)
        r = self.p.regla(mid)
        tk.Label(panel, text=D.nombre_materia(mid), bg=CARD, fg=TINTA, font=('Segoe UI', 13, 'bold')).pack(anchor='w')
        tk.Label(panel, text=f'Área: {D.materias[mid].get("area") or "—"}', bg=CARD, fg='#64748b').pack(anchor='w')
        fila = tk.Frame(panel, bg=CARD)
        fila.pack(anchor='w', pady=(8, 4))
        tk.Label(fila, text='Salón donde se dicta:', bg=CARD).pack(side='left')

        def guardar(v):
            if v:
                r['salon'] = v
            else:
                r.pop('salon', None)
            self._llenar_materias()
        self._combo_salon(fila, r.get('salon'), guardar).pack(side='left', padx=6)
        tk.Label(panel, text='Ej.: Informática → Sala de sistemas; Química → cualquiera de Laboratorios. Se usa si en '
                             '«5. Salones» están activados.', bg=CARD, fg='#64748b', wraplength=520,
                 justify='left').pack(anchor='w')
        tk.Label(panel, text='Horas: verde = puede · rojo = no va · amarillo = mejor no · azul = preferible (procura ponerla ahí)',
                 bg=CARD, fg=TINTA,
                 font=('Segoe UI', 10, 'bold')).pack(anchor='w', pady=(10, 4))
        self._rejilla(panel, self.p.jornadas_de_materia(mid), lambda d, f: self.p.estado_celda_materia(mid, d, f),
                      lambda d, f: self.p.siguiente_estado_materia(mid, d, f),
                      COLOR_AREA, TEXTO_AREA, refrescar=self._llenar_materias)

    def _ver_area_sel(self):
        sel = self.lb_areas.curselection()
        if sel and sel[0] < len(self.areas_l):
            self._ver_area(self.areas_l[sel[0]], self.panel_mat)

    # --- 3. Grados y cursos -------------------------------------------------------
    def tab_cursos(self):
        f = self._pagina('3. Grados y cursos', 'Escoja un curso: marque las horas en que NO tiene clase y, si usa '
                                               'salones, su salón propio.')
        cuerpo = ttk.Frame(f, style='Pagina.TFrame')
        cuerpo.pack(fill='both', expand=True)
        izq = self._tarjeta(cuerpo, 'Cursos', side='left', fill='y')
        self.filtro_cur = self._filtros(izq, ('nivel', 'grado'), lambda: self._llenar_cursos(), apilar=True)
        marco_lb = tk.Frame(izq, bg=CARD)
        marco_lb.pack(fill='both', expand=True, pady=(4, 0))
        self.lb_cur = tk.Listbox(marco_lb, width=34, exportselection=False, relief='flat', highlightthickness=1,
                                 highlightbackground=BORDE)
        sb = ttk.Scrollbar(marco_lb, orient='vertical', command=self.lb_cur.yview)
        self.lb_cur.configure(yscrollcommand=sb.set)
        sb.pack(side='right', fill='y')
        self.lb_cur.pack(side='left', fill='both', expand=True)
        self.lb_cur.bind('<<ListboxSelect>>', lambda e: self._ver_curso_sel())
        self.panel_cur = self._tarjeta(cuerpo, '', side='left', fill='both', expand=True, padx=(10, 0))
        tk.Label(self.panel_cur, text='Escoja un curso.', bg=CARD, fg='#64748b').pack(anchor='w')
        self._llenar_cursos()

    def _llenar_cursos(self):
        D = self.p.datos
        self.cursos_l = [c for c in D.crudo['cursos'] if c['id'] in D.jornada_de_curso and self.filtro_cur(curso=c['id'])]
        self.lb_cur.delete(0, 'end')
        for c in self.cursos_l:
            r = self.p.cond.get('cursos', {}).get(str(c['id'])) or {}
            extra = []
            if r.get('no_puede'):
                extra.append(f'{len(r["no_puede"])} sin clase')
            if r.get('salon'):
                extra.append(nucleo.nombre_salon(self.p.cond, r['salon']))
            self.lb_cur.insert('end', f'Curso {c["nombre"]}' + (f'  ({", ".join(extra)})' if extra else ''))

    def _ver_curso_sel(self):
        sel = self.lb_cur.curselection()
        if sel and sel[0] < len(self.cursos_l):
            self._ver_curso(self.cursos_l[sel[0]], self.panel_cur)

    # --- 5. Salones ---------------------------------------------------------------
    MODOS_SALON = [('apagado', 'No usar salones'),
                   ('curso', 'Cada curso con su salón (sistemas, laboratorio o el salón de un profesor lo llevan a otro)'),
                   ('profesor', 'Cada profesor con su salón (aula-taller: los cursos rotan)')]

    def tab_salones(self):
        f = self._pagina('5. Salones', 'Prioridad: el salón de la clase > el de la materia > el del profesor > el del '
                                       'curso. Ningún salón recibe más cursos a la vez que su capacidad.')
        modo = self._tarjeta(f, '¿Cómo se usan los salones en este colegio?')
        self.var_modo_salon = tk.StringVar(value=self.p.cond.get('modo_salones') or 'apagado')
        for clave, texto in self.MODOS_SALON:
            ttk.Radiobutton(modo, text=texto, value=clave, variable=self.var_modo_salon,
                            command=lambda: self.p.cond.__setitem__('modo_salones', self.var_modo_salon.get())).pack(
                anchor='w')
        cuerpo = ttk.Frame(f, style='Pagina.TFrame')
        cuerpo.pack(fill='both', expand=True)
        izq = self._tarjeta(cuerpo, 'Salones', side='left', fill='both', expand=True)
        bot = tk.Frame(izq, bg=CARD)
        bot.pack(fill='x', pady=(0, 6))
        ttk.Button(bot, text='+ Nuevo salón', command=self._nuevo_salon, style=self.acento).pack(side='left')
        ttk.Button(bot, text='Crear un salón por curso', command=self._salon_por_curso).pack(side='left', padx=4)
        ttk.Button(bot, text='Quitar salón', command=self._quitar_salon).pack(side='left')
        marco, self.tv_sal = self._tabla(izq, [('nombre', 'Salón', 170), ('cap', 'Cursos a la vez', 100),
                                               ('grupos', 'Agrupaciones', 170), ('usos', 'Lo usan', 260)], 14)
        marco.pack(fill='both', expand=True)
        self.tv_sal.bind('<<TreeviewSelect>>', lambda e: self._ver_salon())
        self.panel_sal = self._tarjeta(cuerpo, '', side='left', fill='both', expand=True, padx=(10, 0))
        tk.Label(self.panel_sal, text='Escoja un salón.', bg=CARD, fg='#64748b').pack(anchor='w')
        self._llenar_salones()

    def _llenar_salones(self):
        self.tv_sal.delete(*self.tv_sal.get_children())
        for s in sorted(self.p.salones(), key=lambda s: s['nombre']):
            usos = self.p.usos_salon(s['id'])
            self.tv_sal.insert('', 'end', iid=str(s['id']), values=(
                s['nombre'], s.get('capacidad') or 1, ', '.join(s.get('grupos') or []) or '—',
                (', '.join(usos[:4]) + (f' y {len(usos) - 4} más' if len(usos) > 4 else '')) or '—'))

    def _nuevo_salon(self):
        n = simpledialog.askstring(TITULO, 'Nombre del salón (ej.: A-101, Sala de sistemas 1, Biblioteca):', parent=self)
        if not n or not n.strip():
            return
        s = self.p.nuevo_salon(n)
        self._llenar_salones()
        self._ver_salon(s['id'])
        self.avisar(f'Salón «{s["nombre"]}» creado. Póngale agrupaciones y horas bloqueadas a la derecha.')

    def _salon_por_curso(self):
        n = self.p.salon_por_curso()
        if self.p.cond.get('modo_salones') in (None, 'apagado'):
            self.p.cond['modo_salones'] = 'curso'
            self.var_modo_salon.set('curso')
        self._llenar_salones()
        self.avisar(f'{n} salón(es) creado(s), uno por curso (agrupación «Salones de curso»).')

    def _quitar_salon(self):
        sel = self.tv_sal.selection()
        if not sel:
            return
        s = self.p.salon(sel[0])
        if s and messagebox.askyesno(TITULO, f'¿Quitar el salón «{s["nombre"]}»? Los cursos, profesores y materias '
                                             'que lo tenían quedan sin salón propio.'):
            self.p.quitar_salon(sel[0])
            self._llenar_salones()
            self._limpiar(self.panel_sal)

    def _ver_salon(self, sid=None):
        if sid is None:
            sel = self.tv_sal.selection()
            sid = sel[0] if sel else None
        s = self.p.salon(sid) if sid else None
        if not s:
            return
        panel = self.panel_sal
        self._limpiar(panel)
        tk.Label(panel, text=s['nombre'], bg=CARD, fg=TINTA, font=('Segoe UI', 13, 'bold')).pack(anchor='w')
        fila = tk.Frame(panel, bg=CARD)
        fila.pack(anchor='w', pady=(6, 0))
        tk.Label(fila, text='Nombre:', bg=CARD).pack(side='left')
        var_n = tk.StringVar(value=s['nombre'])
        ttk.Entry(fila, textvariable=var_n, width=28).pack(side='left', padx=4)

        def cambio_nombre(*_):
            if var_n.get().strip():
                s['nombre'] = var_n.get().strip()
                self._llenar_salones()
        var_n.trace_add('write', cambio_nombre)
        tk.Label(fila, text='Cursos a la vez:', bg=CARD).pack(side='left', padx=(12, 0))
        var_c = tk.StringVar(value=str(s.get('capacidad') or 1))
        ttk.Spinbox(fila, from_=1, to=10, width=4, textvariable=var_c).pack(side='left', padx=4)

        def cambio_cap(*_):
            try:
                s['capacidad'] = max(1, int(var_c.get()))
                self._llenar_salones()
            except ValueError:
                pass
        var_c.trace_add('write', cambio_cap)
        tk.Label(panel, text='Agrupaciones (bloques o salas especiales):', bg=CARD, fg=TINTA,
                 font=('Segoe UI', 10, 'bold')).pack(anchor='w', pady=(10, 2))
        grupos = tk.Frame(panel, bg=CARD)
        grupos.pack(anchor='w')
        nombres = [g['nombre'] for g in self.p.agrupaciones()]
        if not nombres:
            tk.Label(grupos, text='Todavía no hay agrupaciones: créelas en «6. Bloques y agrupaciones».', bg=CARD,
                     fg='#64748b').pack(anchor='w')
        for k, g in enumerate(nombres):
            var = tk.BooleanVar(value=g in (s.get('grupos') or []))

            def cambio(g=g, var=var):
                gs = [x for x in s.get('grupos') or [] if x != g]
                if var.get():
                    gs.append(g)
                s['grupos'] = gs
                self._llenar_salones()
            ttk.Checkbutton(grupos, text=g, variable=var, command=cambio).grid(row=k // 3, column=k % 3, sticky='w',
                                                                           padx=(0, 12))
        usos = self.p.usos_salon(s['id'])
        tk.Label(panel, text='Lo tienen como salón propio: ' + (', '.join(usos) if usos else 'nadie todavía'), bg=CARD,
                 fg='#475569', wraplength=560, justify='left').pack(anchor='w', pady=(8, 0))
        tk.Label(panel, text='Horas en que NO se puede usar (rojo):', bg=CARD, fg=TINTA,
                 font=('Segoe UI', 10, 'bold')).pack(anchor='w', pady=(10, 4))
        D = self.p.datos
        self._rejilla(panel, [D.jornadas[j] for j in sorted(D.jornadas)],
                      lambda d, f: self.p.estado_celda_salon(s['id'], d, f),
                      lambda d, f: self.p.alternar_celda_salon(s['id'], d, f),
                      {'libre': BLOQ_LIBRE, 'no_puede': BLOQ_NO}, {'libre': '', 'no_puede': 'No se usa'}, ancho=8)

    # --- 6. Bloques y agrupaciones ---------------------------------------------------
    TIPOS_AGRUPACION = [('bloque', 'Bloque de salones'), ('especial', 'Salas especiales')]

    def tab_bloques(self):
        f = self._pagina('6. Bloques y agrupaciones', 'Agrupe salones: Bloque A, B, C… o salas especiales (sistemas, '
                                                      'laboratorios, biblioteca, aula múltiple). A una materia, profesor '
                                                      'o curso se le puede dar «cualquiera de» una agrupación.')
        bot = ttk.Frame(f, style='Pagina.TFrame')
        bot.pack(fill='x', pady=(0, 6))
        ttk.Button(bot, text='+ Nueva agrupación', command=self._nueva_agrupacion, style=self.acento).pack(side='left')
        esp = self._tarjeta(f, 'Espacios compartidos (forma anterior, sin salón fijo)', side='bottom', fill='x', pady=6)
        _, self.cont_bloques = self._desplazable(f)
        tk.Label(esp, text='Sala de sistemas, cancha… y cuántos cursos caben. Se recomienda usar salones y agrupaciones.',
                 bg=CARD, fg='#64748b').pack(anchor='w')
        fila = tk.Frame(esp, bg=CARD)
        fila.pack(fill='x')
        self.lb_esp = tk.Listbox(fila, width=40, height=3)
        self.lb_esp.pack(side='left', pady=4)
        ttk.Button(fila, text='Agregar espacio', command=self._agregar_espacio).pack(side='left', padx=6)
        ttk.Button(fila, text='Quitar', command=self._quitar_espacio).pack(side='left')
        self._llenar_bloques()
        self._llenar_materias()

    def _llenar_bloques(self):
        cont = self.cont_bloques
        self._limpiar(cont)
        grupos = nucleo.grupos_de_salones(self.p.cond)
        tipos = {g['nombre']: g.get('tipo') or 'bloque' for g in self.p.agrupaciones()}
        if not grupos:
            tk.Label(cont, text='Todavía no hay agrupaciones. Cree una con «+ Nueva agrupación».', bg=FONDO,
                     fg='#64748b').grid(row=0, column=0, sticky='w', pady=10)
        for k, nombre in enumerate(sorted(grupos)):
            t = tk.Frame(cont, bg=CARD, highlightthickness=1, highlightbackground=BORDE, padx=12, pady=10)
            t.grid(row=k // 3, column=k % 3, sticky='nsew', padx=6, pady=6)
            cab = tk.Frame(t, bg=CARD)
            cab.pack(fill='x')
            tk.Label(cab, text=nombre, bg=CARD, fg=TINTA, font=('Segoe UI', 11, 'bold')).pack(side='left')
            tipo = tipos.get(nombre, 'bloque')
            tk.Label(cab, text=' Bloque ' if tipo == 'bloque' else ' Especial ', bg=AZUL if tipo == 'bloque' else '#16a34a',
                     fg='white', font=('Segoe UI', 8, 'bold')).pack(side='right')
            for sid in grupos[nombre]:
                s = self.p.salon(sid)
                if not s:
                    continue
                fila = tk.Frame(t, bg='#f1f5f9')
                fila.pack(fill='x', pady=2)
                usos = self.p.usos_salon(sid)
                tk.Label(fila, text=f'🏫 {s["nombre"]}' + (f'  ({usos[0]})' if len(usos) == 1 else
                                                        f'  ({len(usos)} lo usan)' if usos else '  (libre)'),
                         bg='#f1f5f9', anchor='w').pack(side='left', fill='x', expand=True, padx=6, pady=3)
                tk.Label(fila, text='✖', bg='#f1f5f9', fg='#b91c1c', cursor='hand2').pack(side='right', padx=6)
                fila.winfo_children()[-1].bind('<Button-1>', lambda e, s=s, nombre=nombre: self._sacar_de_grupo(s, nombre))
            fila = tk.Frame(t, bg=CARD)
            fila.pack(fill='x', pady=(6, 0))
            fuera = [s for s in sorted(self.p.salones(), key=lambda s: s['nombre']) if nombre not in (s.get('grupos') or [])]
            cb = ttk.Combobox(fila, state='readonly', width=18, values=[s['nombre'] for s in fuera] + ['+ Salón nuevo…'])
            cb.pack(side='left')
            cb.set('+ Añadir salón')
            cb.bind('<<ComboboxSelected>>', lambda e, cb=cb, fuera=fuera, nombre=nombre: self._meter_en_grupo(cb, fuera, nombre))
            ttk.Button(fila, text='Quitar agrupación', command=lambda nombre=nombre: self._quitar_agrupacion(nombre)).pack(
                side='right')
        for c in range(3):
            cont.columnconfigure(c, weight=1, uniform='tarjeta')

    def _nueva_agrupacion(self):
        n = simpledialog.askstring(TITULO, 'Nombre de la agrupación (ej.: Bloque A, Salas de sistemas, Laboratorios):',
                                   parent=self)
        if not n or not n.strip():
            return
        especial = messagebox.askyesno(TITULO, '¿Son salas especiales (sistemas, laboratorio, biblioteca…)?\n\n'
                                               '«No» = es un bloque de salones comunes.')
        self.p.nueva_agrupacion(n, 'especial' if especial else 'bloque')
        self._llenar_bloques()

    def _meter_en_grupo(self, cb, fuera, nombre):
        k = cb.current()
        if k is None or k < 0:
            return
        if k >= len(fuera):
            n = simpledialog.askstring(TITULO, f'Nombre del salón nuevo en «{nombre}»:', parent=self)
            if n and n.strip():
                self.p.nuevo_salon(n, 1, [nombre])
        else:
            fuera[k]['grupos'] = list(fuera[k].get('grupos') or []) + [nombre]
        self._llenar_bloques()
        if 'tv_sal' in self.__dict__:
            self._llenar_salones()

    def _sacar_de_grupo(self, s, nombre):
        s['grupos'] = [g for g in s.get('grupos') or [] if g != nombre]
        self._llenar_bloques()
        if 'tv_sal' in self.__dict__:
            self._llenar_salones()

    def _quitar_agrupacion(self, nombre):
        if messagebox.askyesno(TITULO, f'¿Quitar la agrupación «{nombre}»? Los salones siguen; solo se deshace el grupo.'):
            self.p.quitar_agrupacion(nombre)
            self._llenar_bloques()
            if 'tv_sal' in self.__dict__:
                self._llenar_salones()

    # --- 3. Docentes --------------------------------------------------------
    def tab_docentes(self):
        f = self._pagina('4. Profesores', 'Escoja un profesor: toque las casillas para marcar cuándo no puede o '
                                          'prefiere no tener clase, y ponga sus reglas propias (salón, día libre, viaja…).')
        cuerpo = ttk.Panedwindow(f, orient='horizontal')
        cuerpo.pack(fill='both', expand=True)
        izq = tk.Frame(cuerpo, bg=CARD, highlightthickness=1, highlightbackground=BORDE, padx=12, pady=10)
        cuerpo.add(izq, weight=1)
        tk.Label(izq, text='Profesores', bg=CARD, fg=TINTA, font=('Segoe UI', 11, 'bold')).pack(anchor='w', pady=(0, 6))
        self.filtro_doc = self._filtros(izq, ('nivel', 'area', 'docente'), lambda: self._llenar_lista_docentes(),
                                        apilar=True)
        marco_lb = tk.Frame(izq, bg=CARD)
        marco_lb.pack(fill='both', expand=True, anchor='w', pady=(4, 0))
        self.lb_doc = tk.Listbox(marco_lb, width=34, exportselection=False, relief='flat', highlightthickness=1,
                                 highlightbackground=BORDE)
        sb_lb = ttk.Scrollbar(marco_lb, orient='vertical', command=self.lb_doc.yview)
        self.lb_doc.configure(yscrollcommand=sb_lb.set)
        sb_lb.pack(side='right', fill='y')
        self.lb_doc.pack(side='left', fill='both', expand=True)
        self.lb_doc.bind('<<ListboxSelect>>', lambda e: self._ver_docente())
        self._llenar_lista_docentes()
        disp = self.p.disponibilidad_plataforma()
        if disp:
            ttk.Label(izq, text=f'✉ = marcó su disponibilidad en la plataforma ({len(disp)})', style='Ayuda.TLabel').pack(anchor='w')
            ttk.Button(izq, text='Volver a traer la disponibilidad', command=self._traer_disp).pack(fill='x', pady=2)
        tarjeta, self.panel_doc = self._panel_desplazable(cuerpo)
        cuerpo.add(tarjeta, weight=3)
        ttk.Label(self.panel_doc, text='Escoja un profesor.', style='Ayuda.TLabel').pack(anchor='w')

    def _llenar_lista_docentes(self):
        D = self.p.datos
        filtro = self.filtro_doc
        # Un docente pasa el filtro si tiene alguna clase en ese grado, de esa área y de esa materia
        pasan = {a.get('docente') for a in D.asignaciones.values() if a.get('docente') and filtro(a)}
        self.docs = [d for d in sorted(D.docentes.values(), key=lambda d: d['nombre']) if d['id'] in pasan]
        disp = self.p.disponibilidad_plataforma()
        self.lb_doc.delete(0, 'end')
        for d in self.docs:
            r = self.p.docente(d['id'])
            self.lb_doc.insert('end', d['nombre'] + ('  ✉' if d['id'] in disp else '')
                               + ('  (viaja)' if r.get('viaja') else '')
                               + (f'  · {nucleo.nombre_salon(self.p.cond, r["salon"])}' if r.get('salon') else ''))

    def _traer_disp(self):
        if messagebox.askyesno(TITULO, 'Se reemplazan las horas marcadas aquí por las que cada docente marcó en la '
                                       'plataforma. ¿Seguir?'):
            n = self.p.traer_disponibilidad()
            self.avisar(f'Disponibilidad de {n} docente(s) actualizada.')
            self._ver_docente()

    def _ver_docente(self):
        sel = self.lb_doc.curselection()
        if not sel:
            return
        for w in self.panel_doc.winfo_children():
            w.destroy()
        if sel[0] >= len(self.docs):
            return
        d = self.docs[sel[0]]
        base, extra, sedes = self.p.resumen_docente(d['id'])
        ttk.Label(self.panel_doc, text=d['nombre'], style='Titulo.TLabel').pack(anchor='w')
        ttk.Label(self.panel_doc, text=f'{base} horas de clase' + (f' + {extra} extra' if extra else '') +
                  f' · {", ".join(sedes)}', style='Ayuda.TLabel').pack(anchor='w')
        ttk.Label(self.panel_doc, text='Toque una casilla: verde = puede, rojo = no puede, amarillo = mejor no, '
                                       'naranja = mejor no (fuerte), azul = hora preferida (el generador procura '
                                       'ponerle clase ahí). Toque el día, la hora o «Todo» para cambiar el día, la hora o la semana '
                                       'completa (no puede ↔ puede).',
                  style='Ayuda.TLabel').pack(anchor='w', pady=(4, 6))
        r = self.p.docente(d['id'])
        if r.get('nota'):
            ttk.Label(self.panel_doc, text=f'✉ Nota del docente: {r["nota"]}', foreground='#3730a3',
                      wraplength=700).pack(anchor='w', pady=(0, 4))
        for j in self.p.jornadas_de_docente(d['id']):
            ttk.Label(self.panel_doc, text=j['nombre'], style='Sub.TLabel').pack(anchor='w', pady=(6, 2))
            g = tk.Frame(self.panel_doc)
            g.pack(anchor='w')
            b = tk.Button(g, text='Todo', width=7, relief='groove', font=('Segoe UI', 8, 'bold'),
                          command=lambda: self._grupo_docente(d['id'], todo=True))
            b.grid(row=0, column=0, padx=(0, 4))
            self._ayuda_flotante(b, 'Cambiar toda la semana: no puede ↔ puede')
            for c, dia in enumerate(j['dias'], start=1):
                tk.Button(g, text=nucleo.DIAS[dia], width=11, relief='groove',
                          command=lambda dia=dia: self._dia_docente(d['id'], dia)).grid(row=0, column=c, padx=1)
            fila = 1
            for fr in self.p.datos.franjas_de(j['id']):
                if fr['descanso']:
                    tk.Label(g, text=fr['inicio'], width=7, anchor='e').grid(row=fila, column=0, padx=4)
                else:
                    b = tk.Button(g, text=fr['inicio'], width=7, relief='groove',
                                  command=lambda fid=fr['id']: self._grupo_docente(d['id'], fid=fid))
                    b.grid(row=fila, column=0, padx=(0, 4), pady=1)
                    self._ayuda_flotante(b, 'Cambiar esta hora en todos los días: no puede ↔ puede')
                for c, dia in enumerate(j['dias'], start=1):
                    if fr['descanso']:
                        tk.Label(g, text='descanso', fg='#999', width=11).grid(row=fila, column=c)
                        continue
                    est = self.p.estado_celda(d['id'], dia, fr['id'])
                    b = tk.Button(g, width=10, relief='flat', bg=COLOR_ESTADO[est], text=TEXTO_ESTADO[est])
                    b.configure(command=lambda b=b, dia=dia, fid=fr['id']: self._celda_docente(d['id'], dia, fid, b))
                    b.grid(row=fila, column=c, padx=1, pady=1)
                fila += 1
        abajo = ttk.Frame(self.panel_doc)
        abajo.pack(anchor='w', pady=10)

        def guardar(k):
            return lambda v: r.__setitem__(k, v or None)
        self._numero(abajo, 'Máximo de clases por día (0 = sin límite):', r.get('max_dia') or 0, 0, 12,
                     guardar('max_dia')).pack(anchor='w')
        self._numero(abajo, 'Mínimo de clases los días que viene (0 = la regla general):', r.get('min_dia') or 0, 0, 12,
                     guardar('min_dia')).pack(anchor='w', pady=(2, 0))
        self._numero(abajo, 'Máximo de horas seguidas (0 = la regla general):', r.get('max_seguidas') or 0, 0, 10,
                     guardar('max_seguidas')).pack(anchor='w', pady=2)
        self._numero(abajo, 'Permanencia de este docente (horas, 0 = la regla general):', r.get('permanencia') or 0, 0, 14,
                     guardar('permanencia'), 0.5).pack(anchor='w')
        general = nucleo.max_dias_largos_general(self.p.cond)
        self._opcion_dias(abajo, 'Máximo de días largos a la semana (ej.: días de 7 h):',
                          nucleo._entero_o_nada(r.get('max_dias_largos')),
                          f'Regla general ({"sin límite" if general is None else general})',
                          lambda v: r.__setitem__('max_dias_largos', v)).pack(anchor='w', pady=(2, 0))
        if extra:
            self._numero(abajo, f'Tiene {extra} hora(s) extra (hasta {extra} día(s) largo(s)): su día puede alargarse '
                                f'hasta (horas más; 0 = la regla general):',
                         r.get('permanencia_extra') or 0, 0, 6, guardar('permanencia_extra'), 0.5).pack(anchor='w', pady=2)
        fila_v = ttk.Frame(abajo)
        fila_v.pack(anchor='w', pady=(4, 0))
        var_viaja = tk.BooleanVar(value=bool(r.get('viaja')))
        modos = [('ambos', 'lunes primeras horas libres o viernes últimas horas libres'),
                 ('lunes', 'el lunes: primeras horas libres'), ('viernes', 'el viernes: últimas horas libres')]
        cb_viaja = ttk.Combobox(fila_v, state='readonly', width=52, values=[t for _, t in modos])
        cb_viaja.current([m for m, _ in modos].index(nucleo.modo_viaja(r.get('viaja'))))

        def cambio_viaja(*_):
            r['viaja'] = modos[cb_viaja.current()][0] if var_viaja.get() else False
            sel = self.lb_doc.curselection()
            self._llenar_lista_docentes()
            if sel:
                self.lb_doc.selection_set(sel[0])
        ttk.Checkbutton(fila_v, text='No vive en el municipio (viaja). Si le tocan días largos, compensar:',
                        variable=var_viaja, command=cambio_viaja).pack(side='left')
        cb_viaja.pack(side='left', padx=4)
        cb_viaja.bind('<<ComboboxSelected>>', cambio_viaja)
        fila_s = ttk.Frame(abajo)
        fila_s.pack(anchor='w', pady=(4, 0))
        ttk.Label(fila_s, text='Salón propio (sus clases van allá):').pack(side='left')

        def guardar_salon(v):
            if v:
                r['salon'] = v
            else:
                r.pop('salon', None)
        self._combo_salon(fila_s, r.get('salon'), guardar_salon).pack(side='left', padx=6)
        var_libre = tk.BooleanVar(value=bool(r.get('dia_libre')))
        ttk.Checkbutton(abajo, text='Pide un día sin clases a la semana (si se puede)', variable=var_libre,
                        command=lambda: r.__setitem__('dia_libre', var_libre.get())).pack(anchor='w', pady=(4, 0))
        ex = self.p.cond.get('excluyente') or {}
        if ex.get('activa'):
            var_sin = tk.BooleanVar(value=bool(r.get('sin_excluyente')))
            ttk.Checkbutton(abajo, text=f'A este docente no se le aplica la regla de la hora {ex.get("b")} y la hora {ex.get("a")}',
                            variable=var_sin, command=lambda: r.__setitem__('sin_excluyente', var_sin.get())).pack(anchor='w')

    def _ver_curso(self, c, panel=None):
        D = self.p.datos
        panel = panel or self.panel_cur
        self._limpiar(panel)
        r = self.p.curso(c['id'])
        tk.Label(panel, text=f'Curso {c["nombre"]}', bg=CARD, fg=TINTA, font=('Segoe UI', 13, 'bold')).pack(anchor='w')
        fila = tk.Frame(panel, bg=CARD)
        fila.pack(anchor='w', pady=(6, 4))
        tk.Label(fila, text='Salón propio:', bg=CARD).pack(side='left')

        def guardar(v):
            if v:
                r['salon'] = v
            else:
                r.pop('salon', None)
            self._llenar_cursos()
        self._combo_salon(fila, r.get('salon'), guardar).pack(side='left', padx=6)
        fila_dir = tk.Frame(panel, bg=CARD)
        fila_dir.pack(anchor='w', pady=(2, 4))
        tk.Label(fila_dir, text='Director(a) de grado:', bg=CARD).pack(side='left')
        docs = [None] + [d['id'] for d in sorted(D.docentes.values(), key=lambda d: d['nombre'])]
        cb_dir = ttk.Combobox(fila_dir, state='readonly', width=34,
                              values=['— Sin director —'] + [D.nombre_docente(x) for x in docs[1:]])
        actual = especiales.director(self.p, c['id'])
        cb_dir.current(docs.index(actual) if actual in docs else 0)

        def guardar_dir(e=None):
            r['director'] = docs[cb_dir.current()]
        cb_dir.bind('<<ComboboxSelected>>', guardar_dir)
        cb_dir.pack(side='left', padx=6)
        tk.Label(panel, text='Marque en rojo las horas en que este curso NO tiene clase (sale temprano, actividad fija, '
                             'etc.). El generador no le pondrá clases ahí.', bg=CARD, fg='#475569', wraplength=560,
                 justify='left').pack(anchor='w', pady=(6, 6))
        jid = D.jornada_de_curso[c['id']]

        def siguiente(d, f):
            return 'no_puede' if self.p.alternar_celda_curso(c['id'], d, f) else 'libre'
        self._rejilla(panel, [D.jornadas[jid]], lambda d, f: 'no_puede' if self.p.celda_curso(c['id'], d, f) else 'libre',
                      siguiente, {'libre': BLOQ_LIBRE, 'no_puede': BLOQ_NO}, {'libre': 'Clase', 'no_puede': 'Sin clase'},
                      refrescar=self._llenar_cursos)

    def _ver_area(self, area, panel=None):
        D = self.p.datos
        panel = panel or self.panel_mat
        self._limpiar(panel)
        mats = ', '.join(sorted(D.nombre_materia(m) for m in D.areas.get(area, [])))
        tk.Label(panel, text=f'Área {area}', bg=CARD, fg=TINTA, font=('Segoe UI', 13, 'bold')).pack(anchor='w')
        tk.Label(panel, text=f'Materias: {mats}', bg=CARD, fg='#64748b', wraplength=560, justify='left').pack(anchor='w')
        tk.Label(panel, text='Toque una casilla: verde = puede, rojo = las clases del área NO van a esa hora, '
                             'amarillo = mejor no, azul = preferible (el generador procura ponerlas ahí). Vale para todos los cursos y docentes del área.', bg=CARD,
                 fg='#475569', wraplength=560, justify='left').pack(anchor='w', pady=(4, 6))

        self._rejilla(panel, self.p.jornadas_de_area(area), lambda d, f: self.p.estado_celda_area(area, d, f),
                      lambda d, f: self.p.siguiente_estado_area(area, d, f), COLOR_AREA, TEXTO_AREA,
                      refrescar=self._llenar_areas)
    def _celda_area(self, area, dia, fid, boton):
        est = self.p.siguiente_estado_area(area, dia, fid)
        boton.configure(bg=COLOR_AREA[est], text=TEXTO_AREA[est])

    def _celda_curso(self, cid, dia, fid, boton):
        no = self.p.alternar_celda_curso(cid, dia, fid)
        boton.configure(bg=ROJO if no else VERDE, text='Sin clase' if no else '')

    def _celda_docente(self, did, dia, fid, boton):
        est = self.p.siguiente_estado(did, dia, fid)
        boton.configure(bg=COLOR_ESTADO[est], text=TEXTO_ESTADO[est])

    def _dia_docente(self, did, dia):
        self._grupo_docente(did, dia=dia)

    def _grupo_docente(self, did, dia=None, fid=None, todo=False):
        """Cambia de una vez un día, una hora (en todos los días) o la semana completa del docente: si todas esas
        casillas ya estaban en «no puede» quedan libres; si no, todas quedan en «no puede»."""
        claves = self.p.casillas_docente(did, dia=dia, fid=fid, todo=todo)
        if not claves:
            return
        nuevo = 'libre' if all(self.p.estado_celda(did, x, y) == 'no_puede' for x, y in claves) else 'no_puede'
        for x, y in claves:
            self.p.poner_celda(did, x, y, nuevo)
        self._ver_docente()

    # --- 4. Reuniones y grupos -----------------------------------------------
    def tab_grupos(self):
        f = self._pagina('9. Reuniones y clases juntas')
        reu = ttk.LabelFrame(f, text='Reuniones de área: se busca una hora en que puedan todos (o la mayoría); '
                                     'si no, una segunda reunión con el jefe de área', padding=6)
        reu.pack(fill='both', expand=True)
        var_juntas = tk.BooleanVar(value=bool(self.p.cond.get('reuniones_juntas')))

        def cambio_juntas():
            self.p.cond['reuniones_juntas'] = var_juntas.get()
            self._llenar_grupos()
        ttk.Checkbutton(reu, text='Todas las reuniones de área el mismo día y a la misma hora (ej.: la última hora del '
                                  'martes para todos)', variable=var_juntas, command=cambio_juntas).pack(anchor='w')
        marco, self.tv_reu = self._tabla(reu, [('nombre', 'Reunión', 200), ('docentes', 'Docentes', 70),
                                               ('jefe', 'Jefe de área', 180), ('hora', 'Hora', 360)], 7)
        marco.pack(fill='both', expand=True)
        bot = ttk.Frame(reu)
        bot.pack(fill='x', pady=4)
        ttk.Button(bot, text='Crear una por área', command=self._reuniones_area).pack(side='left')
        ttk.Button(bot, text='Nueva', command=lambda: self._editar_reunion(None)).pack(side='left', padx=4)
        ttk.Button(bot, text='Editar', command=self._editar_reunion_sel).pack(side='left')
        ttk.Button(bot, text='Quitar', command=self._quitar_reunion).pack(side='left', padx=4)
        ttk.Button(bot, text='Jefes de área', command=self._jefes_area).pack(side='left')
        ttk.Button(bot, text='👥 Reunión de cada docente', command=self._reunion_de_cada).pack(side='left', padx=4)
        ttk.Button(bot, text='🔎 Buscar horas', command=self._llenar_grupos).pack(side='left', padx=4)
        ttk.Button(bot, text='🤝 Buscar hora en el horario armado', command=self.reuniones_horario).pack(side='left')
        sim = ttk.LabelFrame(f, text='Clases simultáneas: van a la misma hora (inglés por niveles, media técnica, '
                                     'educación física de dos cursos…)', padding=6)
        sim.pack(fill='both', expand=True, pady=(8, 0))
        marco, self.tv_sim = self._tabla(sim, [('nombre', 'Nombre', 200), ('clases', 'Clases', 620)], 6)
        marco.pack(fill='both', expand=True)
        bot = ttk.Frame(sim)
        bot.pack(fill='x', pady=4)
        ttk.Button(bot, text='Nueva', command=self._nueva_simultanea).pack(side='left')
        ttk.Button(bot, text='Quitar', command=self._quitar_simultanea).pack(side='left', padx=4)
        mg = ttk.LabelFrame(f, text='Multigrado (Escuela Nueva): cursos que ven clase juntos, con el mismo docente y en la '
                                    'misma aula. La misma materia del mismo docente va a la misma hora para todo el grupo.',
                            padding=6)
        mg.pack(fill='both', expand=True, pady=(8, 0))
        marco, self.tv_mg = self._tabla(mg, [('nombre', 'Grupo', 200), ('cursos', 'Cursos', 620)], 4)
        marco.pack(fill='both', expand=True)
        bot = ttk.Frame(mg)
        bot.pack(fill='x', pady=4)
        ttk.Button(bot, text='Nuevo grupo', command=self._nuevo_multigrado).pack(side='left')
        ttk.Button(bot, text='Quitar', command=self._quitar_multigrado).pack(side='left', padx=4)
        self._llenar_grupos()

    def _llenar_grupos(self):
        D = self.p.datos
        horas = {r['nombre']: r for r in self.p.ver_reuniones()}
        self.tv_reu.delete(*self.tv_reu.get_children())
        for i, r in enumerate(self.p.cond['reuniones']):
            h = horas.get(r.get('nombre') or 'Reunión de área')
            texto = '—'
            if h:
                texto = self.p.texto_reuniones({'reuniones': [h]})[0].split(': ', 1)[-1]
            self.tv_reu.insert('', 'end', iid=str(i), values=(r.get('nombre'), len(r.get('docentes', [])),
                                                              D.nombre_docente(r.get('jefe')) if r.get('jefe') else '—', texto))
        self.tv_sim.delete(*self.tv_sim.get_children())
        for i, g in enumerate(self.p.cond['simultaneas']):
            clases = [f"{D.nombre_curso(D.asignaciones[a]['curso'])} {D.nombre_materia(D.asignaciones[a]['materia'])}"
                      for a in g['asignaciones'] if a in D.asignaciones]
            self.tv_sim.insert('', 'end', iid=str(i), values=(g.get('nombre'), ' + '.join(clases)))
        if hasattr(self, 'tv_mg'):
            self.tv_mg.delete(*self.tv_mg.get_children())
            for i, g in enumerate(self.p.cond.get('multigrado', [])):
                self.tv_mg.insert('', 'end', iid=str(i), values=(
                    g.get('nombre'), ', '.join(D.nombre_curso(c) for c in g.get('cursos', []))))

    def _nuevo_multigrado(self):
        D = self.p.datos
        cursos = [c for c in D.crudo['cursos'] if c['id'] in D.jornada_de_curso]
        v = tk.Toplevel(self)
        v.title('Grupo multigrado')
        v.transient(self)
        v.grab_set()
        cuerpo = ttk.Frame(v, padding=12)
        cuerpo.pack(fill='both', expand=True)
        ttk.Label(cuerpo, text='Nombre (ej.: Sede La Esperanza 1.º a 5.º)').pack(anchor='w')
        e = ttk.Entry(cuerpo, width=50)
        e.pack(anchor='w')
        ttk.Label(cuerpo, text='Cursos que ven clase juntos (Ctrl + clic):').pack(anchor='w', pady=(8, 2))
        lb = tk.Listbox(cuerpo, selectmode='extended', height=14, width=50, exportselection=False)
        for c in cursos:
            lb.insert('end', f"{c['nombre']}" + (f" · {c.get('sede')}" if c.get('sede') else ''))
        lb.pack(fill='both', expand=True)
        ttk.Label(cuerpo, text='Para que vayan juntas, la materia de cada curso debe tener el mismo docente.',
                  style='Ayuda.TLabel').pack(anchor='w', pady=4)

        def aceptar():
            m = self.p.agregar_multigrado(e.get().strip(), [cursos[k]['id'] for k in lb.curselection()])
            if m:
                return messagebox.showwarning(TITULO, m, parent=v)
            v.destroy()
            self._llenar_grupos()
            self._llenar_datos()
        ttk.Button(cuerpo, text='Guardar', command=aceptar).pack(anchor='e', pady=8)

    def _quitar_multigrado(self):
        sel = self.tv_mg.focus()
        if sel:
            del self.p.cond['multigrado'][int(sel)]
            self._llenar_grupos()

    def _reuniones_area(self):
        n = self.p.reuniones_por_area()
        if not n:
            messagebox.showinfo(TITULO, 'No hay áreas nuevas con dos o más docentes. Revise que las materias tengan '
                                        'su área en la plataforma.')
        self._llenar_grupos()
        self.avisar(f'{n} reunión(es) creada(s). Escoja el jefe de cada área.')
        if n:
            self._jefes_area()

    def _reunion_de_cada(self):
        """Una fila por docente: a qué reunión de área va (una sola). Por defecto, la de su área principal."""
        D = self.p.datos
        reus = self.p.cond.get('reuniones', [])
        if not reus:
            return messagebox.showinfo(TITULO, 'Primero cree las reuniones (por ejemplo, «Crear una por área»).')
        self.p.ordenar_reuniones()
        v = tk.Toplevel(self)
        v.title('Reunión de cada docente')
        v.transient(self)
        v.geometry('820x620')
        ttk.Label(v, text='Cada docente va a una sola reunión de área. Escoja «(ninguna)» si no participa; los que no '
                          'puedan asistir reciben el acta.', style='Ayuda.TLabel', wraplength=780, padding=(10, 8)).pack(
            anchor='w')
        marco = ttk.Frame(v)
        marco.pack(fill='both', expand=True, padx=10)
        lienzo = tk.Canvas(marco, highlightthickness=0)
        sb = ttk.Scrollbar(marco, orient='vertical', command=lienzo.yview)
        lienzo.configure(yscrollcommand=sb.set)
        sb.pack(side='right', fill='y')
        lienzo.pack(side='left', fill='both', expand=True)
        filas = ttk.Frame(lienzo)
        lienzo.create_window((0, 0), window=filas, anchor='nw')
        filas.bind('<Configure>', lambda e: lienzo.configure(scrollregion=lienzo.bbox('all')))
        nombres = ['(ninguna)'] + [r.get('nombre') or f'Reunión {k + 1}' for k, r in enumerate(reus)]
        con_clase = {a.get('docente') for a in D.asignaciones.values() if a.get('docente')}
        self.cb_reunion_doc = []
        for k, d in enumerate(sorted((x for x in D.docentes.values() if x['id'] in con_clase), key=lambda x: x['nombre'])):
            ttk.Label(filas, text=d['nombre'], width=36).grid(row=k, column=0, sticky='w', pady=1)
            cb = ttk.Combobox(filas, state='readonly', width=34, values=nombres)
            j = self.p.reunion_de(d['id'])
            cb.current(0 if j is None else j + 1)
            cb.grid(row=k, column=1, sticky='w', padx=4)
            areas = self.p.areas_de_docente(d['id'])
            principal = self.p.area_principal(d['id'])
            ttk.Label(filas, text=', '.join(('★ ' if a == principal else '') + a for a in areas)[:70],
                      style='Ayuda.TLabel').grid(row=k, column=2, sticky='w')
            self.cb_reunion_doc.append((d['id'], cb))

        def guardar():
            for did, cb in self.cb_reunion_doc:
                k = cb.current()
                self.p.poner_en_reunion(did, None if k <= 0 else k - 1)
            v.destroy()
            self._llenar_grupos()
            self.avisar('Listo: cada docente quedó en una sola reunión de área.')
        self.guardar_reunion_doc = guardar
        ttk.Button(v, text='Guardar', command=guardar).pack(anchor='e', padx=10, pady=8)
        return v

    def _jefes_area(self):
        """Una ventana con cada reunión y una lista para escoger su jefe de área (entre sus docentes)."""
        D = self.p.datos
        reus = self.p.cond.get('reuniones', [])
        if not reus:
            return messagebox.showinfo(TITULO, 'Primero cree las reuniones (por ejemplo, «Crear una por área»).')
        v = tk.Toplevel(self)
        v.title('Jefes de área')
        v.transient(self)
        cuerpo = ttk.Frame(v, padding=12)
        cuerpo.pack(fill='both', expand=True)
        ttk.Label(cuerpo, text='Escoja el jefe de cada área. El jefe siempre va a la reunión; si no pueden todos, se '
                               'hace una segunda con él.', style='Ayuda.TLabel', wraplength=560).grid(
            row=0, column=0, columnspan=2, sticky='w', pady=(0, 8))
        self.cb_jefes = []
        for k, r in enumerate(reus, start=1):
            miembros = sorted([int(x) for x in r.get('docentes', []) if int(x) in D.docentes], key=D.nombre_docente)
            ttk.Label(cuerpo, text=r.get('nombre') or 'Reunión').grid(row=k, column=0, sticky='w', padx=(0, 8), pady=1)
            cb = ttk.Combobox(cuerpo, state='readonly', width=40,
                              values=['(sin jefe)'] + [D.nombre_docente(d) for d in miembros])
            cb.current(miembros.index(int(r['jefe'])) + 1 if r.get('jefe') and int(r['jefe']) in miembros else 0)
            cb.grid(row=k, column=1, sticky='w', pady=1)
            self.cb_jefes.append((r, miembros, cb))

        def guardar():
            for r, miembros, cb in self.cb_jefes:
                r['jefe'] = miembros[cb.current() - 1] if cb.current() > 0 else None
            v.destroy()
            self._llenar_grupos()
            self.avisar('Jefes de área guardados.')
        self.guardar_jefes = guardar
        ttk.Button(cuerpo, text='Guardar', command=guardar).grid(row=len(reus) + 1, column=1, sticky='e', pady=10)
        return v

    def reuniones_horario(self):
        """Con el horario que se está viendo, busca la hora de cada reunión y ofrece mover las clases que estorban."""
        if self._esperar():
            return None
        alt = self._alt()
        if not alt:
            return messagebox.showinfo(TITULO, 'Primero arme o genere un horario («11. Horario»).')
        if not self.p.cond.get('reuniones'):
            return messagebox.showinfo(TITULO, 'No hay reuniones. Créelas en «9. Reuniones y clases juntas».')
        prop = self.p.reuniones_en_horario(alt)
        self.propuestas_reu = (alt, prop)
        v = tk.Toplevel(self)
        v.title('Reuniones en el horario')
        v.transient(self._encima())
        cuerpo = ttk.Frame(v, padding=12)
        cuerpo.pack(fill='both', expand=True)
        ttk.Label(cuerpo, text=f'Horario «{alt.get("nombre", "Horario")}»', font=('Segoe UI', 11, 'bold')).pack(anchor='w')
        for t in self.p.texto_reuniones_en_horario(prop, alt):
            ttk.Label(cuerpo, text='• ' + t, wraplength=760).pack(anchor='w', pady=1)
        n = sum(len(ks) for x in prop for ks in x['mover'].values())
        abajo = ttk.Frame(cuerpo)
        abajo.pack(fill='x', pady=(10, 0))
        if n:
            ttk.Label(cuerpo, text=f'«Acomodar» deja cada reunión fija en esa hora, saca las {n} clase(s) que estorban y '
                                   'las vuelve a ubicar en otra hora (Completar lo que falta).', style='Ayuda.TLabel',
                      wraplength=760).pack(anchor='w', before=abajo)
        ttk.Button(abajo, text='🤝 Acomodar' if n else 'Dejar las reuniones en esas horas',
                   command=lambda: (v.destroy(), self._acomodar_reuniones())).pack(side='left')
        ttk.Button(abajo, text='Cerrar', command=v.destroy).pack(side='right')
        return v

    def _acomodar_reuniones(self):
        alt, prop = self.propuestas_reu
        if alt not in self.p.alternativas:
            return
        self._paso(alt)
        n = self.p.acomodar_reuniones(alt, prop)
        self._llenar_grupos()
        self._actualizar_fila()
        self._ver()
        self.ir('horario')
        if n:
            self.avisar(f'Reuniones fijadas. {n} clase(s) salieron de esas horas; ubicándolas en otro lugar…')
            self._completar()
        else:
            self.avisar('Reuniones fijadas en esas horas.')

    def _editar_reunion_sel(self):
        sel = self.tv_reu.focus()
        if sel:
            self._editar_reunion(int(sel))

    def _editar_reunion(self, i):
        D = self.p.datos
        r = self.p.cond['reuniones'][i] if i is not None else {'nombre': 'Reunión de área', 'docentes': [], 'jefe': None,
                                                               'modo': 'auto', 'dos': False}
        v = tk.Toplevel(self)
        v.title('Reunión de área')
        v.transient(self)
        v.grab_set()
        cuerpo = ttk.Frame(v, padding=12)
        cuerpo.pack(fill='both', expand=True)
        ttk.Label(cuerpo, text='Nombre').grid(row=0, column=0, sticky='w')
        e_nom = ttk.Entry(cuerpo, width=40)
        e_nom.insert(0, r.get('nombre') or '')
        e_nom.grid(row=0, column=1, sticky='w')
        docs = sorted(D.docentes.values(), key=lambda d: d['nombre'])
        ttk.Label(cuerpo, text='Participantes (clic para marcar o desmarcar). Cada docente va a una sola reunión: si '
                               'marca a uno que está en otra, pasa a esta.', wraplength=420).grid(
            row=1, column=0, columnspan=2, sticky='w', pady=(8, 2))
        lb = tk.Listbox(cuerpo, selectmode='multiple', height=14, width=60, exportselection=False)
        reus = self.p.cond.get('reuniones', [])
        for k, d in enumerate(docs):
            j = self.p.reunion_de(d['id'])
            otra = f'   (está en {reus[j].get("nombre")})' if j is not None and j != i else ''
            areas = ', '.join(self.p.areas_de_docente(d['id']))
            lb.insert('end', d['nombre'] + (f' · {areas}' if areas else '') + otra)
            if otra:
                lb.itemconfig('end', foreground='#92400e')
            if d['id'] in [int(x) for x in r.get('docentes', [])]:
                lb.selection_set(k)
        lb.grid(row=2, column=0, columnspan=2, sticky='we')
        ttk.Label(cuerpo, text='Jefe de área').grid(row=3, column=0, sticky='w', pady=(8, 0))
        cb_jefe = ttk.Combobox(cuerpo, state='readonly', width=37, values=['(ninguno)'] + [d['nombre'] for d in docs])
        cb_jefe.current(next((k + 1 for k, d in enumerate(docs) if d['id'] == r.get('jefe')), 0))
        cb_jefe.grid(row=3, column=1, sticky='w', pady=(8, 0))
        var_dos = tk.BooleanVar(value=r.get('dos', True))
        ttk.Checkbutton(cuerpo, text='Si no pueden todos, hacer una segunda reunión con el jefe (si no, los que no '
                                     'pueden reciben el acta)', variable=var_dos).grid(
            row=4, column=0, columnspan=2, sticky='w', pady=4)
        var_fija = tk.BooleanVar(value=r.get('modo') == 'fija')
        ttk.Checkbutton(cuerpo, text='Poner yo el día y la hora:', variable=var_fija).grid(row=5, column=0, sticky='w')
        fila = ttk.Frame(cuerpo)
        fila.grid(row=5, column=1, sticky='w')
        dias_todos = sorted({d for j in D.jornadas.values() for d in j['dias']}) or [1, 2, 3, 4, 5]
        cb_dia = ttk.Combobox(fila, state='readonly', width=11, values=[nucleo.DIAS[d] for d in dias_todos])
        cb_dia.current(dias_todos.index(int(r['dia'])) if r.get('dia') and int(r['dia']) in dias_todos else 0)
        cb_dia.pack(side='left')
        horas = sorted({f['inicio'] for f in D.franjas.values() if not f['descanso']})
        cb_hora = ttk.Combobox(fila, state='readonly', width=7, values=horas)
        if r.get('hora') in horas:
            cb_hora.set(r['hora'])
        elif horas:
            cb_hora.current(len(horas) - 1)
        cb_hora.pack(side='left', padx=4)

        def aceptar():
            r['nombre'] = e_nom.get().strip() or 'Reunión de área'
            elegidos = [docs[k]['id'] for k in lb.curselection()]
            r['docentes'] = list(elegidos)
            r['jefe'] = docs[cb_jefe.current() - 1]['id'] if cb_jefe.current() > 0 else None
            r['dos'] = var_dos.get()
            r['modo'] = 'fija' if var_fija.get() else 'auto'
            r['dia'] = dias_todos[max(0, cb_dia.current())]
            r['hora'] = cb_hora.get()
            if i is None:
                self.p.cond['reuniones'].append(r)
            idx = self.p.cond['reuniones'].index(r)
            for did in elegidos:                     # cada docente, en una sola reunión
                self.p.poner_en_reunion(did, idx)
            v.destroy()
            self._llenar_grupos()
        ttk.Button(cuerpo, text='Guardar', command=aceptar).grid(row=6, column=1, sticky='e', pady=10)

    def _quitar_reunion(self):
        sel = self.tv_reu.focus()
        if sel:
            del self.p.cond['reuniones'][int(sel)]
            self._llenar_grupos()

    def _nueva_simultanea(self):
        D = self.p.datos
        asigs = sorted(D.asignaciones.values(), key=lambda a: (D.nombre_materia(a['materia']), D.nombre_curso(a['curso'])))
        v = tk.Toplevel(self)
        v.title('Clases simultáneas')
        v.transient(self)
        v.grab_set()
        cuerpo = ttk.Frame(v, padding=12)
        cuerpo.pack(fill='both', expand=True)
        ttk.Label(cuerpo, text='Nombre (ej.: Inglés por niveles 6.º)').pack(anchor='w')
        e = ttk.Entry(cuerpo, width=50)
        e.pack(anchor='w')
        ttk.Label(cuerpo, text='Escoja las clases que van a la misma hora (Ctrl + clic):').pack(anchor='w', pady=(8, 2))
        lb = tk.Listbox(cuerpo, selectmode='extended', height=16, width=70, exportselection=False)
        for a in asigs:
            lb.insert('end', f"{D.nombre_materia(a['materia'])} · {D.nombre_curso(a['curso'])} · "
                             f"{D.nombre_docente(a.get('docente'))} ({D.ih(a['id'], self.p.cond)} h)")
        lb.pack(fill='both', expand=True)

        def aceptar():
            m = self.p.agregar_simultanea(e.get().strip(), [asigs[k]['id'] for k in lb.curselection()])
            if m and 'Quedó' not in m:
                return messagebox.showwarning(TITULO, m, parent=v)
            if m:
                messagebox.showinfo(TITULO, m, parent=v)
            v.destroy()
            self._llenar_grupos()
        ttk.Button(cuerpo, text='Guardar', command=aceptar).pack(anchor='e', pady=8)

    def _quitar_simultanea(self):
        sel = self.tv_sim.focus()
        if sel:
            del self.p.cond['simultaneas'][int(sel)]
            self._llenar_grupos()

    # --- 5. Otras tareas: actividades complementarias y descansos -------------
    def tab_tareas(self):
        f = self._pagina('10. Actividades, descansos y portería')
        act = ttk.LabelFrame(f, text='Actividades complementarias: atención a padres, planeación, proyectos… '
                                     'Se ubican después de las clases, primero en los huecos de cada docente.', padding=6)
        act.pack(fill='both', expand=True)
        marco, self.tv_act = self._tabla(act, [('nombre', 'Actividad', 220), ('docentes', 'Docentes', 260),
                                               ('horas', 'Horas/semana', 95), ('max', 'Máx./día', 70),
                                               ('fijas', 'Horas fijadas a mano', 220)], 6)
        marco.pack(fill='both', expand=True)
        bot = ttk.Frame(act)
        bot.pack(fill='x', pady=4)
        ttk.Button(bot, text='Nueva', command=self._nueva_actividad).pack(side='left')
        ttk.Button(bot, text='Quitar', command=self._quitar_actividad).pack(side='left', padx=4)
        ttk.Button(bot, text='🕑 Escoger las horas a mano…', command=self._horas_actividad).pack(side='left', padx=4)
        ttk.Label(bot, text='Ej.: reunión de padres el jueves a la última hora. Esas horas quedan sin clase para sus '
                            'docentes; las que falten las ubica el generador.', style='Ayuda.TLabel').pack(side='left', padx=6)
        des = ttk.LabelFrame(f, text='Acompañamiento de descansos: zonas (patio, tienda, baños…) y cuántos docentes '
                                     'cuidan cada una. Se escogen docentes que tienen clase justo antes o después.', padding=6)
        des.pack(fill='both', expand=True, pady=(8, 0))
        ac = self.p.cond.setdefault('acompanamiento', {'zonas': [], 'max_semana': 2})
        marco, self.tv_zon = self._tabla(des, [('zona', 'Zona', 260), ('cuantos', 'Docentes por descanso', 160)], 5)
        marco.pack(fill='both', expand=True)
        bot = ttk.Frame(des)
        bot.pack(fill='x', pady=4)
        ttk.Button(bot, text='Agregar zona', command=self._nueva_zona).pack(side='left')
        ttk.Button(bot, text='Quitar', command=self._quitar_zona).pack(side='left', padx=4)
        self._numero(bot, '   Máximo de turnos por docente a la semana:', ac.get('max_semana') or 2, 1, 15,
                     lambda v: ac.__setitem__('max_semana', v)).pack(side='left')
        self._seccion_porteria(f)
        self._llenar_tareas()

    # --- Portería ------------------------------------------------------------------------------------------------
    def _seccion_porteria(self, f):
        po = self.p.cond.setdefault('porteria', nucleo.condiciones_vacias()['porteria'])
        caja = ttk.LabelFrame(f, text='Turnos de portería: recibir a los estudiantes antes de la 1.ª hora o despedirlos '
                                      'después de la última. Se prefiere a quien ya está a esa hora y se rota parejo.',
                              padding=6)
        caja.pack(fill='both', expand=True, pady=(8, 0))
        marco, self.tv_por = self._tabla(caja, [('nombre', 'Turno', 200), ('tipo', 'Entrada o salida', 120),
                                                ('min', 'Minutos', 70), ('cuantos', 'Docentes por turno', 130),
                                                ('sede', 'Sede', 160)], 4)
        marco.pack(fill='both', expand=True)
        bot = ttk.Frame(caja)
        bot.pack(fill='x', pady=4)
        ttk.Button(bot, text='Agregar turno', command=self._nuevo_turno).pack(side='left')
        ttk.Button(bot, text='Quitar', command=self._quitar_turno).pack(side='left', padx=4)
        ttk.Button(bot, text='Quiénes no hacen portería…', command=self._excluir_porteria).pack(side='left', padx=4)
        ttk.Button(bot, text='👁 Ver turnos y rotación…', command=self._ver_porteria).pack(side='left', padx=4)
        bot2 = ttk.Frame(caja)
        bot2.pack(fill='x')
        self._numero(bot2, 'Máximo de turnos por docente a la semana (0 = sin tope):', po.get('max_semana') or 0, 0, 15,
                     lambda v: (po.__setitem__('max_semana', v), self._recalcular_porteria())).pack(side='left')
        self.var_por_perm = tk.BooleanVar(value=po.get('cuenta_permanencia', True))

        def perm():
            po['cuenta_permanencia'] = bool(self.var_por_perm.get())
            self._recalcular_porteria()
        ttk.Checkbutton(bot2, text='El turno cuenta como tiempo en el colegio (permanencia)', variable=self.var_por_perm,
                        command=perm).pack(side='left', padx=12)
        self.lbl_por_exc = ttk.Label(bot2, text='', style='Ayuda.TLabel')
        self.lbl_por_exc.pack(side='left', padx=6)

    def _llenar_porteria(self):
        if 'tv_por' not in self.__dict__:
            return
        po = self.p.cond.setdefault('porteria', nucleo.condiciones_vacias()['porteria'])
        self.tv_por.delete(*self.tv_por.get_children())
        for i, t in enumerate(po.get('turnos', [])):
            self.tv_por.insert('', 'end', iid=str(i), values=(t.get('nombre'), 'Entrada' if t.get('tipo') == 'entrada'
                                                              else 'Salida', t.get('minutos') or 15, t.get('cuantos') or 1,
                                                              t.get('sede') or 'Todas'))
        n = len(po.get('excluir', []))
        self.lbl_por_exc.configure(text=f'{n} docente(s) no hacen portería.' if n else '')

    def _recalcular_porteria(self):
        """Con cada cambio en los turnos, se vuelven a repartir en los horarios que ya hay."""
        if self.generando:
            return
        for alt in self.p.alternativas:
            if alt.get('sesiones') is not None:
                self.p.complementos(alt)
        self._llenar_porteria()

    def _nuevo_turno(self):
        D = self.p.datos
        v = tk.Toplevel(self)
        v.title('Turno de portería')
        v.transient(self)
        v.grab_set()
        c = ttk.Frame(v, padding=12)
        c.pack(fill='both', expand=True)
        var_tipo = tk.StringVar(value='entrada')
        e = ttk.Entry(c, width=34)
        e.insert(0, 'Portería de entrada')
        ttk.Label(c, text='Nombre').grid(row=0, column=0, sticky='w')
        e.grid(row=0, column=1, sticky='w')

        def cambio_tipo():
            if e.get().strip() in ('', 'Portería de entrada', 'Portería de salida'):
                e.delete(0, 'end')
                e.insert(0, 'Portería de entrada' if var_tipo.get() == 'entrada' else 'Portería de salida')
        fila = ttk.Frame(c)
        fila.grid(row=1, column=1, sticky='w', pady=4)
        ttk.Label(c, text='Cuándo').grid(row=1, column=0, sticky='w')
        ttk.Radiobutton(fila, text='Entrada (antes de la 1.ª hora)', value='entrada', variable=var_tipo,
                        command=cambio_tipo).pack(side='left')
        ttk.Radiobutton(fila, text='Salida (después de la última)', value='salida', variable=var_tipo,
                        command=cambio_tipo).pack(side='left', padx=8)
        var_min, var_n = tk.IntVar(value=15), tk.IntVar(value=2)
        ttk.Label(c, text='Minutos').grid(row=2, column=0, sticky='w')
        ttk.Spinbox(c, from_=5, to=60, increment=5, width=5, textvariable=var_min).grid(row=2, column=1, sticky='w')
        ttk.Label(c, text='Docentes por turno').grid(row=3, column=0, sticky='w', pady=4)
        ttk.Spinbox(c, from_=1, to=10, width=5, textvariable=var_n).grid(row=3, column=1, sticky='w')
        sedes = sorted({x.get('sede') for x in D.cursos.values() if x.get('sede')})
        var_sede = tk.StringVar(value='Todas')
        if sedes:
            ttk.Label(c, text='Sede').grid(row=4, column=0, sticky='w')
            ttk.Combobox(c, values=['Todas'] + sedes, textvariable=var_sede, state='readonly', width=30).grid(
                row=4, column=1, sticky='w')

        def aceptar():
            try:
                m, n = int(var_min.get()), int(var_n.get())
            except (ValueError, tk.TclError):
                m, n = 15, 1
            sede = var_sede.get()
            self.p.cond['porteria']['turnos'].append({
                'nombre': e.get().strip() or 'Portería', 'tipo': var_tipo.get(), 'minutos': max(5, m),
                'cuantos': max(1, n), 'sede': '' if sede == 'Todas' else sede})
            v.destroy()
            self._recalcular_porteria()
        ttk.Button(c, text='Guardar', command=aceptar).grid(row=5, column=1, sticky='e', pady=8)

    def _quitar_turno(self):
        sel = self.tv_por.focus()
        if sel:
            del self.p.cond['porteria']['turnos'][int(sel)]
            self._recalcular_porteria()

    def _excluir_porteria(self):
        D = self.p.datos
        po = self.p.cond['porteria']
        v = tk.Toplevel(self)
        v.title('Quiénes no hacen portería')
        v.transient(self)
        v.grab_set()
        c = ttk.Frame(v, padding=12)
        c.pack(fill='both', expand=True)
        ttk.Label(c, text='Marque a los docentes que NO hacen portería (directivos, con permiso médico…):').pack(anchor='w')
        docs = sorted(D.docentes.values(), key=lambda d: d['nombre'])
        lb = tk.Listbox(c, selectmode='multiple', height=16, width=50, exportselection=False)
        for k, d in enumerate(docs):
            lb.insert('end', d['nombre'])
            if int(d['id']) in {int(x) for x in po.get('excluir', [])}:
                lb.selection_set(k)
        lb.pack(fill='both', expand=True, pady=6)

        def aceptar():
            po['excluir'] = [docs[k]['id'] for k in lb.curselection()]
            v.destroy()
            self._recalcular_porteria()
        ttk.Button(c, text='Guardar', command=aceptar).pack(anchor='e')

    def _ver_porteria(self):
        alt = self._alt()
        if not alt or alt.get('sesiones') is None:
            return messagebox.showinfo(TITULO, 'Primero arme o genere un horario («11. Horario»).', parent=self)
        if not (self.p.cond.get('porteria') or {}).get('turnos'):
            return messagebox.showinfo(TITULO, 'Agregue primero un turno de portería.', parent=self)
        self.p.complementos(alt)
        D = self.p.datos
        v = tk.Toplevel(self)
        v.title(f'{TITULO} · Portería · {alt.get("nombre", "")}')
        v.transient(self)
        c = ttk.Frame(v, padding=12)
        c.pack(fill='both', expand=True)
        ttk.Label(c, text=f'Turnos de portería · {alt.get("nombre", "")}', font=('Segoe UI', 12, 'bold')).pack(anchor='w')
        txt = tk.Text(c, width=100, height=16, wrap='word')
        txt.pack(fill='both', expand=True, pady=6)
        txt.insert('end', '\n'.join(self.p.texto_porteria(alt)) or 'No quedó ningún turno.')
        txt.insert('end', '\n\nRotación (turnos en la semana):\n')
        txt.insert('end', ' · '.join(f'{D.nombre_docente(d)}: {n}' for d, n in self.p.carga_porteria(alt)))
        avisos = alt.get('avisos_porteria') or []
        if avisos:
            txt.insert('end', '\n\nAvisos:\n' + '\n'.join('• ' + a for a in avisos))
        txt.configure(state='disabled')
        bot = ttk.Frame(c)
        bot.pack(fill='x')

        def cartel():
            ruta = filedialog.asksaveasfilename(parent=v, title='Cartel de turnos', defaultextension='.pdf',
                                                filetypes=[('PDF', '*.pdf')], initialfile='turnos_porteria.pdf')
            if ruta:
                try:
                    impresion.cartel_porteria(self.p, alt, ruta)
                    self.avisar('Cartel de portería guardado.')
                except Exception as e:                  # noqa: BLE001
                    messagebox.showerror(TITULO, f'No se pudo guardar: {e}', parent=v)
        ttk.Button(bot, text='🖨 Cartel en PDF…', command=cartel).pack(side='left')
        ttk.Label(bot, text='En Excel sale en la hoja «Portería».', style='Ayuda.TLabel').pack(side='left', padx=8)
        ttk.Button(bot, text='Cerrar', command=v.destroy).pack(side='right')

    def _llenar_tareas(self):
        D = self.p.datos
        self.tv_act.delete(*self.tv_act.get_children())
        for i, a in enumerate(self.p.cond['actividades']):
            quienes = 'Todos' if not a.get('docentes') else ', '.join(D.nombre_docente(x) for x in a['docentes'][:4]) + (
                f' y {len(a["docentes"]) - 4} más' if len(a['docentes']) > 4 else '')
            fijas = ', '.join(f'{nucleo.DIAS[d][:3]} {D.franjas[f]["inicio"]}' for d, f in sorted(nucleo.celdas(a.get('fijas')))
                              if f in D.franjas) or '—'
            self.tv_act.insert('', 'end', iid=str(i), values=(a.get('nombre'), quienes, a.get('horas'), a.get('max_dia') or 1,
                                                              fijas))
        self.tv_zon.delete(*self.tv_zon.get_children())
        for i, z in enumerate(self.p.cond['acompanamiento']['zonas']):
            self.tv_zon.insert('', 'end', iid=str(i), values=(z['nombre'], z.get('cuantos', 1)))
        self._llenar_porteria()

    def _nueva_actividad(self):
        D = self.p.datos
        v = tk.Toplevel(self)
        v.title('Actividad complementaria')
        v.transient(self)
        v.grab_set()
        cuerpo = ttk.Frame(v, padding=12)
        cuerpo.pack(fill='both', expand=True)
        ttk.Label(cuerpo, text='Nombre (ej.: Atención a padres)').grid(row=0, column=0, sticky='w')
        e = ttk.Entry(cuerpo, width=40)
        e.insert(0, 'Atención a padres')
        e.grid(row=0, column=1, sticky='w')
        var_h, var_m = tk.IntVar(value=1), tk.IntVar(value=1)
        ttk.Label(cuerpo, text='Horas a la semana').grid(row=1, column=0, sticky='w', pady=4)
        ttk.Spinbox(cuerpo, from_=1, to=10, width=5, textvariable=var_h).grid(row=1, column=1, sticky='w')
        ttk.Label(cuerpo, text='Máximo por día').grid(row=2, column=0, sticky='w')
        ttk.Spinbox(cuerpo, from_=1, to=6, width=5, textvariable=var_m).grid(row=2, column=1, sticky='w')
        ttk.Label(cuerpo, text='Docentes (ninguno escogido = todos)').grid(row=3, column=0, columnspan=2, sticky='w', pady=(8, 2))
        docs = sorted(D.docentes.values(), key=lambda d: d['nombre'])
        lb = tk.Listbox(cuerpo, selectmode='extended', height=12, width=50, exportselection=False)
        for d in docs:
            lb.insert('end', d['nombre'])
        lb.grid(row=4, column=0, columnspan=2, sticky='we')

        def aceptar():
            try:
                h, m = int(var_h.get()), int(var_m.get())
            except (ValueError, tk.TclError):
                h, m = 1, 1
            self.p.cond['actividades'].append({'nombre': e.get().strip() or 'Actividad', 'horas': max(1, h),
                                               'max_dia': max(1, m), 'docentes': [docs[k]['id'] for k in lb.curselection()]})
            v.destroy()
            self._llenar_tareas()
        ttk.Button(cuerpo, text='Guardar', command=aceptar).grid(row=5, column=1, sticky='e', pady=8)

    def _horas_actividad(self):
        """Escoger a mano las horas de una actividad (verde = la escoge el generador, azul = fijada aquí)."""
        sel = self.tv_act.focus()
        if not sel:
            messagebox.showinfo(TITULO, 'Escoja primero una actividad de la lista.', parent=self._encima())
            return
        act = self.p.cond['actividades'][int(sel)]
        act.setdefault('fijas', [])
        D = self.p.datos
        quienes = [int(x) for x in act.get('docentes') or []] or sorted(
            {a.get('docente') for a in D.asignaciones.values() if a.get('docente')})
        jornadas = sorted({j for did in quienes for j in D.jornadas_de_docente(did)})
        v = tk.Toplevel(self._encima())
        v.title(f'{TITULO} · {act.get("nombre")}')
        v.transient(self._encima())
        cuerpo = tk.Frame(v, bg=CARD, padx=14, pady=12)
        cuerpo.pack(fill='both', expand=True)
        tk.Label(cuerpo, text=act.get('nombre') or 'Actividad', bg=CARD, fg=TINTA, font=('Segoe UI', 12, 'bold')).pack(anchor='w')
        tk.Label(cuerpo, text='Toque las horas en que va la actividad (azul). Sus docentes no tendrán clase a esas horas; '
                              'si fija menos horas de las que tiene la actividad, el resto lo ubica el generador.',
                 bg=CARD, fg='#475569', wraplength=620, justify='left').pack(anchor='w', pady=(2, 8))

        def estado(d, f):
            return 'fija' if f'{d}-{f}' in act['fijas'] else 'libre'

        def siguiente(d, f):
            k = f'{d}-{f}'
            if k in act['fijas']:
                act['fijas'].remove(k)
            else:
                act['fijas'].append(k)
            return estado(d, f)
        self._rejilla(cuerpo, [D.jornadas[j] for j in jornadas], estado, siguiente,
                      {'libre': BLOQ_LIBRE, 'fija': '#60a5fa'}, {'libre': '', 'fija': 'Actividad'},
                      refrescar=self._llenar_tareas)
        ttk.Button(cuerpo, text='Listo', command=v.destroy).pack(anchor='e', pady=(10, 0))

    def _quitar_actividad(self):
        sel = self.tv_act.focus()
        if sel:
            del self.p.cond['actividades'][int(sel)]
            self._llenar_tareas()

    def _nueva_zona(self):
        n = simpledialog.askstring(TITULO, 'Nombre de la zona (ej.: Patio principal):', parent=self)
        if not n or not n.strip():
            return
        k = simpledialog.askinteger(TITULO, '¿Cuántos docentes la cuidan en cada descanso?', initialvalue=1, minvalue=1,
                                    maxvalue=10, parent=self) or 1
        self.p.cond['acompanamiento']['zonas'].append({'nombre': n.strip(), 'cuantos': k})
        self._llenar_tareas()

    def _quitar_zona(self):
        sel = self.tv_zon.focus()
        if sel:
            del self.p.cond['acompanamiento']['zonas'][int(sel)]
            self._llenar_tareas()

    # --- 6. Horario -----------------------------------------------------------
    def tab_horario(self):
        """Pantalla completa: arriba los botones, abajo las cuadrículas (pestañas). Cada pestaña
        escoge qué horario muestra, así se pueden comparar alternativas lado a lado."""
        viejo = self.__dict__.get('ventana_horario')
        if viejo is not None:
            try:
                self.nb.forget(viejo)
                viejo.destroy()
            except tk.TclError:
                pass
        # El horario va en una pestaña dentro del programa (antes era una ventana aparte). Para verlo en otra
        # pantalla queda «🗗 Abrir otra ventana».
        w = ttk.Frame(self.nb, style='Pagina.TFrame')
        self.nb.add(w, text='11. Horario')
        self.bind('<Escape>', lambda e: self.quitar_seleccion())
        self.bind('<Control-z>', self._tecla_deshacer)
        self.bind('<Control-Z>', self._tecla_deshacer)
        self.ventana_horario = w
        self.paginas['horario'] = w
        self.estado_h = ttk.Label(w, text='', anchor='w', padding=(12, 3), style='Estado.TLabel')
        self.estado_h.pack(side='bottom', fill='x')
        f = ttk.Frame(w, padding=(6, 4), style='Pagina.TFrame')
        f.pack(fill='both', expand=True)
        uno = ttk.Frame(f)
        uno.pack(fill='x')
        b = ttk.Button(uno, text='☰', width=3, command=self._ver_principal)
        b.pack(side='left')
        self._ayuda_flotante(b, 'Mostrar u ocultar el menú (más espacio para el horario)')
        ttk.Button(uno, text='📝 Blanco', command=self._en_blanco).pack(side='left', padx=(4, 0))
        ttk.Separator(uno, orient='vertical').pack(side='left', fill='y', padx=6)
        ttk.Label(uno, text='Opc.:').pack(side='left')
        self.var_alt = tk.IntVar(value=3)
        ttk.Spinbox(uno, from_=1, to=3, width=3, textvariable=self.var_alt).pack(side='left', padx=3)
        ttk.Label(uno, text='Seg.:').pack(side='left')
        self.var_seg = tk.IntVar(value=60)
        ttk.Spinbox(uno, from_=15, to=3600, increment=15, width=5, textvariable=self.var_seg).pack(side='left', padx=3)
        self.btn_gen = ttk.Button(uno, text='▶ Generar', command=self.generar)
        self.btn_gen.pack(side='left', padx=4)
        ttk.Button(uno, text='Completar', command=self._completar).pack(side='left', padx=2)
        b = ttk.Button(uno, text='↻ No fijado', command=lambda: self._completar(solo_fijadas=True))
        b.pack(side='left', padx=2)
        self._ayuda_flotante(b, 'Regenerar todo lo que no está fijado 🔒')
        self.btn_parar = ttk.Button(uno, text='⏹ Detener', command=self.detener, state='disabled')
        self.btn_parar.pack(side='left', padx=2)
        self.var_vivo = tk.BooleanVar(value=True)
        ttk.Checkbutton(uno, text='En vivo', variable=self.var_vivo).pack(side='left', padx=4)
        ttk.Separator(uno, orient='vertical').pack(side='left', fill='y', padx=6)
        mb = ttk.Menubutton(uno, text='📅 Especiales')
        menu_esp = tk.Menu(mb, tearoff=False)
        menu_esp.add_command(label='Día con docentes ausentes…', command=self._dialogo_ausencias)
        menu_esp.add_command(label='Semana de dirección de grado…', command=self._dialogo_direccion)
        menu_esp.add_separator()
        menu_esp.add_command(label='Crear proyecto de Semana A y Semana B…', command=self._crear_dos_semanas)
        menu_esp.add_separator()
        menu_esp.add_command(label='Partir del horario del año anterior…', command=self._desde_anterior)
        mb['menu'] = menu_esp
        mb.pack(side='left')
        # Fila 2: revisar y editar (los colores van primero para que nunca queden por fuera de la pantalla)
        dos = ttk.Frame(f)
        dos.pack(fill='x', pady=(4, 0))
        tk.Label(dos, text=' no se puede ', bg=ROJO_SEL).pack(side='right', padx=1)
        tk.Label(dos, text=' ocupada: reemplazar ', bg=AMARILLO_SEL).pack(side='right', padx=1)
        tk.Label(dos, text=' libre ', bg=VERDE_SEL).pack(side='right', padx=1)
        self.btn_avisos = ttk.Button(dos, text='⚠ Avisos', command=self._alternar_avisos)
        self.btn_avisos.pack(side='left')
        b = ttk.Button(dos, text='🩺 Faltan horas', command=self.asistente)
        b.pack(side='left', padx=3)
        self._ayuda_flotante(b, '¿Por qué faltan horas? Qué hacer cuando quedan clases sin ubicar')
        ttk.Button(dos, text='↶ Deshacer', command=self.deshacer).pack(side='left', padx=3)
        ttk.Separator(dos, orient='vertical').pack(side='left', fill='y', padx=6)
        self.var_fijar = tk.BooleanVar(value=False)
        ttk.Checkbutton(dos, text='Fijar 🔒 al ubicar', variable=self.var_fijar).pack(side='left')
        self.btn_soltar = ttk.Button(dos, text='🔓 Soltar', command=lambda: self.fijar_marcadas(False))
        self.btn_soltar.pack(side='left', padx=(6, 0))
        ttk.Button(dos, text='🔒 Fijar', command=lambda: self.fijar_marcadas(True)).pack(side='left', padx=2)
        ttk.Button(dos, text='🔓 Soltar todo', command=self.soltar_todo).pack(side='left')
        # Fila 3: guardar, imprimir y vistas
        tres = ttk.Frame(f)
        tres.pack(fill='x', pady=(4, 0))
        self.filas_barra = [uno, dos, tres]
        # Zoom (todas las cuadrículas) · también Ctrl + rueda del mouse sobre una cuadrícula
        ttk.Button(tres, text='🔍+', width=4, command=lambda: self.zoom_todas(0.1)).pack(side='right')
        ttk.Button(tres, text='100%', width=5, command=lambda: self.zoom_todas(None)).pack(side='right', padx=1)
        ttk.Button(tres, text='🔍−', width=4, command=lambda: self.zoom_todas(-0.1)).pack(side='right')
        self.lbl_prog = ttk.Label(tres, text='', style='Ayuda.TLabel')
        self.lbl_prog.pack(side='right')
        self.barra = ttk.Progressbar(tres, length=70, mode='determinate')
        self.barra.pack(side='right', padx=6)
        b = ttk.Button(tres, text='☁ Subir', command=self._subir)
        b.pack(side='left', padx=(0, 3))
        self._ayuda_flotante(b, 'Subir este horario a la plataforma (queda como borrador para revisarlo y publicarlo)')
        mb = ttk.Menubutton(tres, text='💾 Exportar')
        menu_pdf = tk.Menu(mb, tearoff=False)
        menu_pdf.add_command(label='Archivo para la plataforma (.mchr)', command=self._exportar)
        menu_pdf.add_command(label='Excel', command=self._excel)
        menu_pdf.add_separator()
        menu_pdf.add_command(label='PDF: uno por curso y por docente (.zip)', command=self._pdf_zip)
        menu_pdf.add_command(label='PDF: todos juntos', command=self._pdf_todo)
        mb['menu'] = menu_pdf
        mb.pack(side='left', padx=(0, 3))
        mb = ttk.Menubutton(tres, text='🚦 Revisar')
        menu_rev = tk.Menu(mb, tearoff=False)
        menu_rev.add_command(label='✔ Revisión rápida de los datos', command=lambda: self._revision_rapida(False))
        menu_rev.add_command(label='🚦 Semáforo por docente', command=self._semaforo)
        menu_rev.add_command(label='⚖ Comparar dos alternativas…', command=self._comparar)
        menu_rev.add_command(label='🚪 Turnos de portería', command=self._ver_porteria)
        mb['menu'] = menu_rev
        mb.pack(side='left', padx=3)
        for txt, fn, ayuda in (('✏', self._renombrar_alt, 'Cambiarle el nombre a este horario'),
                               ('🗑', self._quitar_alt, 'Quitar este horario de la lista')):
            b = ttk.Button(tres, text=txt, width=3, command=fn)
            b.pack(side='left', padx=1)
            self._ayuda_flotante(b, ayuda)
        ttk.Separator(tres, orient='vertical').pack(side='left', fill='y', padx=6)
        for txt, fn, ayuda in (('➕', self.nueva_pestana, 'Otra pestaña con otro horario o curso'),
                               ('🗗', self.nueva_ventana, 'Abrir otra ventana (para otra pantalla)')):
            b = ttk.Button(tres, text=txt, width=3, command=fn)
            b.pack(side='left', padx=1)
            self._ayuda_flotante(b, ayuda)
        self.cb_mosaico = ttk.Combobox(tres, state='readonly', width=3, values=['2', '4', '6', '9'])
        self.cb_mosaico.current(1)
        self.cb_mosaico.pack(side='left')
        ttk.Button(tres, text='▦ Varias', command=self.mosaico).pack(side='left', padx=(2, 3))
        ttk.Label(f, text='Toque una ficha para ver dónde cabe; arrástrela o toque una casilla vacía. Ctrl + clic: marcar '
                          'varias fichas (para soltarlas o fijarlas juntas). Clic derecho: fijar o quitar. Esc: soltar la '
                          'selección.',
                  style='Ayuda.TLabel').pack(anchor='w', pady=(2, 0))
        self.marco_avisos = ttk.Frame(f)
        self.txt_avisos = tk.Text(self.marco_avisos, wrap='word', height=8, relief='flat', background=GRIS,
                                  font=('Segoe UI', 9))
        self.txt_avisos.pack(fill='both', expand=True)
        self.avisos_visibles = False
        self.nb_vistas = ttk.Notebook(f)
        self.nb_vistas.pack(fill='both', expand=True, pady=(4, 0))
        self.nb_vistas.bind('<<NotebookTabChanged>>', lambda e: self._cambio_pestana())
        self.vistas = []
        self.sel = None
        self._mapa = None
        self.sueltas = set()            # clases que el usuario quiere ubicar de a una hora
        self.ventana_asistente = None   # «¿Por qué faltan horas?»
        self.sug_asistente = []
        self.parar_evt = threading.Event()
        self.alt_vivo = None            # lo que el generador lleva acomodado (solo para mirar)
        self._vivo_pendiente = None
        self._vivo_dibujado = 0.0
        self._historial = []            # para «Deshacer»
        self.marcadas = set()           # fichas marcadas con Ctrl + clic (índices en el horario _marcadas_alt)
        self._marcadas_alt = None
        self.bind('<Control-z>', self._tecla_deshacer)
        self.bind('<Control-Z>', self._tecla_deshacer)
        self.bind_all('<Control-MouseWheel>', self._zoom_rueda)
        self.bind('<Control-plus>', lambda e: self.zoom_todas(0.1))
        self.bind('<Control-equal>', lambda e: self.zoom_todas(0.1))
        self.bind('<Control-minus>', lambda e: self.zoom_todas(-0.1))
        self.bind('<Escape>', lambda e: self.quitar_seleccion())
        self.nueva_pestana()
        self._llenar_alternativas()

    # --- Horarios especiales (sin cambiar el oficial) ----------------------------
    def _ventana_simple(self, titulo):
        v = tk.Toplevel(self._encima())
        v.title(f'{TITULO} · {titulo}')
        v.transient(self._encima())
        v.geometry('980x640')
        cuerpo = tk.Frame(v, bg=CARD, padx=14, pady=10)
        cuerpo.pack(fill='both', expand=True)
        tk.Label(cuerpo, text=titulo, bg=CARD, fg=TINTA, font=('Segoe UI', 12, 'bold')).pack(anchor='w')
        return v, cuerpo

    def _dias_del_horario(self):
        D = self.p.datos
        return sorted({d for j in D.jornadas.values() for d in j['dias']})

    def _dialogo_ausencias(self):
        """Faltan uno o varios docentes: los cursos salen más temprano o entran más tarde, o se cubren."""
        alt = self._alt()
        if not alt:
            messagebox.showinfo(TITULO, 'Primero escoja o genere un horario.', parent=self._encima())
            return
        D = self.p.datos
        v, cuerpo = self._ventana_simple('Día con docentes ausentes')
        tk.Label(cuerpo, text='No cambia el horario oficial: arma el plan de ese día. Primero intenta que los cursos '
                              'afectados salgan más temprano o entren más tarde corriendo sus clases; lo que no se pueda '
                              'correr lo cubre un docente que ese día está en el colegio y tiene menos horas.',
                 bg=CARD, fg='#475569', wraplength=900, justify='left').pack(anchor='w', pady=(2, 6))
        arriba = tk.Frame(cuerpo, bg=CARD)
        arriba.pack(fill='x')
        izq = tk.Frame(arriba, bg=CARD)
        izq.pack(side='left', fill='y')
        tk.Label(izq, text='Día:', bg=CARD).pack(anchor='w')
        dias = self._dias_del_horario()
        cb_dia = ttk.Combobox(izq, state='readonly', width=16, values=[nucleo.DIAS[d] for d in dias])
        cb_dia.current(0)
        cb_dia.pack(anchor='w')
        tk.Label(izq, text='Prioridad:', bg=CARD).pack(anchor='w', pady=(8, 0))
        var_modo = tk.StringVar(value='auto')
        for val, txt in (('auto', 'Lo que mueva menos clases'), ('temprano', 'Que salgan más temprano'),
                         ('tarde', 'Que entren más tarde')):
            ttk.Radiobutton(izq, text=txt, value=val, variable=var_modo).pack(anchor='w')
        var_b, var_p = tk.StringVar(value=str(especiales.UMBRAL_BACHILLERATO)), tk.StringVar(value=str(especiales.UMBRAL_PRIMARIA))
        fb = tk.Frame(izq, bg=CARD)
        fb.pack(anchor='w', pady=(8, 0))
        tk.Label(fb, text='Reemplazan docentes con menos de', bg=CARD).pack(anchor='w')
        f2 = tk.Frame(fb, bg=CARD)
        f2.pack(anchor='w')
        ttk.Spinbox(f2, from_=1, to=40, width=4, textvariable=var_b).pack(side='left')
        tk.Label(f2, text='h (bachillerato) ·', bg=CARD).pack(side='left', padx=3)
        ttk.Spinbox(f2, from_=1, to=40, width=4, textvariable=var_p).pack(side='left')
        tk.Label(f2, text='h (primaria)', bg=CARD).pack(side='left', padx=3)
        der = tk.Frame(arriba, bg=CARD)
        der.pack(side='left', fill='both', expand=True, padx=(16, 0))
        tk.Label(der, text='Docentes que faltan (Ctrl + clic para escoger varios):', bg=CARD).pack(anchor='w')
        con = sorted({a.get('docente') for a in D.asignaciones.values() if a.get('docente')}, key=D.nombre_docente)
        lb = tk.Listbox(der, selectmode='extended', height=8, exportselection=False)
        for did in con:
            lb.insert('end', D.nombre_docente(did))
        lb.pack(fill='x')
        resultado = tk.Text(cuerpo, height=6, wrap='word', relief='flat', background=GRIS, font=('Segoe UI', 9))
        marco, tv = self._tabla(cuerpo, [('curso', 'Curso', 120), ('hora', 'Hora', 70), ('antes', 'Horario oficial', 300),
                                         ('ahora', 'Ese día', 340)], 12)
        estado = {'plan': None}

        def armar():
            sel = [con[k] for k in lb.curselection()]
            if not sel:
                messagebox.showinfo(TITULO, 'Escoja al menos un docente.', parent=v)
                return
            try:
                ub, up = int(var_b.get()), int(var_p.get())
            except ValueError:
                ub, up = especiales.UMBRAL_BACHILLERATO, especiales.UMBRAL_PRIMARIA
            plan = especiales.plan_ausencias(self.p, alt, dias[cb_dia.current()], sel, var_modo.get(), ub, up)
            estado['plan'] = plan
            tv.delete(*tv.get_children())
            for c in plan['cursos']:
                tv.insert('', 'end', values=(c['nombre'], '', c['texto'], ''), tags=('curso',))
                for f in c['filas']:
                    tv.insert('', 'end', values=('', f['hora'], f['antes'], f['ahora']))
            tv.tag_configure('curso', background='#e0e7ff')
            resultado.config(state='normal')
            resultado.delete('1.0', 'end')
            if not plan['cursos']:
                resultado.insert('end', 'Esos docentes no tienen clase ese día.\n')
            resultado.insert('end', f"Reemplazos: {len(plan['reemplazos'])} · Horas sin cubrir: {len(plan['sin_cubrir'])}\n")
            for did, textos in sorted(plan['avisos_docentes'].items(), key=lambda t: D.nombre_docente(t[0])):
                resultado.insert('end', f'• {D.nombre_docente(did)}: ' + ' '.join(textos) + '\n')
            resultado.config(state='disabled')

        def excel():
            plan = estado['plan']
            if not plan:
                return
            ruta = filedialog.asksaveasfilename(parent=v, defaultextension='.xlsx', filetypes=[('Excel', '*.xlsx')],
                                                initialfile=f'Plan {nucleo.DIAS[plan["dia"]]}.xlsx')
            if not ruta:
                return
            from openpyxl import Workbook
            wb = Workbook()
            ws = wb.active
            ws.title = 'Plan del día'
            ws.append(['Curso', 'Hora', 'Horario oficial', 'Ese día'])
            for c in plan['cursos']:
                ws.append([c['nombre'], '', c['texto'], ''])
                for f in c['filas']:
                    ws.append(['', f['hora'], f['antes'], f['ahora']])
            avisos = wb.create_sheet('Avisos a docentes')
            for did, textos in plan['avisos_docentes'].items():
                avisos.append([D.nombre_docente(did), ' '.join(textos)])
            for hoja, anchos in ((ws, (16, 8, 45, 50)), (avisos, (34, 100))):
                for k, w in enumerate(anchos):
                    hoja.column_dimensions[chr(65 + k)].width = w
            wb.save(ruta)
            self.avisar(f'Plan guardado en {ruta}')
        bot = tk.Frame(cuerpo, bg=CARD)
        bot.pack(fill='x', pady=6)
        ttk.Button(bot, text='▶ Armar el plan del día', style='Accent.TButton', command=armar).pack(side='left')
        ttk.Button(bot, text='Excel', command=excel).pack(side='left', padx=6)
        marco.pack(fill='both', expand=True)
        resultado.pack(fill='x', pady=(6, 0))

    def _dialogo_direccion(self):
        """Semana de dirección de grado: una hora del director con su curso, rotando la materia que cede."""
        alt = self._alt()
        if not alt:
            messagebox.showinfo(TITULO, 'Primero escoja o genere un horario.', parent=self._encima())
            return
        D = self.p.datos
        sin = [D.nombre_curso(c) for c in D.jornada_de_curso if not especiales.director(self.p, c)]
        v, cuerpo = self._ventana_simple('Semana de dirección de grado')
        tk.Label(cuerpo, text='Se crea un horario aparte para esa semana: cada director(a) tiene una hora con su curso, que '
                              'le cuenta dentro de sus horas, y esa hora la cede una materia del curso. Cada vez cede la '
                              'materia que menos ha cedido. El horario oficial no cambia.'
                              + (f' Cursos sin director: {", ".join(sin[:8])}' + ('…' if len(sin) > 8 else '') +
                                 ' (se escoge en «Cursos»).' if sin else ''),
                 bg=CARD, fg='#475569', wraplength=900, justify='left').pack(anchor='w', pady=(2, 6))
        var_modo = tk.StringVar(value='generador')
        ttk.Radiobutton(cuerpo, text='Que el generador escoja la hora de cada curso (cuando el director está libre)',
                        value='generador', variable=var_modo).pack(anchor='w')
        fila = tk.Frame(cuerpo, bg=CARD)
        fila.pack(anchor='w')
        ttk.Radiobutton(fila, text='El colegio escoge una hora para todos:', value='colegio',
                        variable=var_modo).pack(side='left')
        dias = self._dias_del_horario()
        cb_dia = ttk.Combobox(fila, state='readonly', width=14, values=[nucleo.DIAS[d] for d in dias])
        cb_dia.current(0)
        cb_dia.pack(side='left', padx=4)
        jid = sorted(D.jornadas)[0]
        horas = [f for f in D.franjas_de(jid) if not f['descanso']]
        cb_hora = ttk.Combobox(fila, state='readonly', width=14, values=[f'{f["inicio"]}-{f["fin"]}' for f in horas])
        cb_hora.current(0)
        cb_hora.pack(side='left')
        marco, tv = self._tabla(cuerpo, [('docente', 'Docente', 300), ('antes', 'Horas en el horario oficial', 190),
                                         ('despues', 'Horas esa semana (con la dirección)', 230)], 14)
        txt = tk.Text(cuerpo, height=5, wrap='word', relief='flat', background=GRIS, font=('Segoe UI', 9))

        def crear():
            modo = var_modo.get()
            nuevo, avisos, resumen = especiales.semana_direccion(
                self.p, alt, modo, dias[cb_dia.current()] if modo == 'colegio' else None,
                horas[cb_hora.current()]['id'] if modo == 'colegio' else None)
            self.p.alternativas.insert(0, nuevo)
            self._llenar_alternativas(0)
            tv.delete(*tv.get_children())
            for did, a, b in resumen:
                tv.insert('', 'end', values=(D.nombre_docente(did), a, b))
            txt.config(state='normal')
            txt.delete('1.0', 'end')
            txt.insert('end', f'Se creó «{nuevo["nombre"]}» con {len(nuevo["direccion"])} horas de dirección de grado.\n')
            for x in nuevo['direccion']:
                txt.insert('end', f'• {D.nombre_curso(x["curso"])}: {nucleo.DIAS[x["dia"]]} {D.franjas[x["franja"]]["inicio"]} '
                                  f'con {D.nombre_docente(x["docente"])} (cede {D.nombre_materia(x["cede"])})\n')
            for a in avisos:
                txt.insert('end', f'⚠ {a}\n')
            txt.config(state='disabled')
        ttk.Button(cuerpo, text='▶ Crear el horario de esa semana', style='Accent.TButton', command=crear).pack(
            anchor='w', pady=8)
        marco.pack(fill='both', expand=True)
        txt.pack(fill='x', pady=(6, 0))

    def _crear_dos_semanas(self):
        if not self.p:
            return
        if (self.p.cond.get('semanas_ab') or {}).get('activa'):
            messagebox.showinfo(TITULO, 'Este proyecto ya es de Semana A y Semana B.', parent=self._encima())
            return
        if not messagebox.askyesno(TITULO, 'Se crea un proyecto APARTE con dos semanas (A y B): un ciclo de 10 días en '
                                           'el que las horas de cada clase se reparten parejo entre las dos semanas. El '
                                           'proyecto actual no cambia.\n\nEn la plataforma, la jornada debe estar por '
                                           'días de ciclo (10 días). ¿Seguir?', parent=self._encima()):
            return
        ruta = filedialog.asksaveasfilename(title='Guardar el proyecto de dos semanas', defaultextension='.mchp',
                                            filetypes=[('Proyecto de horario', '*.mchp')],
                                            initialfile='horario semanas A y B.mchp', parent=self._encima())
        if not ruta:
            return
        nuevo = especiales.dos_semanas(self.p, self._alt())
        nuevo.guardar(ruta)
        self.cargar(nuevo)
        self.avisar('Proyecto de Semana A y Semana B listo. Genere el horario: las horas se reparten entre las dos semanas.')

    def _alternar_avisos(self):
        if self.avisos_visibles:
            self.marco_avisos.pack_forget()
        else:
            self.marco_avisos.pack(fill='x', before=self.nb_vistas, pady=(4, 0))
        self.avisos_visibles = not self.avisos_visibles

    def _cambio_pestana(self):
        self._avisos(self._alt())
        self._pintar_seleccion()

    def _en_blanco(self):
        if self._esperar():
            return
        self.p.en_blanco()
        self._llenar_alternativas()
        self.avisar('Horario en blanco: arrastre las fichas de la izquierda a la cuadrícula.')

    def generar(self):
        if self._esperar():
            return
        if not self._revision_rapida(True):
            return
        self._preguntar_descanso()
        if self._preguntar_viajan():
            return
        base = self._alt()
        fijadas = sum(1 for s in (base or {}).get('sesiones', []) if s.get('fijada'))
        if fijadas and not messagebox.askyesno(TITULO, f'Se van a respetar las {fijadas} fichas fijadas (🔒) del '
                                                        f'horario «{base["nombre"]}». ¿Seguir?'):
            base = None
        n, seg = max(1, min(3, int(self.var_alt.get()))), max(5, int(self.var_seg.get()))   # se leen aquí, no en el hilo
        idx = self.p.alternativas.index(base) if (fijadas and base in self.p.alternativas) else None
        self._lanzar('generar', {'n': n, 'seg': seg, 'base': idx})

    # --- Revisión rápida, semáforo y comparar ---------------------------------------------------------------------
    def _revision_rapida(self, antes_de_generar=True):
        """Lista lo que conviene corregir. Antes de generar: si hay errores, deja escoger entre corregir o seguir.
        Devuelve True si se puede seguir."""
        lista = self.p.revision_rapida()
        errores = [t for n, t in lista if n == 'error']
        avisos = [t for n, t in lista if n != 'error']
        if antes_de_generar and not errores:
            return True
        v = tk.Toplevel(self)
        v.title(f'{TITULO} · Revisión rápida')
        v.transient(self)
        v.grab_set()
        c = ttk.Frame(v, padding=12)
        c.pack(fill='both', expand=True)
        if not lista:
            ttk.Label(c, text='✔ Todo en orden: no se encontró nada que corregir.', font=('Segoe UI', 11, 'bold'),
                      foreground='#15803d').pack(anchor='w')
        else:
            ttk.Label(c, text=f'🔴 {len(errores)} para corregir  ·  🟡 {len(avisos)} para revisar',
                      font=('Segoe UI', 11, 'bold')).pack(anchor='w')
        txt = tk.Text(c, width=96, height=min(22, 4 + len(lista)), wrap='word', font=('Segoe UI', 9))
        txt.tag_configure('error', foreground='#b91c1c')
        txt.tag_configure('aviso', foreground='#92400e')
        for t in errores:
            txt.insert('end', '🔴 ' + t + '\n', 'error')
        for t in avisos:
            txt.insert('end', '🟡 ' + t + '\n', 'aviso')
        txt.configure(state='disabled')
        if lista:
            txt.pack(fill='both', expand=True, pady=6)
        r = {'seguir': False}
        bot = ttk.Frame(c)
        bot.pack(fill='x')
        if antes_de_generar:
            ttk.Label(bot, text='Con lo rojo pueden quedar clases sin ubicar.', style='Ayuda.TLabel').pack(side='left')

            def seguir():
                r['seguir'] = True
                v.destroy()
            ttk.Button(bot, text='Generar de todas formas', command=seguir).pack(side='right')
            ttk.Button(bot, text='Corregir primero', command=v.destroy).pack(side='right', padx=6)
        else:
            ttk.Button(bot, text='Cerrar', command=v.destroy).pack(side='right')
        if getattr(self, 'en_prueba', False):          # pruebas automáticas: como si tocara «Generar de todas formas»
            r['seguir'] = antes_de_generar
            v.after(50, v.destroy)
        self.wait_window(v)
        return r['seguir']

    COLORES_SEMAFORO = {'verde': '#dcfce7', 'amarillo': '#fef9c3', 'rojo': '#fee2e2'}

    def _semaforo(self):
        alt = self._alt()
        if not alt or alt.get('sesiones') is None:
            return messagebox.showinfo(TITULO, 'Escoja un horario de la lista.', parent=self)
        D = self.p.datos
        cal = self.p.calidad_docentes(alt)
        v = tk.Toplevel(self)
        v.title(f'{TITULO} · Semáforo por docente · {alt.get("nombre", "")}')
        v.transient(self)
        c = ttk.Frame(v, padding=10)
        c.pack(fill='both', expand=True)
        n = {k: sum(x['color'] == k for x in cal) for k in ('rojo', 'amarillo', 'verde')}
        ttk.Label(c, text=f'🔴 {n["rojo"]}   🟡 {n["amarillo"]}   🟢 {n["verde"]}   ·   Doble clic: ver su horario',
                  font=('Segoe UI', 11, 'bold')).pack(anchor='w')
        marco, tv = self._tabla(c, [('doc', 'Docente', 220), ('huecos', 'Horas sueltas', 90), ('sueltos', 'Días de 1 clase', 100),
                                    ('mejor', '«Mejor no»', 80), ('dif', 'Últimas horas', 90), ('racha', 'Máx. seguidas', 95),
                                    ('motivos', 'Qué mejorar', 420)], 18)
        marco.pack(fill='both', expand=True, pady=6)
        icono = {'rojo': '🔴', 'amarillo': '🟡', 'verde': '🟢'}
        for k, col in self.COLORES_SEMAFORO.items():
            tv.tag_configure(k, background=col)
        for x in cal:
            tv.insert('', 'end', iid=str(x['docente']), tags=(x['color'],),
                      values=(f'{icono[x["color"]]} {D.nombre_docente(x["docente"])}', x['huecos'], x['sueltos'],
                              x['mejor_no'], x['dificiles'], x['racha'], '; '.join(x['motivos']) or 'Bien'))

        def ver(_e=None):
            sel = tv.focus()
            if sel:
                self._ir_a('docente', int(sel))
        tv.bind('<Double-1>', ver)
        ttk.Label(c, text='Rojo: varias cosas para mejorar · Amarillo: algo para revisar · Verde: bien. Las horas sueltas '
                          'y los días de una sola clase son lo que más pesa.', style='Ayuda.TLabel').pack(anchor='w')
        ttk.Button(c, text='Cerrar', command=v.destroy).pack(anchor='e', pady=(6, 0))

    def _comparar(self):
        alts = [a for a in self.p.alternativas if a.get('sesiones') is not None]
        if len(alts) < 2:
            return messagebox.showinfo(TITULO, 'Hacen falta al menos dos horarios en la lista para comparar.', parent=self)
        nombres = [a.get('nombre', f'Horario {k + 1}') for k, a in enumerate(alts)]
        v = tk.Toplevel(self)
        v.title(f'{TITULO} · Comparar alternativas')
        v.transient(self)
        c = ttk.Frame(v, padding=10)
        c.pack(fill='both', expand=True)
        fila = ttk.Frame(c)
        fila.pack(fill='x')
        cb_a = ttk.Combobox(fila, values=nombres, state='readonly', width=34)
        cb_b = ttk.Combobox(fila, values=nombres, state='readonly', width=34)
        cb_a.current(0)
        cb_b.current(1)
        ttk.Label(fila, text='A:').pack(side='left')
        cb_a.pack(side='left', padx=4)
        ttk.Label(fila, text='  B:').pack(side='left')
        cb_b.pack(side='left', padx=4)
        marco, tv = self._tabla(c, [('que', '', 300), ('a', 'A', 90), ('b', 'B', 90), ('mejor', 'Mejor', 90)], 10)
        marco.pack(fill='both', expand=True, pady=6)
        tv.tag_configure('a', background='#dbeafe')
        tv.tag_configure('b', background='#fce7f3')
        lbl = ttk.Label(c, text='', wraplength=620, justify='left')
        lbl.pack(anchor='w')

        def llenar(_e=None):
            a, b = alts[cb_a.current()], alts[cb_b.current()]
            filas, cambian = self.p.comparar(a, b)
            tv.delete(*tv.get_children())
            gana = {'a': 0, 'b': 0}
            for texto, va, vb, mejor in filas:
                if mejor in gana:
                    gana[mejor] += 1
                tv.insert('', 'end', values=(texto, va, vb, {'a': 'A', 'b': 'B', '=': 'Igual'}[mejor]), tags=(mejor,))
            if a is b:
                veredicto = 'Escogió el mismo horario dos veces.'
            elif gana['a'] == gana['b']:
                veredicto = 'Empatan: mire cuál le gusta más en la cuadrícula.'
            else:
                k = 'a' if gana['a'] > gana['b'] else 'b'
                veredicto = f'Gana {k.upper()} en {gana[k]} de {len(filas)} puntos.'
            lbl.configure(text=f'{veredicto}  ·  {len(cambian)} docente(s) tienen distinto horario entre las dos'
                               + (': ' + ', '.join(self.p.datos.nombre_docente(d) for d in cambian[:12])
                                  + ('…' if len(cambian) > 12 else '') if cambian else '.'))
        cb_a.bind('<<ComboboxSelected>>', llenar)
        cb_b.bind('<<ComboboxSelected>>', llenar)
        llenar()

        def lado_a_lado():
            nuevas = self.mosaico(2)
            for k, vista in enumerate(nuevas):
                vista.poner_alternativas(self.nombres_alternativas(),
                                         elegir=self.p.alternativas.index(alts[(cb_a, cb_b)[k].current()]))
                if vista.quien_l:                      # las dos con el mismo curso, para comparar
                    vista.cb_quien.current(0)
                    vista.dibujar()
            v.destroy()
        bot = ttk.Frame(c)
        bot.pack(fill='x', pady=(6, 0))
        ttk.Button(bot, text='▦ Verlas lado a lado', command=lado_a_lado).pack(side='left')
        ttk.Button(bot, text='Cerrar', command=v.destroy).pack(side='right')

    # --- Partir del año anterior y subir a la plataforma -----------------------------------------------------------
    def _desde_anterior(self):
        if self._esperar():
            return
        ruta = filedialog.askopenfilename(title='Proyecto del año anterior',
                                          filetypes=[('Proyecto de horario', '*.mchp'), ('Todos', '*.*')])
        if not ruta:
            return
        try:
            viejo = Proyecto.abrir(ruta)
            alt, puestas, no = self.p.desde_anterior(viejo)
        except (nucleo.ArchivoInvalido, OSError, KeyError, ValueError) as e:
            return messagebox.showerror(TITULO, f'No se pudo usar ese proyecto: {e}')
        self._llenar_alternativas()
        msg = (f'Quedaron {puestas} clases en la misma hora del año anterior (sin fijar). '
               f'{len(no)} no se pudieron poner.\n\nAhora use «Completar» para ubicar lo que falta.')
        if no:
            msg += '\n\nAlgunas que no se pusieron:\n' + '\n'.join('• ' + x for x in no[:8])
        messagebox.showinfo(TITULO, msg)

    def _subir(self):
        if self._esperar():
            return
        alt = self._alt()
        if not alt or alt.get('sesiones') is None:
            return messagebox.showwarning(TITULO, 'Escoja un horario de la lista.')
        subir = self.p.datos.crudo.get('subir') or {}
        if not subir.get('url') or not subir.get('token'):
            return messagebox.showinfo(TITULO, 'Estos datos se descargaron antes de que existiera el botón «Subir». '
                                               'Descárguelos otra vez desde la plataforma (Horarios → Datos para el '
                                               'generador) y use «Actualizar datos»; las reglas se conservan.')
        if alt.get('choques'):
            return messagebox.showwarning(TITULO, 'Este horario tiene choques: corríjalos antes de subirlo.')
        if alt.get('horas_sin_ubicar') and not messagebox.askyesno(
                TITULO, f"Quedan {alt['horas_sin_ubicar']} horas sin ubicar. ¿Subirlo de todas formas?"):
            return
        if not messagebox.askyesno(TITULO, f'¿Subir «{alt.get("nombre", "Horario")}» a la plataforma?\n\n'
                                           'Llega como borrador: allá lo revisa y lo publica.'):
            return
        import json
        import tempfile
        import urllib.error
        import urllib.request
        import webbrowser
        with tempfile.TemporaryDirectory() as tmp:
            ruta = os.path.join(tmp, 'horario.mchr')
            self.p.exportar_resultado(alt, ruta)
            with open(ruta, 'rb') as fh:
                cuerpo = fh.read()
        pet = urllib.request.Request(subir['url'], data=cuerpo, method='POST',
                                     headers={'Authorization': 'Token ' + subir['token'],
                                              'Content-Type': 'application/json',
                                              'User-Agent': f'GeneradorHorarios/{VERSION}'})
        self.config(cursor='watch')
        self.update_idletasks()
        try:
            with urllib.request.urlopen(pet, timeout=60) as r:
                resp = json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            try:
                resp = json.loads(e.read().decode('utf-8'))
            except Exception:                  # noqa: BLE001
                resp = {'ok': False, 'error': f'La plataforma respondió {e.code}.'}
        except (urllib.error.URLError, OSError, ValueError) as e:
            resp = {'ok': False, 'error': f'No hubo conexión con la plataforma ({e}). Puede guardar el .mchr y '
                                          'subirlo a mano.'}
        finally:
            self.config(cursor='')
        if not resp.get('ok'):
            return messagebox.showerror(TITULO, resp.get('error') or 'No se pudo subir.')
        txt = 'Listo: el horario quedó en la plataforma como borrador.'
        if resp.get('choques'):
            txt += f'\n\nAllá se encontraron {resp["choques"]} choque(s): revíselos antes de publicar.'
        if resp.get('avisos'):
            txt += '\n\n' + '\n'.join('• ' + a for a in resp['avisos'][:5])
        self.avisar('☁ Horario subido a la plataforma.')
        if resp.get('url') and messagebox.askyesno(TITULO, txt + '\n\n¿Abrirlo en el navegador?'):
            webbrowser.open(resp['url'])

    def _preguntar_viajan(self):
        """La primera vez que se genera con días largos, pregunta por los docentes que viven fuera.
        Devuelve True si el usuario quiere marcarlos antes de generar."""
        c = self.p.cond
        hay_largos = (c.get('compensar') or {}).get('activa') or any(
            nucleo.horas_extra(c, a['id'], self.p.datos.ih(a['id'], c)) for a in self.p.datos.asignaciones.values())
        if c.get('preguntado_viajan') or not hay_largos:
            return False
        c['preguntado_viajan'] = True
        if any(r.get('viaja') for r in c.get('docentes', {}).values()):
            return False
        if messagebox.askyesno(TITULO, '¿Hay docentes que NO viven en el municipio?\n\nSi les tocan días largos, el '
                                       'generador busca que la compensación les quede entrando tarde el lunes o '
                                       'saliendo temprano el viernes.\n\n«Sí»: lo llevo a «4. Profesores» para '
                                       'marcarlos (casilla 🚌).\n«No»: generar así.'):
            self.ir('profesores')
            self.avisar('Escoja cada docente que viaja y marque «🚌 No vive en el municipio». Luego genere de nuevo.')
            return True
        return False

    def _preguntar_descanso(self):
        """Si hay bloques y no se ha dicho, pregunta si un bloque puede quedar partido por el descanso."""
        c = self.p.cond
        if c.get('bloque_descanso') is not None or not self.p.hay_bloques():
            return
        r = messagebox.askyesno(TITULO, 'Hay clases en bloques (2 horas seguidas).\n\n'
                                        '¿Un bloque puede quedar partido por el descanso? Por ejemplo, una hora antes '
                                        'del descanso y la otra justo después.\n\n'
                                        '«Sí»: se permite (más fácil de ubicar).\n«No»: las dos horas siempre seguidas.\n\n'
                                        'Lo puede cambiar después en Reglas.')
        c['bloque_descanso'] = bool(r)
        if hasattr(self, 'cb_bd'):
            self.cb_bd.current(1 if r else 2)

    def _completar(self, solo_fijadas=False):
        if self._esperar():
            return
        alt = self._alt()
        if not alt:
            return messagebox.showinfo(TITULO, 'Escoja un horario de la lista.')
        self._preguntar_descanso()
        seg = max(5, int(self.var_seg.get()))
        self._lanzar('completar', {'alt': self.p.alternativas.index(alt), 'seg': seg, 'solo_fijadas': solo_fijadas})

    def _esperar(self):
        """True (y avisa) si está generando: mientras tanto el horario solo se mira."""
        if self.generando:
            self.avisar('Espere a que termine de generar, o use ⏹ Detener.', error=True)
            return True
        return False

    def detener(self):
        if self.generando:
            self.parar_evt.set()
            self.lbl_prog.configure(text='Deteniendo… se queda con lo mejor que lleve')

    # El cálculo corre en otro proceso (multiprocessing): antes iba en un hilo del mismo programa y, como Python
    # le da casi todo el tiempo a ese hilo, la ventana se veía congelada. Si el sistema no deja abrir procesos,
    # se usa el hilo de antes.
    USAR_PROCESO = True

    def _lanzar(self, tarea, args):
        self.generando = True
        self.alt_vivo = None
        self._vivo_pendiente = None
        self._t_inicio = time.monotonic()
        self.btn_gen.configure(state='disabled')
        self.btn_parar.configure(state='normal')
        self.quitar_seleccion(redibujar=False)
        args = dict(args, vivo=bool(self.var_vivo.get()))
        self.proceso = None
        self._muerto = 0
        if self.USAR_PROCESO:
            try:
                ctx = multiprocessing.get_context('spawn')
                self.cola = ctx.Queue()
                self.parar_evt = ctx.Event()
                self.proceso = ctx.Process(target=trabajo_en_proceso, daemon=True,
                                           args=(self.p.datos.crudo, self.p.cond, self.p.alternativas, tarea, args,
                                                 self.cola, self.parar_evt))
                self.proceso.start()
            except Exception:                              # noqa: BLE001
                self.proceso = None
        if self.proceso is None:
            self.cola = queue.Queue()
            self.parar_evt = threading.Event()
            threading.Thread(target=trabajo_en_proceso, daemon=True,
                             args=(self.p.datos.crudo, copy.deepcopy(self.p.cond), copy.deepcopy(self.p.alternativas),
                                   tarea, args, self.cola, self.parar_evt)).start()
        self.lbl_prog.configure(text='Preparando…')
        self.after(150, self._revisar_cola)

    def _revisar_cola(self):
        try:
            for _ in range(200):
                tipo, pct, txt = self.cola.get_nowait()
                if tipo == 'listo' and pct is not None:
                    self.p.alternativas = pct              # lo que calculó el otro proceso
                if tipo == 'avance':
                    self.barra['value'] = pct
                    seg = int(time.monotonic() - getattr(self, '_t_inicio', time.monotonic()))
                    self.lbl_prog.configure(text=f'{txt} ({seg} s)')
                elif tipo == 'vivo':
                    self._vivo_pendiente = (pct, txt)
                else:
                    self.generando = False
                    self.alt_vivo = None
                    self._vivo_pendiente = None
                    self.btn_gen.configure(state='normal')
                    self.btn_parar.configure(state='disabled')
                    if tipo == 'listo':
                        self.barra['value'] = 100
                        detenido = self.p.alternativas and self.p.alternativas[0].get('detenido')
                        usados = self.p.alternativas[0].get('segundos_usados') if self.p.alternativas else None
                        self.lbl_prog.configure(text=('Detenido' if detenido else 'Listo') +
                                                (f' en {usados:g} s' if usados else ''))
                        self._llenar_alternativas()
                        alt = self._alt()
                        if detenido:
                            self.avisar('⏹ Detenido: quedó lo mejor que llevaba. Puede completar lo que falta después.')
                        if alt and (alt.get('horas_sin_ubicar') or alt.get('choques')) and not self.avisos_visibles:
                            self._alternar_avisos()
                        if alt and alt.get('horas_sin_ubicar'):
                            self.avisar(f'Listo, pero quedaron {alt["horas_sin_ubicar"]} horas sin ubicar. '
                                        'Mire las sugerencias.', error=True)
                            self.asistente(alt)
                        else:
                            self.avisar('Listo. Revise el horario; puede seguir ajustándolo con las fichas.')
                    else:
                        self._ver()
                        messagebox.showerror(TITULO, f'No se pudo generar: {txt}')
                    return
        except queue.Empty:
            pass
        pr = self.__dict__.get('proceso')
        muerto = pr is not None and not pr.is_alive() and self.generando
        self._muerto = (self.__dict__.get('_muerto', 0) + 1) if muerto else 0
        if self._muerto > 10:                              # terminó sin avisar (se cerró de golpe)
            self.generando = False
            self.btn_gen.configure(state='normal')
            self.btn_parar.configure(state='disabled')
            self.lbl_prog.configure(text='')
            return messagebox.showerror(TITULO, 'El cálculo se interrumpió. Intente de nuevo con menos segundos.')
        self._mostrar_vivo()
        self.after(150, self._revisar_cola)

    def _mostrar_vivo(self, ya=False):
        """Dibuja lo que el generador lleva acomodado (cada segundo y medio, para no trabar la ventana)."""
        if not self._vivo_pendiente or not self.generando:
            return
        if not ya and time.monotonic() - self._vivo_dibujado < 1.5:
            return
        ses, nombre = self._vivo_pendiente
        self._vivo_pendiente = None
        self._vivo_dibujado = time.monotonic()
        self.alt_vivo = self.p.en_vivo(ses, nombre)
        total = self.p.horas_totales()
        hechas = total - self.alt_vivo['horas_sin_ubicar']
        self.avisar(f'⏳ {nombre}: {hechas} de {total} horas acomodadas. Mientras genera, el horario solo se mira.')
        for v in list(self.vistas):
            v.dibujar()

    # --- Deshacer ------------------------------------------------------------------
    def _paso(self, alt):
        """Guarda cómo estaba el horario antes de un cambio a mano."""
        if alt and not alt.get('vivo'):
            self._historial.append((alt, copy.deepcopy(alt['sesiones'])))
            del self._historial[:-40]
        self.marcadas = set()           # los índices cambian con el cambio
        self._marcadas_alt = None

    def _tecla_deshacer(self, e):
        if e.widget.winfo_class() in ('Entry', 'TEntry', 'TSpinbox', 'Spinbox', 'Text', 'TCombobox'):
            return None                 # en una casilla de texto, Ctrl+Z es de la casilla
        self.deshacer()
        return 'break'

    # --- Marcar varias fichas (Ctrl + clic) y soltarlas o fijarlas juntas -----------------
    def marcar(self, datos):
        self._arr = None
        v = self._vista_de(datos)
        alt = v.alt()
        if not alt or alt.get('vivo'):
            return 'break'
        if alt is not self._marcadas_alt:
            self.marcadas, self._marcadas_alt = set(), alt
        i = datos['i']
        self.marcadas.symmetric_difference_update({i})
        self.btn_soltar.configure(text=f'🔓 Soltar ({len(self.marcadas)})' if self.marcadas else '🔓 Soltar')
        self.avisar(f'{len(self.marcadas)} ficha(s) marcada(s). Use «🔓 Soltar» o «🔒 Fijar».')
        for vv in self.vistas:
            if vv.alt() is alt:
                vv.dibujar()
        return 'break'

    def fijar_marcadas(self, fijar):
        if self._esperar():
            return
        alt = self._marcadas_alt
        if not alt or not self.marcadas or alt not in self.p.alternativas:
            return self.avisar('Primero marque fichas con Ctrl + clic.', error=True)
        marcadas = set(self.marcadas)
        self._paso(alt)
        n = self.p.fijar_varias(alt, marcadas, fijar)
        self.btn_soltar.configure(text='🔓 Soltar')
        self._ver()
        self.avisar(f'{n} ficha(s) {"fijada(s) 🔒" if fijar else "soltada(s) 🔓: el generador ya las puede mover"}.')

    def soltar_todo(self):
        if self._esperar():
            return
        alt = self._alt()
        if not alt:
            return
        n = sum(1 for s in alt['sesiones'] if s.get('fijada'))
        if not n:
            return self.avisar('Este horario no tiene fichas fijadas.')
        if not messagebox.askyesno(TITULO, f'¿Soltar las {n} fichas fijadas 🔒 de «{alt.get("nombre", "Horario")}»? '
                                           'Siguen en su lugar, pero el generador ya las puede mover.'):
            return
        self._paso(alt)
        self.p.fijar_varias(alt, None, False)
        self._ver()
        self.avisar(f'{n} ficha(s) soltada(s) 🔓.')

    # --- PDF ---------------------------------------------------------------------
    def _pdf_zip(self):
        if self._esperar():
            return
        alt = self._alt()
        if not alt:
            return messagebox.showinfo(TITULO, 'Escoja un horario.')
        nombre = impresion.nombre_archivo(f'Horarios {alt.get("nombre", "")}')
        ruta = filedialog.asksaveasfilename(title='PDF de cada curso y cada docente', defaultextension='.zip',
                                            filetypes=[('Archivo zip', '*.zip')], initialfile=f'{nombre}.zip')
        if not ruta:
            return
        try:
            n = impresion.zip_individuales(self.p, alt, ruta)
            self.avisar(f'Listo: {n} PDF en el zip (carpetas Cursos y Docentes).')
        except Exception as e:
            messagebox.showerror(TITULO, f'No se pudieron hacer los PDF: {e}')

    def _pdf_todo(self):
        if self._esperar():
            return
        alt = self._alt()
        if not alt:
            return messagebox.showinfo(TITULO, 'Escoja un horario.')
        carpeta = filedialog.askdirectory(title='Carpeta donde guardar los dos PDF (cursos y docentes)')
        if not carpeta:
            return
        base = impresion.nombre_archivo(alt.get('nombre', 'Horario'))
        rc = os.path.join(carpeta, f'Horarios de cursos - {base}.pdf')
        rd = os.path.join(carpeta, f'Horarios de docentes - {base}.pdf')
        try:
            nc, nd = impresion.todo_junto(self.p, alt, rc, rd)
            self.avisar(f'Listo: «{os.path.basename(rc)}» ({nc} cursos) y «{os.path.basename(rd)}» ({nd} docentes).')
        except Exception as e:
            messagebox.showerror(TITULO, f'No se pudieron hacer los PDF: {e}')

    def deshacer(self):
        if self._esperar():
            return
        while self._historial:
            alt, ses = self._historial.pop()
            if alt not in self.p.alternativas or ses == alt['sesiones']:
                continue
            alt['sesiones'] = ses
            self.p.revisar(alt)
            self.quitar_seleccion(redibujar=False)
            self._actualizar_fila()
            self._ver()
            return self.avisar('↶ Se deshizo el último cambio.')
        self.avisar('No hay nada que deshacer.')

    # --- Zoom y varias cuadrículas en una ventana ----------------------------------
    def zoom_todas(self, delta):
        for v in self.vistas:
            v.cambiar_zoom(delta)

    def _zoom_rueda(self, e):
        try:
            w = self.winfo_containing(e.x_root, e.y_root)
        except (tk.TclError, KeyError):
            w = None
        while w is not None and getattr(w, 'vista_duena', None) is None:
            w = getattr(w, 'master', None)
        v = getattr(w, 'vista_duena', None) if w is not None else None
        (v or self.vista_actual()).cambiar_zoom(0.1 if e.delta > 0 else -0.1)
        return 'break'

    def mosaico(self, n=None):
        """Una ventana con 2, 4, 6 o 9 cuadrículas (cada una escoge horario, curso o docente)."""
        try:
            n = int(n or self.cb_mosaico.get() or 4)
        except ValueError:
            n = 4
        filas, cols = {2: (1, 2), 4: (2, 2), 6: (2, 3), 9: (3, 3)}.get(n, (2, 2))
        w = tk.Toplevel(self)
        w.title(f'{TITULO} · {n} horarios')
        w.geometry('1300x850')
        try:
            w.state('zoomed')
        except tk.TclError:
            pass
        for r in range(filas):
            w.rowconfigure(r, weight=1, uniform='fila')
        for c in range(cols):
            w.columnconfigure(c, weight=1, uniform='col')
        idx = self.vista_actual().indice() if self.vistas else 0
        nuevas = []
        for k in range(filas * cols):
            marco = ttk.Frame(w, padding=3, relief='groove')
            marco.grid(row=k // cols, column=k % cols, sticky='nsew', padx=2, pady=2)
            v = Vista(self, marco, compacta=True)
            v.ventana = w
            v.zoom = {2: 0.9, 4: 0.8, 6: 0.7, 9: 0.6}.get(n, 0.8)
            v.idx = idx
            self.vistas.append(v)
            nuevas.append(v)
            v.poner_alternativas(self.nombres_alternativas(), None, redibujar=False)
            v.opciones()
            if v.quien_l:
                v.cb_quien.current(min(k, len(v.quien_l) - 1))     # cada una con el curso siguiente
                v.dibujar()

        def cerrar():
            for v in nuevas:
                if v in self.vistas:
                    self.vistas.remove(v)
            w.destroy()
        w.protocol('WM_DELETE_WINDOW', cerrar)
        w.bind('<Escape>', lambda e: self.quitar_seleccion())
        w.cerrar = cerrar
        return nuevas

    # --- Asistente: cuando quedan horas sin ubicar --------------------------------
    def asistente(self, alt=None):
        """Ventana con lo que faltó y qué hacer: más tiempo, aflojar condiciones o consejos."""
        if self._esperar():
            return None
        alt = alt or self._alt()
        if not alt:
            return messagebox.showinfo(TITULO, 'Escoja un horario de la lista.')
        faltan = self.p.sin_ubicar_texto(alt)
        if not faltan:
            return messagebox.showinfo(TITULO, 'En este horario no faltan horas por ubicar. 👍')
        viejo = self.ventana_asistente
        if viejo is not None:
            try:
                viejo.destroy()
            except tk.TclError:
                pass
        w = tk.Toplevel(self)
        self.ventana_asistente = w
        w.title('¿Por qué faltan horas?')
        w.transient(self._encima())
        try:
            alto = max(400, min(900, w.winfo_screenheight() - 120))
        except (tk.TclError, TypeError):
            alto = 700
        w.geometry(f'840x{alto}')
        # Todo va dentro de un área con barra para bajar (la ventana no se sale de la pantalla)
        lienzo = tk.Canvas(w, highlightthickness=0)
        sb = ttk.Scrollbar(w, orient='vertical', command=lienzo.yview)
        lienzo.configure(yscrollcommand=sb.set)
        sb.pack(side='right', fill='y')
        lienzo.pack(side='left', fill='both', expand=True)
        cuerpo = ttk.Frame(lienzo, padding=12)
        ventana = lienzo.create_window((0, 0), window=cuerpo, anchor='nw')
        cuerpo.bind('<Configure>', lambda e: lienzo.configure(scrollregion=lienzo.bbox('all')))
        lienzo.bind('<Configure>', lambda e: lienzo.itemconfigure(ventana, width=e.width))

        def rueda(e):
            lienzo.yview_scroll(-1 if e.delta > 0 else 1, 'units')
        w.bind('<MouseWheel>', rueda)
        ttk.Label(cuerpo, text=f'Quedaron {alt["horas_sin_ubicar"]} horas sin ubicar en «{alt.get("nombre", "Horario")}»',
                  font=('Segoe UI', 11, 'bold')).pack(anchor='w')
        ttk.Label(cuerpo, text='\n'.join('• ' + t for t in faltan[:8]) + (f'\n… y {len(faltan) - 8} más' if len(faltan) > 8 else ''),
                  style='Ayuda.TLabel').pack(anchor='w', pady=(2, 6))
        dificiles = self.p.texto_dificiles(alt)[:5]
        if dificiles:
            ttk.Label(cuerpo, text='Lo que más le costó ubicar: ' + '; '.join(dificiles), wraplength=640,
                      style='Ayuda.TLabel').pack(anchor='w', pady=(0, 6))
        seg = max(5, int(self.var_seg.get() or 60))
        mas = min(600, max(120, seg * 2))
        t1 = ttk.LabelFrame(cuerpo, text='1. Intentar con más tiempo', padding=8)
        t1.pack(fill='x', pady=4)
        ttk.Label(t1, text=f'Ahora usa {seg} segundos. Con más tiempo el generador prueba más combinaciones.',
                  wraplength=640).pack(anchor='w')
        fila = ttk.Frame(t1)
        fila.pack(anchor='w', pady=(4, 0))
        ttk.Button(fila, text=f'⏱ Completar lo que falta ({mas} s)',
                   command=lambda: self._asistente_tiempo(mas, completar=True)).pack(side='left')
        ttk.Button(fila, text=f'⏱ Generar de nuevo ({mas} s)',
                   command=lambda: self._asistente_tiempo(mas, completar=False)).pack(side='left', padx=6)
        sug = self.p.sugerencias(alt)
        self.sug_asistente = []
        t2 = ttk.LabelFrame(cuerpo, text='2. Cambiar condiciones (marque las que acepta)', padding=8)
        t2.pack(fill='x', pady=4)
        if sug:
            for k, s_ in enumerate(sug[:14]):
                var = tk.BooleanVar(value=k < 3)
                ttk.Checkbutton(t2, text=s_['texto'], variable=var).pack(anchor='w')
                self.sug_asistente.append((s_, var))
            if len(sug) > 14:
                ttk.Label(t2, text=f'(hay {len(sug) - 14} sugerencias más; aplique estas y vuelva a revisar)',
                          style='Ayuda.TLabel').pack(anchor='w')
            fila = ttk.Frame(t2)
            fila.pack(anchor='w', pady=(6, 0))
            ttk.Button(fila, text='Aplicar las marcadas y completar lo que falta',
                       command=lambda: self._asistente_aplicar(completar=True)).pack(side='left')
            ttk.Button(fila, text='Aplicar y generar de nuevo',
                       command=lambda: self._asistente_aplicar(completar=False)).pack(side='left', padx=6)
            ttk.Label(t2, text='Los cambios quedan en Reglas y Docentes; los puede deshacer allá.',
                      style='Ayuda.TLabel').pack(anchor='w', pady=(4, 0))
        else:
            ttk.Label(t2, text='No encontré una condición clara que aflojar. Pruebe con más tiempo o ubique a mano.',
                      wraplength=640).pack(anchor='w')
        t3 = ttk.LabelFrame(cuerpo, text='3. Consejos', padding=8)
        t3.pack(fill='x', pady=4)
        for t in self.p.CONSEJOS:
            ttk.Label(t3, text='• ' + t, wraplength=640).pack(anchor='w')
        abajo = ttk.Frame(cuerpo)
        abajo.pack(fill='x', pady=(8, 0))
        ttk.Button(abajo, text='✋ Ubicar a mano', command=self._asistente_a_mano).pack(side='left')
        ttk.Button(abajo, text='Cerrar', command=w.destroy).pack(side='right')
        return w

    def _cerrar_asistente(self):
        w = self.ventana_asistente
        self.ventana_asistente = None
        if w is not None:
            try:
                w.destroy()
            except tk.TclError:
                pass

    def _asistente_tiempo(self, segundos, completar=True):
        self._cerrar_asistente()
        self.var_seg.set(segundos)
        self._completar() if completar else self.generar()

    def _asistente_aplicar(self, completar=True):
        elegidas = [s_ for s_, var in self.sug_asistente if var.get()]
        if not elegidas:
            return messagebox.showinfo(TITULO, 'Marque al menos un cambio.')
        for s_ in elegidas:
            self.p.aplicar_sugerencia(s_)
        self._cerrar_asistente()
        self._refrescar_condiciones()
        self.avisar(f'Se aplicaron {len(elegidas)} cambio(s): ' + '; '.join(s_['texto'] for s_ in elegidas)[:300])
        if self.generando:
            return
        self._completar() if completar else self.generar()

    def _asistente_a_mano(self):
        self._cerrar_asistente()
        v = self.vista_actual()
        if v is not None and not v.var_paleta.get():
            v.var_paleta.set(True)
            v._mostrar_paleta()
        self.avisar('Las clases que faltan están en las fichas de la izquierda: arrástrelas a la cuadrícula. '
                    'Rojo = no se puede, amarillo = reemplazar, verde = libre.')

    def _refrescar_condiciones(self):
        """Vuelve a dibujar todas las páginas con las condiciones nuevas (el Horario queda igual)."""
        horario = self.paginas.get('horario')
        if horario is None:
            return
        for clave, t in list(self.paginas.items()):
            if clave == 'horario':
                continue
            w = self.nb.nametowidget(t) if isinstance(t, str) else t
            self.nb.forget(t)
            w.destroy()
        for nombre in ('lb_esp', 'tv_sal', 'tv_por'):           # eran de las páginas que se borraron
            self.__dict__.pop(nombre, None)
        self._construir_paginas(menos=('horario',))
        self.ir(self.__dict__.get('pagina_actual') or 'marco')

    def nombres_alternativas(self):
        out = []
        for a in self.p.alternativas:
            t = a.get('nombre') or 'Horario'
            extra = []
            if a.get('horas_sin_ubicar'):
                extra.append(f"faltan {a['horas_sin_ubicar']}")
            if a.get('choques'):
                extra.append(f"{len(a['choques'])} choques")
            if a.get('huecos') is not None:
                extra.append(f"huecos {a['huecos']}")
            out.append(t + (' · ' + ' · '.join(extra) if extra else ''))
        return out

    def _llenar_alternativas(self, elegir=0):
        """Actualiza la lista de horarios en todas las pestañas; la pestaña actual muestra `elegir`."""
        nombres = self.nombres_alternativas()
        actual = self.vista_actual() if self.vistas else None
        for v in self.vistas:
            v.poner_alternativas(nombres, elegir if v is actual else None)
        self._ver()

    def _alt(self):
        if not getattr(self, 'vistas', None):
            return None
        return self.vista_actual().alt()

    def _renombrar_alt(self):
        if self._esperar():
            return
        alt = self._alt()
        if not alt:
            return
        n = simpledialog.askstring(TITULO, 'Nombre de este horario:', initialvalue=alt.get('nombre') or '', parent=self)
        if n and n.strip():
            alt['nombre'] = n.strip()
            self._actualizar_fila()

    # --- Vistas (pestañas y ventanas aparte) -------------------------------------
    def nueva_pestana(self, tipo=0):
        marco = ttk.Frame(self.nb_vistas)
        v = Vista(self, marco, cerrable=bool(self.vistas))
        self.nb_vistas.add(marco, text=f'Vista {len(self.vistas) + 1}')
        v.marco_pestana = marco
        actual = self.vista_actual() if self.vistas else None
        v.idx = actual.indice() if actual else 0
        self.vistas.append(v)
        v.poner_alternativas(self.nombres_alternativas(), None, redibujar=False)
        v.cb_ver.current(tipo)
        v.opciones()
        try:
            self.nb_vistas.select(marco)
        except tk.TclError:
            pass
        return v

    def nueva_ventana(self):
        w = tk.Toplevel(self)
        w.title(f'{TITULO} · otra vista')
        w.geometry('1000x700')
        v = Vista(self, w, cerrable=False)
        v.ventana = w
        v.idx = self.vista_actual().indice() if self.vistas else 0
        self.vistas.append(v)
        v.poner_alternativas(self.nombres_alternativas(), None, redibujar=False)

        def cerrar():
            if v in self.vistas:
                self.vistas.remove(v)
            w.destroy()
        w.protocol('WM_DELETE_WINDOW', cerrar)
        w.bind('<Escape>', lambda e: self.quitar_seleccion())
        v.opciones()
        return v

    def cerrar_vista(self, v):
        if v in self.vistas and len(self.vistas) > 1:
            self.vistas.remove(v)
            if getattr(v, 'marco_pestana', None) is not None:
                self.nb_vistas.forget(v.marco_pestana)
                v.marco_pestana.destroy()
            self._renombrar_pestanas()

    def _renombrar_pestanas(self):
        for v in self.vistas:
            if getattr(v, 'marco_pestana', None) is not None:
                try:
                    self.nb_vistas.tab(v.marco_pestana, text=v.titulo())
                except tk.TclError:
                    pass

    def vista_actual(self):
        try:
            actual = self.nb_vistas.select()
        except tk.TclError:
            actual = None
        for v in self.vistas:
            if actual and str(getattr(v, 'marco_pestana', '')) == str(actual):
                return v
        return self.vistas[0]

    # Compatibilidad (la prueba y el resto del código hablan de «la» vista)
    cb_ver = property(lambda self: self.vista_actual().cb_ver)
    cb_quien = property(lambda self: self.vista_actual().cb_quien)
    quien_l = property(lambda self: self.vista_actual().quien_l)
    rejilla = property(lambda self: self.vista_actual().rejilla)
    paleta = property(lambda self: self.vista_actual().paleta)

    def _opciones_ver(self):
        self.vista_actual().opciones()

    def _ver(self):
        self.sel = None
        self._avisos(self._alt())
        for v in list(self.vistas):
            v.dibujar()
        self._actualizar_fila()

    # --- Selección: verde / amarillo / rojo --------------------------------------
    def _vista_de(self, datos):
        v = datos.get('vista') if isinstance(datos, dict) else None
        return v if v in getattr(self, 'vistas', []) else self.vista_actual()

    def escoger(self, datos):
        alt = self._vista_de(datos).alt()
        if not alt or (alt.get('vivo') and self._esperar()):
            return
        self._sel_alt = alt
        self.sel = datos
        largo = datos.get('largo', 1) if datos['tipo'] == 'nueva' else 1
        if datos['tipo'] == 'nueva':
            aid, i = datos['asig'], None
        else:
            i = datos['i']
            aid = alt['sesiones'][i]['asignacion']
        self._mapa = self.p.mapa_destinos(alt, aid, i, largo)
        self._pintar_seleccion()
        D = self.p.datos
        a = D.asignaciones[aid]
        libres = sum(1 for e in self._mapa.values() if e == 'libre')
        self.avisar(f'{D.nombre_materia(a["materia"])} · {D.nombre_curso(a["curso"])}: {libres} hora(s) libres en verde. '
                    'Amarillo = ocupada, se puede reemplazar o intercambiar.')

    def _pintar_seleccion(self):
        if not self.sel or not getattr(self, '_mapa', None):
            return
        for v in self.vistas:
            if v.alt() is getattr(self, '_sel_alt', None):      # solo las pestañas que muestran ese horario
                v.pintar(self._mapa)

    def quitar_seleccion(self, redibujar=True):
        if self.sel:
            self.sel = None
            if redibujar:
                for v in self.vistas:
                    v.dibujar()

    def _avisos(self, alt):
        t = self.txt_avisos
        t.config(state='normal')
        t.delete('1.0', 'end')
        if alt:
            sin = self.p.sin_ubicar_texto(alt)
            t.insert('end', f"Horas sin ubicar: {alt.get('horas_sin_ubicar', 0)}\n")
            for x in sin[:12]:
                t.insert('end', f'  • {x}\n')
            for c in alt.get('choques', [])[:8]:
                t.insert('end', f'✖ {c}\n')
            minimos = alt.get('avisos_minimo') or []
            if minimos:
                t.insert('end', '\nDías con menos clases que el mínimo del docente:\n')
                for x in minimos[:10]:
                    t.insert('end', f'  • {x}\n')
            for x in (alt.get('avisos_salones') or [])[:8]:
                t.insert('end', f'🏫 {x}\n')
            comp = self.p.texto_compensacion(alt) + self.p.texto_viajan(alt)
            if comp:
                t.insert('end', '\nDías largos compensados (día largo ↔ día corto):\n')
                for x in comp[:12]:
                    t.insert('end', f'  • {x}\n')
            if (self.p.cond.get('semanas_ab') or {}).get('activa'):
                D = self.p.datos
                dispar = [(d, a, b) for d, a, b in especiales.balance_semanas(self.p, alt) if abs(a - b) > 1]
                t.insert('end', '\nSemana A y B: ' + ('todos los docentes quedan parejos.\n' if not dispar else
                                                         'docentes con más horas en una semana:\n'))
                for d, a, b in dispar[:12]:
                    t.insert('end', f'  • {D.nombre_docente(d)}: {a} h en la A y {b} h en la B\n')
            reus = self.p.texto_reuniones(alt)
            if reus:
                t.insert('end', '\nReuniones:\n')
                for r in reus:
                    t.insert('end', f'  • {r}\n')
            dif = self.p.texto_dificiles(alt)
            if dif and alt.get('horas_sin_ubicar'):
                t.insert('end', '\nLo que más costó ubicar (revise sus condiciones):\n')
                for x in dif[:6]:
                    t.insert('end', f'  • {x}\n')
            if alt.get('actividades'):
                t.insert('end', f"\nActividades complementarias ubicadas: {len(alt['actividades'])}\n")
            if alt.get('acompanamientos'):
                t.insert('end', f"Turnos de descanso repartidos: {len(alt['acompanamientos'])} (véalos por docente o en Excel)\n")
            for x in (alt.get('avisos_extra') or [])[:8]:
                t.insert('end', f'⚠ {x}\n')
            if alt.get('divididas'):
                D = self.p.datos
                t.insert('end', '\nBloques que se partieron porque no cabían:\n')
                for a in alt['divididas']:
                    if a in D.asignaciones:
                        t.insert('end', f"  • {D.nombre_materia(D.asignaciones[a]['materia'])} "
                                        f"{D.nombre_curso(D.asignaciones[a]['curso'])}\n")
            self._enlazar_avisos()
        t.config(state='disabled')

    def _enlazar_avisos(self):
        """Los nombres de docentes y cursos en los avisos quedan como enlaces que abren su horario."""
        t = self.txt_avisos
        D = self.p.datos
        try:
            for tag in t.tag_names():
                if str(tag).startswith('ir_'):
                    t.tag_delete(tag)
            con = {a.get('docente') for a in D.asignaciones.values() if a.get('docente')}
            objetivos = [(D.nombre_docente(d), 'd', d) for d in con]
            objetivos += [(c['nombre'], 'c', c['id']) for c in D.crudo['cursos'] if c['id'] in D.jornada_de_curso]
            objetivos.sort(key=lambda x: -len(str(x[0])))
            tomados = []
            cuenta = tk.IntVar(self)
            for nombre, tipo, ident in objetivos:
                nombre = str(nombre or '').strip()
                if len(nombre) < 2:
                    continue
                patron = r'\m' + re.escape(nombre) + r'\M'
                ini = '1.0'
                for _ in range(200):
                    pos = t.search(patron, ini, stopindex='end', regexp=True, count=cuenta)
                    if not pos or not cuenta.get():
                        break
                    fin = t.index(f'{pos}+{cuenta.get()}c')
                    if not any(t.compare(pos, '<', b) and t.compare(a, '<', fin) for a, b in tomados):
                        tag = f'ir_{tipo}_{ident}'
                        t.tag_add(tag, pos, fin)
                        tomados.append((pos, fin))
                        t.tag_configure(tag, foreground='#1d4ed8', underline=True)
                        t.tag_bind(tag, '<Button-1>', lambda e, tipo=tipo, ident=ident: self._ir_a(tipo, ident))
                        t.tag_bind(tag, '<Enter>', lambda e: t.config(cursor='hand2'))
                        t.tag_bind(tag, '<Leave>', lambda e: t.config(cursor=''))
                    ini = fin
        except (tk.TclError, AttributeError, TypeError):
            pass

    def _ir_a(self, tipo, ident):
        """Abre el horario de ese docente ('d') o curso ('c') en la vista que está a la vista."""
        if not self.vistas:
            return
        v = self.vista_actual()
        v.mostrar(tipo, ident)
        try:
            ventana = v.__dict__.get('ventana')
            if ventana is not None:
                ventana.deiconify()
                ventana.lift()
            else:
                self.ir('horario')
        except tk.TclError:
            pass

    # Fichas que se arrastran (o se tocan para escogerlas)
    def _ficha(self, padre, texto, color, datos, z=1.0):
        lbl = tk.Label(padre, text=texto, bg=color, font=('Segoe UI', max(6, round(8 * z))), justify='center',
                       wraplength=int(140 * z),
                       relief='raised' if datos else 'flat', bd=1, cursor='hand2' if datos else '')
        if datos:
            lbl.bind('<ButtonPress-1>', lambda e: self._tomar(e, datos, texto, color))
            lbl.bind('<B1-Motion>', self._arrastrar)
            lbl.bind('<ButtonRelease-1>', self._soltar_evento)
            if datos['tipo'] == 'puesta':
                lbl.bind('<Button-3>', lambda e: self._menu_ficha(e, datos['i'], datos.get('vista')))
                lbl.bind('<Control-Button-1>', lambda e: self.marcar(datos))
                v = datos.get('vista')
                if v is not None and v.alt() is self._marcadas_alt and datos['i'] in self.marcadas:
                    lbl.configure(relief='solid', bd=3, highlightthickness=2, highlightbackground='#1d4ed8')
        return lbl

    def _tomar(self, e, datos, texto, color):
        self._arr = {'datos': datos, 'x': e.x_root, 'y': e.y_root, 'texto': texto, 'color': color, 'ventana': None}
        self.escoger(datos)

    def _arrastrar(self, e):
        a = self._arr
        if not a:
            return
        if a['ventana'] is None and abs(e.x_root - a['x']) + abs(e.y_root - a['y']) > 6:
            v = tk.Toplevel(self)
            v.overrideredirect(True)
            v.attributes('-topmost', True)
            tk.Label(v, text=a['texto'], bg=a['color'], font=('Segoe UI', 8), relief='solid', bd=1, padx=6, pady=3).pack()
            a['ventana'] = v
        if a['ventana'] is not None:
            a['ventana'].geometry(f'+{e.x_root + 8}+{e.y_root + 8}')

    def _soltar_evento(self, e):
        a, self._arr = self._arr, None
        if not a or a['ventana'] is None:
            return                       # fue un toque: la ficha queda escogida (colores)
        a['ventana'].destroy()
        w = self.winfo_containing(e.x_root, e.y_root)
        while w is not None and not hasattr(w, 'destino'):
            w = w.master
        if w is not None:
            self.soltar(a['datos'], w.destino)
        else:
            self.quitar_seleccion()

    def tocar_celda(self, destino):
        """Con una ficha escogida, tocar una casilla la pone ahí."""
        if self.sel:
            self.soltar(self.sel, destino)

    def soltar(self, datos, destino):
        """Aplica una ficha soltada en una celda o en la paleta."""
        alt = self._vista_de(datos).alt()
        if not alt or (alt.get('vivo') and self._esperar()):
            return
        self._paso(alt)
        if len(destino) > 3 and destino[3] is not None and destino[3].alt() is not alt:
            self.avisar('✖ Esa pestaña muestra otro horario: suelte la ficha en una que muestre el mismo.', error=True)
            self.bell()
            return self._ver()
        motivo = None
        fijar = bool(self.var_fijar.get())
        hecho = 'Ficha ubicada' + (' y fijada (🔒).' if fijar else '.')
        if destino[0] == 'paleta':
            if datos['tipo'] == 'puesta':
                self.p.quitar_ficha(alt, datos['i'])
                self.avisar('Ficha sacada del horario.')
        else:
            i = datos.get('i')
            aid = datos['asig'] if datos['tipo'] == 'nueva' else alt['sesiones'][i]['asignacion']
            largo = datos.get('largo', 1) if i is None else 1
            if largo > 1:
                estado, texto, est = self.p.destino_bloque(alt, aid, destino[1], destino[2], largo)
            else:
                estado, texto, est = self.p.destino(alt, aid, destino[1], destino[2], i)
            if estado == 'libre':
                if largo > 1:
                    motivo = self.p.poner_bloque(alt, aid, destino[1], destino[2], largo, fijar)
                    hecho = f'Bloque de {largo} horas ubicado' + (' y fijado (🔒).' if fijar else '.')
                else:
                    motivo = (self.p.poner_ficha(alt, aid, destino[1], destino[2], fijar) if i is None
                              else self.p.mover_ficha(alt, i, destino[1], destino[2], fijar))
            elif estado == 'imposible':
                motivo = texto
            else:
                motivo = self._ocupada(alt, aid, i, destino, texto, est, fijar, largo)
                if motivo is False:          # canceló
                    self.avisar('No se cambió nada.')
                    return self._ver()
                if motivo is True:
                    motivo, hecho = None, 'Fichas intercambiadas.'
                elif motivo is None:
                    hecho = 'Hora reemplazada: la ficha que estaba vuelve a «Fichas por ubicar».'
        if motivo:
            self.avisar('✖ ' + motivo, error=True)
            self.bell()
        elif destino[0] == 'celda':
            self.avisar('✔ ' + hecho)
        self._actualizar_fila()
        self._ver()

    def _ocupada(self, alt, aid, i, destino, texto, est, fijar, largo=1):
        """Casilla amarilla: intercambiar (si se puede), reemplazar o cancelar.
        Devuelve True si intercambió, None si reemplazó, False si canceló, o el motivo si falló."""
        puede_intercambiar = i is not None and len(est) == 1
        if puede_intercambiar:
            r = messagebox.askyesnocancel(TITULO, texto + '\n\n«Sí»: intercambiar las dos fichas de lugar.\n'
                                          '«No»: reemplazar (la que estaba vuelve a «Fichas por ubicar»).\n'
                                          '«Cancelar»: dejar todo como está.')
            if r is None:
                return False
            if r:
                m = self.p.intercambiar(alt, i, destino[1], destino[2])
                if not m:
                    return True
                if not messagebox.askyesno(TITULO, m + '\n\nNo se pueden intercambiar. ¿Reemplazar la hora de todas formas?'):
                    return False
        elif not messagebox.askyesno(TITULO, texto + '\n\n¿Reemplazar esa hora? Lo que estaba vuelve a «Fichas por ubicar».'):
            return False
        return self.p.reemplazar(alt, aid, destino[1], destino[2], i, fijar, largo)

    def _actualizar_fila(self):
        nombres = self.nombres_alternativas()
        for v in self.vistas:
            v.poner_alternativas(nombres, None, redibujar=False)
        self._renombrar_pestanas()
        alt = self._alt()
        if alt is not None and hasattr(self, 'btn_avisos'):
            n = alt.get('horas_sin_ubicar', 0) + len(alt.get('choques') or [])
            self.btn_avisos.configure(text=f'⚠ Avisos ({n})' if n else '✔ Avisos')

    def _menu_paleta(self, e, aid):
        m = tk.Menu(self, tearoff=0)
        if aid in self.sueltas:
            m.add_command(label='Volver a ubicar en bloques', command=lambda: (self.sueltas.discard(aid), self._ver()))
        else:
            m.add_command(label='Ubicar de a una hora (partir el bloque)', command=lambda: (self.sueltas.add(aid), self._ver()))
        m.tk_popup(e.x_root, e.y_root)

    def _menu_ficha(self, e, i, vista=None):
        alt = (vista or self.vista_actual()).alt()
        if not alt or (alt.get('vivo') and self._esperar()):
            return
        m = tk.Menu(self, tearoff=0)
        fijada = alt['sesiones'][i].get('fijada')
        m.add_command(label='Soltar (el generador la puede mover)' if fijada else 'Fijar 🔒 (el generador no la mueve)',
                      command=lambda: (self._paso(alt), self.p.alternar_fijada(alt, i), self._ver()))
        m.add_command(label='Quitar del horario', command=lambda: self.soltar({'tipo': 'puesta', 'i': i, 'vista': vista},
                                                                             ('paleta',)))
        m.tk_popup(e.x_root, e.y_root)

    def _exportar(self):
        if self._esperar():
            return
        alt = self._alt()
        if not alt:
            return messagebox.showwarning(TITULO, 'Escoja un horario de la lista.')
        if alt.get('choques'):
            return messagebox.showwarning(TITULO, 'Este horario tiene choques: corríjalos antes de guardarlo.')
        if alt.get('horas_sin_ubicar') and not messagebox.askyesno(
                TITULO, f"Quedan {alt['horas_sin_ubicar']} horas sin ubicar. ¿Guardarlo de todas formas?"):
            return
        nombre = alt.get('nombre', 'horario').replace(' ', '_').replace('(', '').replace(')', '').lower()
        ruta = filedialog.asksaveasfilename(title='Guardar para la plataforma', defaultextension='.mchr',
                                            filetypes=[('Horario para mcolegio', '*.mchr')], initialfile=f'{nombre}.mchr')
        if ruta:
            self.p.exportar_resultado(alt, ruta)
            messagebox.showinfo(TITULO, 'Listo. Súbalo en la plataforma: Horarios → Importar un horario.')

    def _excel(self):
        if self._esperar():
            return
        alt = self._alt()
        if not alt:
            return
        ruta = filedialog.asksaveasfilename(title='Exportar a Excel', defaultextension='.xlsx',
                                            filetypes=[('Excel', '*.xlsx')], initialfile='horario.xlsx')
        if ruta:
            try:
                self.p.exportar_excel(alt, ruta)
                self.avisar('Excel guardado.')
            except Exception as e:
                messagebox.showerror(TITULO, f'No se pudo guardar el Excel: {e}')

    def _quitar_alt(self):
        if self._esperar():
            return
        v = self.vista_actual()
        k = v.indice()
        if k is None or not messagebox.askyesno(TITULO, '¿Quitar este horario de la lista?'):
            return
        del self.p.alternativas[k]
        for otra in self.vistas:
            j = otra.indice()
            if j is not None and j > k:
                otra.idx = j - 1
            elif j == k:
                otra.idx = 0
        self._llenar_alternativas(elegir=0 if v.idx is None else v.idx)


class Vista:
    """Una cuadrícula del horario (por curso o por docente). Puede haber varias: en pestañas o en
    ventanas aparte. Cada una escoge qué horario (alternativa) muestra."""

    def __init__(self, app, padre, cerrable=False, compacta=False):
        self.app = app
        self.quien_l = []
        self.celdas = []
        self.idx = 0
        self.filtros = []
        self.zoom = 1.0
        self._necesario = 0
        anchos = (22, 10, 14, 22) if compacta else (34, 12, 20, 34)
        sel = ttk.Frame(padre)
        sel.pack(fill='x', pady=(4, 0))
        if not compacta:
            ttk.Label(sel, text='Horario:').pack(side='left')
        self.cb_alt = ttk.Combobox(sel, state='readonly', width=anchos[0])
        self.cb_alt.pack(side='left', padx=(3, 8))
        self.cb_alt.bind('<<ComboboxSelected>>', lambda e: self._cambio_alt())
        self.cb_ver = ttk.Combobox(sel, state='readonly', values=['Por curso', 'Por docente', 'Por salón'], width=anchos[1])
        self.cb_ver.current(0)
        self.cb_ver.pack(side='left')
        self.cb_filtro = ttk.Combobox(sel, state='readonly', width=anchos[2])
        self.cb_filtro.pack(side='left', padx=4)
        self.cb_quien = ttk.Combobox(sel, state='readonly', width=anchos[3])
        self.cb_quien.pack(side='left', padx=2)
        self.cb_ver.bind('<<ComboboxSelected>>', lambda e: self.opciones())
        self.cb_filtro.bind('<<ComboboxSelected>>', lambda e: self.opciones(conservar_filtro=True))
        self.cb_quien.bind('<<ComboboxSelected>>', lambda e: (self.dibujar(), app._renombrar_pestanas()))
        if cerrable:
            ttk.Button(sel, text='✖ Cerrar pestaña', command=lambda: app.cerrar_vista(self)).pack(side='right')
        self.cb_color = ttk.Combobox(sel, state='readonly', width=16 if not compacta else 12,
                                     values=['Color normal', 'Color por área', 'Color por docente', 'Color por curso',
                                             'Color por materia'])
        self.cb_color.current(0)
        self.cb_color.pack(side='right', padx=4)
        self.cb_color.bind('<<ComboboxSelected>>', lambda e: self.dibujar())
        self.var_paleta = tk.BooleanVar(value=not compacta)
        ttk.Checkbutton(sel, text='Fichas', variable=self.var_paleta, command=self._mostrar_paleta).pack(side='right', padx=6)
        ttk.Button(sel, text='+', width=2, command=lambda: self.cambiar_zoom(0.1)).pack(side='right')
        ttk.Button(sel, text='−', width=2, command=lambda: self.cambiar_zoom(-0.1)).pack(side='right')
        self.leyenda = tk.Frame(padre)
        self.leyenda.pack(fill='x')
        abajo = ttk.Frame(padre)
        abajo.pack(fill='both', expand=True, pady=4)
        self.paleta = tk.Frame(abajo, background=GRIS, width=190)
        self.paleta.pack(side='left', fill='y')
        self.paleta.pack_propagate(False)
        self.paleta.destino = ('paleta',)
        marco = ttk.Frame(abajo)
        marco.pack(side='left', fill='both', expand=True, padx=(6, 0))
        self.marco = marco
        self.lienzo = tk.Canvas(marco, background=BLANCO, highlightthickness=0)
        sy = ttk.Scrollbar(marco, orient='vertical', command=self.lienzo.yview)
        sx = ttk.Scrollbar(marco, orient='horizontal', command=self.lienzo.xview)
        self.lienzo.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        sy.pack(side='right', fill='y')
        sx.pack(side='bottom', fill='x')
        self.lienzo.pack(side='left', fill='both', expand=True)
        self.rejilla = tk.Frame(self.lienzo, background=BLANCO)
        self.ventana_rejilla = self.lienzo.create_window((0, 0), window=self.rejilla, anchor='nw')
        self.rejilla.bind('<Configure>', lambda e: self.lienzo.configure(scrollregion=self.lienzo.bbox('all')))
        # La cuadrícula ocupa todo el ancho (y si con el zoom no cabe, aparece la barra de abajo)
        self.lienzo.bind('<Configure>', lambda e: self._ajustar_ancho(e.width))
        self.lienzo.vista_duena = self
        self.rejilla.vista_duena = self
        self.paleta.vista_duena = self

    def _ajustar_ancho(self, ancho=None):
        try:
            ancho = ancho or self.lienzo.winfo_width() or 0
            self.lienzo.itemconfigure(self.ventana_rejilla, width=max(int(ancho), self._necesario))
        except (tk.TclError, TypeError, ValueError):
            pass

    def cambiar_zoom(self, delta):
        """Agranda o achica esta cuadrícula (None = tamaño normal)."""
        z = 1.0 if delta is None else round(min(2.0, max(0.5, self.zoom + delta)), 2)
        if z != self.zoom:
            self.zoom = z
            self.dibujar()
        self.app.avisar(f'Tamaño de la cuadrícula: {int(round(self.zoom * 100))} %  (Ctrl + rueda del mouse también sirve)')

    def _mostrar_paleta(self):
        if self.var_paleta.get():
            self.paleta.pack(side='left', fill='y', before=self.marco)
        else:
            self.paleta.pack_forget()

    # Qué horario muestra esta pestaña
    def indice(self):
        n = len(self.app.p.alternativas)
        return self.idx if self.idx is not None and 0 <= self.idx < n else (0 if n else None)

    def alt(self):
        if self.app.generando and self.app.alt_vivo is not None:
            return self.app.alt_vivo
        k = self.indice()
        return self.app.p.alternativas[k] if k is not None else None

    def poner_alternativas(self, nombres, elegir=None, redibujar=True):
        self.cb_alt.configure(values=nombres)
        if elegir is not None:
            self.idx = elegir
        k = self.indice()
        if k is not None:
            self.cb_alt.current(k)
            self.idx = k
        else:
            self.cb_alt.set('')
        if redibujar:
            self.dibujar()

    def _cambio_alt(self):
        self.idx = self.cb_alt.current()
        self.app.quitar_seleccion(redibujar=False)
        self.app._avisos(self.alt())
        self.app._actualizar_fila()
        self.dibujar()

    def titulo(self):
        k = self.cb_quien.current()
        if k is None or k < 0 or k >= len(self.quien_l):
            return 'Vista'
        tipo, ident = self.quien_l[k]
        D = self.app.p.datos
        if tipo == 'c':
            t = D.nombre_curso(ident)
        elif tipo == 's':
            t = (self.app.p.salon(ident) or {}).get('nombre') or 'Salón'
        else:
            partes = D.nombre_docente(ident).split(' ')
            t = ' '.join(partes[:2])
        if len(self.app.p.alternativas) > 1 and self.indice():
            t += f' · alt. {self.indice() + 1}'
        return t

    def mostrar(self, tipo, ident):
        """Pone en esta vista el horario del curso ('c') o del docente ('d')."""
        self.cb_ver.current(1 if tipo == 'd' else 0)
        self.opciones()
        if (tipo, ident) not in self.quien_l:
            return
        self.cb_quien.current(self.quien_l.index((tipo, ident)))
        self.dibujar()
        self.app._renombrar_pestanas()

    def _niveles(self):
        hay = {nucleo.nivel_de_grado(c.get('grado')) for c in self.app.p.datos.crudo['cursos']}
        return [(k, n) for k, n in nucleo.NIVELES if k in hay or (k == 'BACH' and len(hay & {'BAS', 'MED'}) == 2)]

    def opciones(self, conservar_filtro=False):
        """Llena la lista de cursos (filtrada por grado) o de docentes (filtrada por área)."""
        D = self.app.p.datos
        docente = self.cb_ver.current() == 1
        salon = self.cb_ver.current() == 2
        if not conservar_filtro:
            if salon:
                self.filtros = [('', 'Todas las agrupaciones')] + [
                    (g, g) for g in sorted(nucleo.grupos_de_salones(self.app.p.cond))]
            elif docente:
                self.filtros = ([('', 'Todos (por nivel o área)')] + [(('nivel', k), n) for k, n in self._niveles()]
                                + [(ar, f'Área: {ar}') for ar in sorted(D.areas)])
            else:
                grados = sorted({c.get('grado') for c in D.crudo['cursos'] if c['id'] in D.jornada_de_curso},
                                key=lambda g: (g is None, g if g is not None else 0))
                self.filtros = ([('', 'Todos los grados')] + [(('nivel', k), n) for k, n in self._niveles()]
                                + [(g, nombre_grado(g)) for g in grados])
            self.cb_filtro.configure(values=[n for _, n in self.filtros])
            self.cb_filtro.current(0)
        k = self.cb_filtro.current()
        filtro = self.filtros[k][0] if k is not None and 0 <= k < len(self.filtros) else ''
        if salon:
            grupos = nucleo.grupos_de_salones(self.app.p.cond)
            self.quien_l = [('s', x['id']) for x in sorted(self.app.p.salones(), key=lambda x: x['nombre'])
                            if filtro == '' or str(x['id']) in grupos.get(filtro, [])]
            nombres = [self.app.p.salon(x)['nombre'] for _, x in self.quien_l]
        elif docente:
            con_clase = {a.get('docente') for a in D.asignaciones.values()}
            if isinstance(filtro, tuple):
                del_area = set(D.docentes_de_nivel(filtro[1]))
            else:
                del_area = set(D.docentes_de_area(filtro)) if filtro != '' else None
            self.quien_l = [('d', d['id']) for d in sorted(D.docentes.values(), key=lambda d: d['nombre'])
                            if d['id'] in con_clase and (del_area is None or d['id'] in del_area)]
            nombres = [D.nombre_docente(x) for _, x in self.quien_l]
        else:
            self.quien_l = [('c', c['id']) for c in D.crudo['cursos'] if c['id'] in D.jornada_de_curso
                            and (filtro == '' or (nucleo.grado_en_nivel(c.get('grado'), filtro[1])
                                                  if isinstance(filtro, tuple) else c.get('grado') == filtro))]
            nombres = [D.nombre_curso(x) for _, x in self.quien_l]
        self.cb_quien.configure(values=nombres)
        if nombres:
            self.cb_quien.current(0)
        else:
            self.cb_quien.set('')
        self.dibujar()
        self.app._renombrar_pestanas()

    def pintar(self, mapa):
        for celda, destino in self.celdas:
            color = COLOR_SEL.get(mapa.get((destino[1], destino[2])))
            if color:
                try:
                    celda.configure(highlightthickness=3, highlightbackground=color, highlightcolor=color)
                    if not celda.winfo_children():
                        celda.configure(bg=color)
                except tk.TclError:
                    pass

    def color_de(self, aid):
        """Color de la ficha según «Color por área / por docente» (None = el normal)."""
        modo = self.cb_color.current()
        D = self.app.p.datos
        a = D.asignaciones.get(aid)
        if not modo or not a:
            return None
        if modo == 1:
            claves = sorted(D.areas)
            k = D.materias.get(a['materia'], {}).get('area')
        elif modo == 3:
            claves = [c['id'] for c in D.crudo['cursos']]
            k = a['curso']
        elif modo == 4:
            claves = sorted(D.materias, key=D.nombre_materia)
            k = a['materia']
        else:
            claves = sorted(D.docentes, key=D.nombre_docente)
            k = a.get('docente')
        if k not in claves:
            return '#f1f5f9'
        return PALETA[claves.index(k) % len(PALETA)]

    def _poner_leyenda(self, alt):
        for w in self.leyenda.winfo_children():
            w.destroy()
        modo = self.cb_color.current()
        if not modo or not alt:
            return
        D = self.app.p.datos
        vistos = {}
        for s in alt['sesiones']:
            a = D.asignaciones.get(s['asignacion'])
            if not a:
                continue
            if modo == 1:
                nombre = D.materias.get(a['materia'], {}).get('area') or 'Sin área'
            elif modo == 3:
                nombre = f'Curso {D.nombre_curso(a["curso"])}'
            elif modo == 4:
                nombre = D.nombre_materia(a['materia'])
            else:
                nombre = D.nombre_docente(a.get('docente'))
            vistos.setdefault(nombre, self.color_de(s['asignacion']))
        for nombre, color in sorted(vistos.items())[:24]:
            tk.Label(self.leyenda, text=f' {nombre[:28]} ', bg=color, font=('Segoe UI', 8)).pack(side='left', padx=1, pady=1)

    def dibujar(self):
        app = self.app
        for w in list(self.rejilla.winfo_children()) + list(self.paleta.winfo_children()):
            w.destroy()
        self.celdas = []
        alt = self.alt()
        if not alt or self.cb_quien.current() < 0 or not self.quien_l:
            tk.Label(self.rejilla, text='Genere un horario o cree uno en blanco para verlo aquí.', bg=BLANCO,
                     fg='#666').grid(padx=20, pady=20)
            return
        tipo, ident = self.quien_l[self.cb_quien.current()]
        D = app.p.datos
        z = self.zoom
        chica, negrita = ('Segoe UI', max(6, round(8 * z))), ('Segoe UI', max(6, round(9 * z)), 'bold')
        if alt.get('vivo'):
            tk.Label(self.rejilla, text=f"{alt['nombre']}  ·  faltan {alt['horas_sin_ubicar']} h", bg=AMARILLO,
                     font=negrita).grid(row=0, column=0, columnspan=7, sticky='ew', pady=(0, 3))
        tk.Label(self.paleta, text='Fichas por ubicar', bg=GRIS, font=('Segoe UI', 9, 'bold')).pack(anchor='w', padx=6, pady=4)
        pend = (app.p.pendientes(alt, ident) if tipo == 'c' else [] if tipo == 's'
                else app.p.pendientes_docente(alt, ident))
        for a, n in pend:
            # Una ficha por cada tamaño de bloque que falta (2 h, 1 h…), en el orden que usted quiera.
            if a['id'] in app.sueltas:
                piezas = [1] * n
            else:
                piezas = app.p.piezas_pendientes(alt, a['id'])
                if sum(piezas) != n:
                    piezas = [1] * n
            cuantas = {}
            for x in piezas:
                cuantas[x] = cuantas.get(x, 0) + 1
            for largo in sorted(cuantas, reverse=True):
                k = cuantas[largo]
                que = f'bloque {largo} h' if largo > 1 else '1 h'
                if tipo == 'c':
                    texto = f"{D.nombre_materia(a['materia'])} · {que}{f' ×{k}' if k > 1 else ''}\n{D.nombre_docente(a.get('docente'))}"
                else:
                    texto = f"{D.nombre_curso(a['curso'])} · {D.nombre_materia(a['materia'])} · {que}{f' ×{k}' if k > 1 else ''}"
                color = BLOQUE if largo > 1 else SUELTA
                ficha = app._ficha(self.paleta, texto, color, {'tipo': 'nueva', 'asig': a['id'], 'largo': largo,
                                                               'vista': self}, z)
                ficha.pack(fill='x', padx=6, pady=2)
                ficha.bind('<Button-3>', lambda e, aid=a['id']: app._menu_paleta(e, aid))
        if not pend:
            tk.Label(self.paleta, text='✔ Todas ubicadas', bg=GRIS, fg='#14532d').pack(anchor='w', padx=6)
        tk.Label(self.paleta, text='Suelte aquí una ficha\npara sacarla del horario.', bg=GRIS, fg='#888',
                 font=('Segoe UI', 8)).pack(side='bottom', pady=6)
        self._poner_leyenda(alt)
        tablas = ([app.p.tabla_curso(alt, ident)] if tipo == 'c' else app.p.tabla_salon(alt, ident) if tipo == 's'
                  else app.p.tablas_docente(alt, ident))
        n_dias = max((len(t['dias']) for t in tablas if t), default=5)
        for c in range(1, 7):
            self.rejilla.columnconfigure(c, weight=1 if c <= n_dias else 0, uniform='dia' if c <= n_dias else '')
        self._necesario = int((60 + n_dias * 114) * z)
        self._ajustar_ancho()
        fila = 1 if alt.get('vivo') else 0
        for t in tablas:
            if not t:
                continue
            if len(tablas) > 1:
                tk.Label(self.rejilla, text=t['jornada']['nombre'], font=negrita, bg=BLANCO).grid(
                    row=fila, column=0, sticky='w', pady=(8, 2))
                fila += 1
            for c, (_, nombre) in enumerate(t['dias'], start=1):
                tk.Label(self.rejilla, text=nombre, font=negrita, bg=AZUL, fg='white').grid(
                    row=fila, column=c, padx=1, pady=1, sticky='nsew')
            fila += 1
            for fr, celdas in t['filas']:
                tk.Label(self.rejilla, text=f"{fr['inicio']}\n{fr['fin']}", bg=BLANCO, fg='#555', font=chica).grid(
                    row=fila, column=0, padx=(0, 2))
                if fr['descanso'] and not any(celdas):
                    tk.Label(self.rejilla, text=fr.get('etiqueta') or 'Descanso', bg=GRIS, fg='#888', font=chica).grid(
                        row=fila, column=1, columnspan=len(t['dias']), sticky='nsew', padx=1, pady=1)
                elif fr['descanso']:
                    for c, xs in enumerate(celdas, start=1):
                        texto = '\n'.join(f"{x['titulo']}" for x in xs) or (fr.get('etiqueta') or 'Descanso')
                        tk.Label(self.rejilla, text=texto, bg=TURNO if xs else GRIS, fg='#0f172a' if xs else '#888',
                                 font=chica).grid(row=fila, column=c, sticky='nsew', padx=1, pady=1)
                else:
                    for c, ((dia, _), xs) in enumerate(zip(t['dias'], celdas), start=1):
                        celda = tk.Frame(self.rejilla, bg=GRIS if not xs else BLANCO, width=int(110 * z), height=int(50 * z),
                                         highlightthickness=1, highlightbackground='#e2e8f0')
                        celda.grid(row=fila, column=c, padx=1, pady=1, sticky='nsew')
                        celda.grid_propagate(False)
                        celda.pack_propagate(False)
                        celda.destino = ('celda', dia, fr['id'], self)
                        celda.bind('<Button-1>', lambda e, d=celda.destino: app.tocar_celda(d))
                        self.celdas.append((celda, celda.destino))
                        for x in xs:
                            color = (REUNION if x.get('reunion') else ACTIVIDAD if x.get('actividad')
                                     else FIJA if x['fijada'] else SUELTA)
                            if x.get('i') is not None and not x.get('reunion') and not x.get('actividad'):
                                color = self.color_de(alt['sesiones'][x['i']]['asignacion']) or color
                            texto = ('🔒 ' if x.get('i') is not None and x['fijada'] else '') + f"{x['titulo']}\n{x['sub']}"
                            datos = {'tipo': 'puesta', 'i': x['i'], 'vista': self} if x.get('i') is not None else None
                            if alt.get('vivo'):
                                datos = None                      # mientras genera, solo se mira
                            app._ficha(celda, texto, color, datos, z).pack(fill='both', expand=True, padx=1, pady=1)
                fila += 1


def nombre_grado(g):
    if g is None:
        return 'Sin grado'
    return {-2: 'Prejardín', -1: 'Jardín', 0: 'Transición'}.get(g, f'Grado {g}')


def main():
    App().mainloop()


if __name__ == '__main__':
    multiprocessing.freeze_support()           # necesario en el .exe (PyInstaller) para el proceso del cálculo
    main()
