import cv2
import threading
import requests
import face_recognition
import numpy as np
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.image import Image
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.core.window import Window
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.uix.popup import Popup
from kivy.metrics import dp
from kivy.core.text import LabelBase

LabelBase.register(
    name="NotoEmoji",
    fn_regular="frontend/assets/fonts/NotoColorEmoji.ttf"
)
# ── Configuración ──────────────────────────────────────────
API_URL = "http://localhost:8000"
Window.clearcolor = (0.98, 0.97, 1, 1)
Window.size = (400, 750)


# ── Helpers de color ───────────────────────────────────────
def rgba(hex_color, alpha=1):
    h = hex_color.lstrip("#")
    r, g, b = tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    return (r, g, b, alpha)


# ── Widget: Botón redondeado colorido ──────────────────────
class ColorButton(Button):
    def __init__(self, bg_color="#4A90D9", text_color="#FFFFFF",
                 radius=30, **kwargs):
        super().__init__(**kwargs)
        self.bg_color  = rgba(bg_color)
        self.text_color = rgba(text_color)
        self.radius    = radius
        self.background_color = (0, 0, 0, 0)
        self.background_normal = ""
        self.color     = self.text_color
        self.font_size = dp(18)
        self.bold      = True
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.bg_color)
            RoundedRectangle(
                pos=self.pos, size=self.size,
                radius=[self.radius]
            )

    def on_press(self):
        anim = Animation(opacity=0.7, duration=0.1) + \
               Animation(opacity=1.0, duration=0.1)
        anim.start(self)


# ── Widget: Campo de texto redondeado ──────────────────────
class RoundedInput(TextInput):
    def __init__(self, **kwargs):
        kwargs.setdefault("multiline", False)
        kwargs.setdefault("font_size", dp(18))
        kwargs.setdefault("padding", [dp(20), dp(15)])
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault("foreground_color", rgba("#2C3E50"))
        kwargs.setdefault("cursor_color", rgba("#4A90D9"))
        kwargs.setdefault("hint_text_color", rgba("#BDC3C7"))
        super().__init__(**kwargs)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*rgba("#FFFFFF"))
            RoundedRectangle(
                pos=self.pos, size=self.size,
                radius=[dp(25)]
            )
            Color(*rgba("#4A90D9", 0.4))
            RoundedRectangle(
                pos=(self.x - 2, self.y - 2),
                size=(self.width + 4, self.height + 4),
                radius=[dp(27)]
            )


# ── Popup: Mensaje animado ─────────────────────────────────
class MensajePopup(Popup):
    def __init__(self, titulo, mensaje, color="#4A90D9", **kwargs):
        super().__init__(
            title="",
            separator_height=0,
            size_hint=(0.85, None),
            height=dp(220),
            background="",
            background_color=(0, 0, 0, 0),
            **kwargs
        )
        layout = FloatLayout()
        with layout.canvas.before:
            Color(*rgba(color))
            self._rect = RoundedRectangle(radius=[dp(25)])
        layout.bind(pos=lambda *_: self._update_rect(layout),
                    size=lambda *_: self._update_rect(layout))

        layout.add_widget(Label(
            text=titulo,
            font_size=dp(22),
            bold=True,
            color=rgba("#FFFFFF"),
            size_hint=(1, None),
            height=dp(50),
            pos_hint={"center_x": 0.5, "top": 1},
        ))
        layout.add_widget(Label(
            text=mensaje,
            font_size=dp(16),
            color=rgba("#FFFFFF"),
            size_hint=(0.9, None),
            height=dp(80),
            text_size=(dp(280), None),
            halign="center",
            pos_hint={"center_x": 0.5, "center_y": 0.4},
        ))
        btn = ColorButton(
            text="¡Entendido! 👍",
            bg_color="#FFFFFF",
            text_color=color,
            size_hint=(0.6, None),
            height=dp(45),
            pos_hint={"center_x": 0.5, "y": 0.05},
        )
        btn.bind(on_press=self.dismiss)
        layout.add_widget(btn)
        self.content = layout

    def _update_rect(self, layout):
        self._rect.pos  = layout.pos
        self._rect.size = layout.size


