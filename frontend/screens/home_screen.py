import requests
from kivy.app import App
from kivy.uix.screenmanager import Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.graphics import Color, RoundedRectangle, Ellipse
from kivy.clock import Clock
from kivy.uix.popup import Popup
from kivy.metrics import dp

API_URL = "http://localhost:8000"


def rgba(hex_color, alpha=1):
    h = str(hex_color).lstrip("#")
    r, g, b = tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    return (r, g, b, alpha)


class ColorButton(Button):
    def __init__(self, bg_color="#4A90D9", text_color="#FFFFFF",
                 radius=25, **kwargs):
        super().__init__(**kwargs)
        self.bg_color   = rgba(bg_color)
        self.text_color = rgba(text_color)
        self.radius     = radius
        self.background_color  = (0, 0, 0, 0)
        self.background_normal = ""
        self.color      = self.text_color
        self.font_size  = dp(16)
        self.bold       = True
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.bg_color)
            RoundedRectangle(
                pos=self.pos, size=self.size,
                radius=[self.radius]
            )


class MensajePopup(Popup):
    def __init__(self, titulo, mensaje, color="#4A90D9", **kwargs):
        super().__init__(
            title="", separator_height=0,
            size_hint=(0.85, None), height=dp(220),
            background="", background_color=(0, 0, 0, 0),
            **kwargs
        )
        layout = FloatLayout()
        with layout.canvas.before:
            Color(*rgba(color))
            self._rect = RoundedRectangle(radius=[dp(25)])
        layout.bind(
            pos=lambda w, v: setattr(self._rect, "pos", w.pos),
            size=lambda w, v: setattr(self._rect, "size", w.size),
        )
        layout.add_widget(Label(
            text=titulo, font_size=dp(20), bold=True,
            color=rgba("#FFFFFF"), size_hint=(1, None), height=dp(50),
            pos_hint={"center_x": 0.5, "top": 1},
        ))
        layout.add_widget(Label(
            text=mensaje, font_size=dp(15),
            color=rgba("#FFFFFF"), size_hint=(0.9, None), height=dp(80),
            text_size=(dp(280), None), halign="center",
            pos_hint={"center_x": 0.5, "center_y": 0.42},
        ))
        btn = ColorButton(
            text="OK!", bg_color="#FFFFFF", text_color=color,
            size_hint=(0.5, None), height=dp(44),
            pos_hint={"center_x": 0.5, "y": 0.05},
        )
        btn.bind(on_press=self.dismiss)
        layout.add_widget(btn)
        self.content = layout


# ── Tarjeta de módulo ──────────────────────────────────────
class ModuleCard(FloatLayout):
    def __init__(self, module_data, on_press_cb, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.size      = (dp(160), dp(180))
        self.module    = module_data
        self._cb       = on_press_cb
        self._build()

    def _build(self):
        m       = self.module
        color   = m.get("color_hex", "#4A90D9")
        status  = m.get("status", "locked")
        stars   = m.get("stars", 0)
        name    = m.get("name", "")
        locked  = status == "locked"

        # Fondo de la tarjeta
        bg_color  = color if not locked else "#BDC3C7"
        card_alpha = 1.0 if not locked else 0.6

        with self.canvas.before:
            Color(*rgba(bg_color, card_alpha))
            self._bg = RoundedRectangle(
                pos=self.pos, size=self.size,
                radius=[dp(20)]
            )
        self.bind(
            pos=lambda w, v: setattr(self._bg, "pos", w.pos),
            size=lambda w, v: setattr(self._bg, "size", w.size),
        )

        inner = BoxLayout(
            orientation="vertical",
            padding=[dp(10), dp(12)],
            spacing=dp(6),
            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0}
        )

        # Emoji / icono del módulo
        emoji_map = {
            "primary":   "ROJO\nAZUL\nAMAR",
            "secondary": "NARA\nVERD\nVIOL",
            "tertiary":  "6\nCOLORES",
        }
        emoji_text = emoji_map.get(m.get("emoji", "primary"), "?")

        icon_lbl = Label(
            text="?" if locked else emoji_text,
            font_size=dp(18), bold=True,
            color=rgba("#FFFFFF"),
            size_hint=(1, None), height=dp(55),
            halign="center",
        )
        inner.add_widget(icon_lbl)

        # Nombre del módulo
        inner.add_widget(Label(
            text=name,
            font_size=dp(13), bold=True,
            color=rgba("#FFFFFF"),
            size_hint=(1, None), height=dp(36),
            halign="center",
            text_size=(dp(140), None),
        ))

        # Estrellas
        stars_text = "★" * stars + "☆" * (3 - stars)
        inner.add_widget(Label(
            text=stars_text if not locked else "---",
            font_size=dp(18),
            color=rgba("#F1C40F") if not locked else rgba("#FFFFFF", 0.4),
            size_hint=(1, None), height=dp(25),
            halign="center",
        ))

        # Botón
        if locked:
            btn_text  = "BLOQUEADO"
            btn_color = "#95A5A6"
        elif status == "completed":
            btn_text  = "REPASAR"
            btn_color = "#27AE60"
        elif status == "in_progress":
            btn_text  = "CONTINUAR"
            btn_color = "#F39C12"
        else:
            btn_text  = "COMENZAR"
            btn_color = "#FFFFFF"

        btn = Button(
            text=btn_text,
            font_size=dp(12), bold=True,
            color=rgba(btn_color) if locked else rgba(color),
            background_color=(0, 0, 0, 0),
            background_normal="",
            size_hint=(1, None), height=dp(34),
        )
        with btn.canvas.before:
            Color(*rgba("#FFFFFF", 0.25 if locked else 0.9))
            self._btn_bg = RoundedRectangle(
                pos=btn.pos, size=btn.size,
                radius=[dp(15)]
            )
        btn.bind(
            pos=lambda w, v: setattr(self._btn_bg, "pos", w.pos),
            size=lambda w, v: setattr(self._btn_bg, "size", w.size),
        )
        if not locked:
            btn.bind(on_press=lambda *_: self._cb(self.module))
        inner.add_widget(btn)

        self.add_widget(inner)