# ══════════════════════════════════════════════════════════
#  PANTALLA DE LOGIN
# ══════════════════════════════════════════════════════════
class LoginScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._build_ui()

    def _build_ui(self):
        root = FloatLayout()

        # ── Fondo degradado superior ───────────────────────
        header = BoxLayout(
            size_hint=(1, 0.38),
            pos_hint={"top": 1}
        )
        with header.canvas.before:
            Color(*rgba("#4A90D9"))
            self._header_rect = RoundedRectangle(
                radius=[0, 0, dp(60), dp(60)]
            )
        header.bind(
            pos=lambda *_: setattr(
                self._header_rect, "pos", header.pos),
            size=lambda *_: setattr(
                self._header_rect, "size", header.size),
        )

        # Logo y título
        header_inner = BoxLayout(
            orientation="vertical",
            padding=[dp(20), dp(30), dp(20), dp(10)],
            spacing=dp(5)
        )
        header_inner.add_widget(Label(
            text="🎨",
            font_size=dp(60),
            size_hint=(1, None),
            height=dp(80),
        ))
        header_inner.add_widget(Label(
            text="ColorKids",
            font_size=dp(36),
            bold=True,
            color=rgba("#FFFFFF"),
            size_hint=(1, None),
            height=dp(50),
        ))
        header_inner.add_widget(Label(
            text="¡Aprende los colores jugando!",
            font_size=dp(14),
            color=rgba("#D6EAF8"),
            size_hint=(1, None),
            height=dp(25),
        ))
        header.add_widget(header_inner)
        root.add_widget(header)

        # ── Tarjeta blanca con formulario ──────────────────
        card = BoxLayout(
            orientation="vertical",
            size_hint=(0.9, 0.67),
            pos_hint={"center_x": 0.5, "y": 0.02},
            padding=[dp(25), dp(20)],
            spacing=dp(12)
        )
        with card.canvas.before:
            Color(1, 1, 1, 1)
            self._card_rect = RoundedRectangle(radius=[dp(30)])
        card.bind(
            pos=lambda *_: setattr(self._card_rect, "pos", card.pos),
            size=lambda *_: setattr(self._card_rect, "size", card.size),
        )

        # Botón reconocimiento facial
        btn_face = ColorButton(
            text="📸  ¡Entrar con mi cara!",
            bg_color="#F5A623",
            size_hint=(1, None),
            height=dp(58),
        )
        btn_face.bind(on_press=self.login_facial)
        card.add_widget(btn_face)

        # Separador
        sep = BoxLayout(size_hint=(1, None), height=dp(30))
        with sep.canvas:
            Color(*rgba("#BDC3C7", 0.5))
            Rectangle(
                pos=(sep.x + dp(20), sep.y + dp(14)),
                size=(dp(100), dp(1))
            )
            Rectangle(
                pos=(sep.x + dp(190), sep.y + dp(14)),
                size=(dp(100), dp(1))
            )
        sep.add_widget(Label(
            text="o ingresa con tu nombre",
            font_size=dp(12),
            color=rgba("#BDC3C7"),
            halign="center"
        ))
        card.add_widget(sep)

        # Campo usuario
        card.add_widget(Label(
            text="👤  Tu nombre",
            font_size=dp(14),
            bold=True,
            color=rgba("#2C3E50"),
            size_hint=(1, None),
            height=dp(22),
            halign="left",
            text_size=(dp(300), None),
        ))
        self.inp_user = RoundedInput(
            hint_text="Escribe tu nombre aquí...",
            size_hint=(1, None),
            height=dp(52),
        )
        card.add_widget(self.inp_user)

        # Campo contraseña
        card.add_widget(Label(
            text="🔒  Tu contraseña",
            font_size=dp(14),
            bold=True,
            color=rgba("#2C3E50"),
            size_hint=(1, None),
            height=dp(22),
            halign="left",
            text_size=(dp(300), None),
        ))
        self.inp_pass = RoundedInput(
            hint_text="Escribe tu contraseña...",
            password=True,
            size_hint=(1, None),
            height=dp(52),
        )
        card.add_widget(self.inp_pass)

        # Botón entrar
        btn_login = ColorButton(
            text="🚀  ¡Entrar!",
            bg_color="#7ED321",
            size_hint=(1, None),
            height=dp(58),
        )
        btn_login.bind(on_press=self.login_password)
        card.add_widget(btn_login)

        # Botones secundarios
        btns_row = BoxLayout(
            size_hint=(1, None),
            height=dp(45),
            spacing=dp(10)
        )
        btn_reg = ColorButton(
            text="📝 Registrarme",
            bg_color="#9B59B6",
            size_hint=(0.5, 1),
        )
        btn_reg.bind(on_press=self.ir_registro)
        btn_forgot = ColorButton(
            text="🔑 Olvidé",
            bg_color="#E74C3C",
            size_hint=(0.5, 1),
        )
        btn_forgot.bind(on_press=self.ir_recuperar)
        btns_row.add_widget(btn_reg)
        btns_row.add_widget(btn_forgot)
        card.add_widget(btns_row)

        root.add_widget(card)
        self.add_widget(root)

    # ── Acciones ───────────────────────────────────────────
    def login_password(self, *_):
        username = self.inp_user.text.strip()
        password = self.inp_pass.text.strip()

        if not username or not password:
            MensajePopup(
                titulo="¡Espera! ✋",
                mensaje="Debes escribir tu nombre\ny tu contraseña",
                color="#F5A623"
            ).open()
            return

        try:
            resp = requests.post(
                f"{API_URL}/auth/login",
                json={"username": username, "password": password},
                timeout=5
            )
            if resp.status_code == 200:
                data = resp.json()
                App.get_running_app().token    = data["access_token"]
                App.get_running_app().user_data = data["user"]
                MensajePopup(
                    titulo=f"¡Hola {data['user']['full_name'] or username}! 🎉",
                    mensaje="¡Bienvenido a ColorKids!\n¡Vamos a aprender colores!",
                    color="#7ED321"
                ).open()
                Clock.schedule_once(
                    lambda dt: self._ir_home(), 2.5
                )
            elif resp.status_code == 401:
                MensajePopup(
                    titulo="¡Ups! 😅",
                    mensaje="Tu nombre o contraseña\nno son correctos",
                    color="#E74C3C"
                ).open()
            elif resp.status_code == 429:
                MensajePopup(
                    titulo="¡Alto! 🛑",
                    mensaje="Demasiados intentos.\nEspera 5 minutos",
                    color="#E74C3C"
                ).open()
        except requests.exceptions.ConnectionError:
            MensajePopup(
                titulo="Sin conexión 📡",
                mensaje="No puedo conectarme.\nRevisa tu internet",
                color="#E74C3C"
            ).open()

    def login_facial(self, *_):
        MensajePopup(
            titulo="📸 ¡Prepárate!",
            mensaje="Voy a abrir la cámara.\n¡Sonríe! 😊",
            color="#F5A623"
        ).open()
        Clock.schedule_once(lambda dt: self._capturar_rostro(), 1.5)

    def _capturar_rostro(self):
        threading.Thread(
            target=self._proceso_facial, daemon=True
        ).start()

    def _proceso_facial(self):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            Clock.schedule_once(lambda dt: MensajePopup(
                titulo="Sin cámara 📷",
                mensaje="No encontré tu cámara.\nUsa usuario y contraseña",
                color="#E74C3C"
            ).open())
            return

        encoding = None
        intentos = 0
        while intentos < 30:
            ret, frame = cap.read()
            if not ret:
                break
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            locations = face_recognition.face_locations(rgb)
            if locations:
                encodings = face_recognition.face_encodings(rgb, locations)
                if encodings:
                    encoding = encodings[0]
                    break
            cv2.imshow("ColorKids - Mira aqui! 😊", frame)
            cv2.waitKey(100)
            intentos += 1

        cap.release()
        cv2.destroyAllWindows()

        if encoding is None:
            Clock.schedule_once(lambda dt: MensajePopup(
                titulo="No te vi 😕",
                mensaje="No pude ver tu cara.\nIntenta de nuevo",
                color="#F5A623"
            ).open())
            return

        try:
            resp = requests.post(
                f"{API_URL}/auth/login/face",
                json={"face_encoding": encoding.tolist()},
                timeout=10
            )
            if resp.status_code == 200:
                data = resp.json()
                App.get_running_app().token     = data["access_token"]
                App.get_running_app().user_data  = data["user"]
                Clock.schedule_once(lambda dt: MensajePopup(
                    titulo=f"¡Te reconocí! 🎉",
                    mensaje=f"¡Hola {data['user']['full_name']}!\n¡Bienvenido!",
                    color="#7ED321"
                ).open())
                Clock.schedule_once(lambda dt: self._ir_home(), 3)
            else:
                Clock.schedule_once(lambda dt: MensajePopup(
                    titulo="No te conozco 🤔",
                    mensaje="No encontré tu cara.\nUsa usuario y contraseña",
                    color="#E74C3C"
                ).open())
        except Exception as e:
            Clock.schedule_once(lambda dt: MensajePopup(
                titulo="Error 😕",
                mensaje="Algo salió mal.\nIntenta con contraseña",
                color="#E74C3C"
            ).open())

    def _ir_home(self):
        self.manager.transition = SlideTransition(direction="left")
        self.manager.current = "home"

    def ir_registro(self, *_):
        self.manager.transition = SlideTransition(direction="left")
        self.manager.current = "register"

    def ir_recuperar(self, *_):
        self.manager.transition = SlideTransition(direction="left")
        self.manager.current = "recover"