# ══════════════════════════════════════════════════════════
#  PANTALLA PRINCIPAL
# ══════════════════════════════════════════════════════════
class HomeScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._modules_data = []
        self._summary      = {}

    def on_enter(self):
        """Se llama cada vez que se muestra esta pantalla."""
        self.clear_widgets()
        self._build_ui()
        Clock.schedule_once(lambda dt: self._cargar_progreso(), 0.3)

    def _build_ui(self):
        app  = App.get_running_app()
        user = app.user_data or {}
        name = user.get("full_name") or user.get("username") or "Amigo"
        first_name = name.split()[0] if name else "Amigo"

        root = FloatLayout()

        # ── Header ────────────────────────────────────────
        header = BoxLayout(
            size_hint=(1, 0.28),
            pos_hint={"top": 1}
        )
        with header.canvas.before:
            Color(*rgba("#4A90D9"))
            self._hrect = RoundedRectangle(
                radius=[0, 0, dp(50), dp(50)]
            )
        header.bind(
            pos=lambda w, v: setattr(self._hrect, "pos", w.pos),
            size=lambda w, v: setattr(self._hrect, "size", w.size),
        )
        header_inner = BoxLayout(
            orientation="vertical",
            padding=[dp(20), dp(20), dp(20), dp(10)],
            spacing=dp(4)
        )

        # Fila superior: saludo + botón salir
        top_row = BoxLayout(
            size_hint=(1, None), height=dp(40),
            spacing=dp(10)
        )
        top_row.add_widget(Label(
            text=f"Hola, {first_name}!",
            font_size=dp(22), bold=True,
            color=rgba("#FFFFFF"),
            halign="left",
            text_size=(dp(250), None),
        ))
        btn_exit = Button(
            text="Salir",
            font_size=dp(13),
            color=rgba("#FFFFFF"),
            background_color=(0, 0, 0, 0),
            background_normal="",
            size_hint=(None, 1),
            width=dp(60)
        )
        btn_exit.bind(on_press=self._cerrar_sesion)
        top_row.add_widget(btn_exit)
        header_inner.add_widget(top_row)

        # Barra de progreso
        self.lbl_progreso = Label(
            text="Cargando tu progreso...",
            font_size=dp(13),
            color=rgba("#D6EAF8"),
            size_hint=(1, None), height=dp(20),
            halign="left",
            text_size=(dp(340), None),
        )
        header_inner.add_widget(self.lbl_progreso)

        prog_row = BoxLayout(
            size_hint=(1, None), height=dp(18),
            spacing=dp(8)
        )
        self.progress_bar = ProgressBar(
            max=100, value=0,
            size_hint=(0.85, 1),
        )
        self.lbl_pct = Label(
            text="0%",
            font_size=dp(13), bold=True,
            color=rgba("#FFFFFF"),
            size_hint=(0.15, 1),
        )
        prog_row.add_widget(self.progress_bar)
        prog_row.add_widget(self.lbl_pct)
        header_inner.add_widget(prog_row)

        # Estrellas totales
        self.lbl_stars = Label(
            text="Estrellas: 0 / 9",
            font_size=dp(14), bold=True,
            color=rgba("#F1C40F"),
            size_hint=(1, None), height=dp(22),
            halign="left",
            text_size=(dp(340), None),
        )
        header_inner.add_widget(self.lbl_stars)
        header.add_widget(header_inner)
        root.add_widget(header)

        # ── Título módulos ─────────────────────────────────
        lbl_title = Label(
            text="Mis modulos de colores",
            font_size=dp(18), bold=True,
            color=rgba("#2C3E50"),
            size_hint=(1, None), height=dp(40),
            pos_hint={"x": 0, "top": 0.72},
            halign="center",
        )
        root.add_widget(lbl_title)

        # ── Área de módulos ────────────────────────────────
        self.modules_area = FloatLayout(
            size_hint=(1, 0.38),
            pos_hint={"x": 0, "y": 0.27}
        )
        self.lbl_loading = Label(
            text="Cargando modulos...",
            font_size=dp(16),
            color=rgba("#BDC3C7"),
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )
        self.modules_area.add_widget(self.lbl_loading)
        root.add_widget(self.modules_area)

        # ── Botones inferiores ─────────────────────────────
        bottom = BoxLayout(
            size_hint=(0.9, None), height=dp(55),
            pos_hint={"center_x": 0.5, "y": 0.03},
            spacing=dp(10)
        )

        btn_progress = ColorButton(
            text="Mi Progreso",
            bg_color="#9B59B6",
            size_hint=(0.5, 1),
        )
        btn_progress.bind(on_press=self._ver_progreso)

        btn_rewards = ColorButton(
            text="Mis Logros",
            bg_color="#F5A623",
            size_hint=(0.5, 1),
        )
        btn_rewards.bind(on_press=self._ver_logros)

        bottom.add_widget(btn_progress)
        bottom.add_widget(btn_rewards)
        root.add_widget(bottom)

        self.add_widget(root)

    def _cargar_progreso(self):
        app     = App.get_running_app()
        user    = app.user_data or {}
        user_id = user.get("user_id")
        if not user_id:
            return
        try:
            resp = requests.get(
                f"{API_URL}/modules/progress/{user_id}",
                timeout=5
            )
            if resp.status_code == 200:
                data = resp.json()
                self._summary     = data
                self._modules_data = data.get("modules", [])
                Clock.schedule_once(
                    lambda dt: self._actualizar_ui(), 0
                )
        except Exception as e:
            print(f"Error cargando progreso: {e}")

    def _actualizar_ui(self):
        s   = self._summary
        pct = s.get("progress_pct", 0)
        stars     = s.get("total_stars", 0)
        completed = s.get("completed_modules", 0)
        total     = s.get("total_modules", 3)

        # Actualizar barra de progreso
        self.progress_bar.value = pct
        self.lbl_pct.text       = f"{pct}%"
        self.lbl_stars.text     = f"Estrellas: {stars} / {total * 3}"
        self.lbl_progreso.text  = (
            f"Completados: {completed} de {total} modulos"
        )

        # Mostrar tarjetas de módulos
        self.modules_area.clear_widgets()
        modules = self._modules_data

        if not modules:
            self.modules_area.add_widget(Label(
                text="No hay modulos disponibles",
                color=rgba("#BDC3C7"),
                pos_hint={"center_x": 0.5, "center_y": 0.5}
            ))
            return

        # Posiciones de las 3 tarjetas
        positions = [
            {"center_x": 0.18, "center_y": 0.5},
            {"center_x": 0.5,  "center_y": 0.5},
            {"center_x": 0.82, "center_y": 0.5},
        ]

        for i, mod in enumerate(modules[:3]):
            if i >= len(positions):
                break
            card = ModuleCard(
                module_data=mod,
                on_press_cb=self._abrir_modulo
            )
            card.pos_hint = positions[i]
            self.modules_area.add_widget(card)

    def _abrir_modulo(self, module_data):
        status = module_data.get("status", "locked")
        name   = module_data.get("name", "")

        if status == "locked":
            MensajePopup(
                titulo="Modulo bloqueado",
                mensaje=f"Primero debes completar\nel modulo anterior",
                color="#E74C3C"
            ).open()
            return

        # Guardar módulo seleccionado
        App.get_running_app().current_module = module_data

        # Iniciar módulo en el backend
        app     = App.get_running_app()
        user_id = app.user_data.get("user_id")
        try:
            requests.post(
                f"{API_URL}/modules/start/{user_id}"
                f"/{module_data['module_id']}",
                timeout=3
            )
        except Exception:
            pass

        MensajePopup(
            titulo=f"Vamos a aprender!",
            mensaje=f"{name}\nPreparate para aprender\nlos colores!",
            color=module_data.get("color_hex", "#4A90D9")
        ).open()

    def _ver_progreso(self, *_):
        s         = self._summary
        completed = s.get("completed_modules", 0)
        total     = s.get("total_modules", 3)
        stars     = s.get("total_stars", 0)
        pct       = s.get("progress_pct", 0)
        MensajePopup(
            titulo="Mi Progreso",
            mensaje=(
                f"Modulos: {completed}/{total}\n"
                f"Estrellas: {stars}/{total*3}\n"
                f"Avance total: {pct}%"
            ),
            color="#9B59B6"
        ).open()

    def _ver_logros(self, *_):
        app     = App.get_running_app()
        user_id = app.user_data.get("user_id")
        try:
            resp = requests.get(
                f"{API_URL}/modules/rewards/{user_id}",
                timeout=3
            )
            if resp.status_code == 200:
                rewards = resp.json()
                if rewards:
                    nombres = "\n".join(
                        r["name"] for r in rewards[:4]
                    )
                    MensajePopup(
                        titulo="Mis Logros",
                        mensaje=nombres,
                        color="#F5A623"
                    ).open()
                else:
                    MensajePopup(
                        titulo="Mis Logros",
                        mensaje="Aun no tienes logros.\nCompleta modulos\npara ganarlos!",
                        color="#F5A623"
                    ).open()
        except Exception:
            MensajePopup(
                titulo="Mis Logros",
                mensaje="Completa modulos\npara ganar logros!",
                color="#F5A623"
            ).open()

    def _cerrar_sesion(self, *_):
        app            = App.get_running_app()
        app.token      = None
        app.user_data  = None
        self.manager.transition = SlideTransition(direction="right")
        self.manager.current    = "login"