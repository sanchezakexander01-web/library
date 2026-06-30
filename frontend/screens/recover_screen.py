import requests
from kivy.uix.screenmanager import Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, RoundedRectangle
from kivy.clock import Clock
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.metrics import dp

API_URL = "http://localhost:8000"


def rgba(hex_color, alpha=1):
    h = str(hex_color).lstrip("#")
    r, g, b = tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    return (r, g, b, alpha)


class ColorButton(Button):
    def __init__(self, bg_color="#4A90D9", text_color="#FFFFFF",
                 radius=30, **kwargs):
        super().__init__(**kwargs)
        self.bg_color   = rgba(bg_color)
        self.text_color = rgba(text_color)
        self.radius     = radius
        self.background_color  = (0, 0, 0, 0)
        self.background_normal = ""
        self.color      = self.text_color
        self.font_size  = dp(17)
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


class RoundedInput(TextInput):
    def __init__(self, **kwargs):
        kwargs.setdefault("multiline", False)
        kwargs.setdefault("font_size", dp(17))
        kwargs.setdefault("padding", [dp(20), dp(14)])
        kwargs.setdefault("background_color", (0, 0, 0, 0))
        kwargs.setdefault("foreground_color", rgba("#2C3E50"))
        kwargs.setdefault("cursor_color", rgba("#E74C3C"))
        kwargs.setdefault("hint_text_color", rgba("#BDC3C7"))
        super().__init__(**kwargs)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*rgba("#F8F9FA"))
            RoundedRectangle(
                pos=self.pos, size=self.size,
                radius=[dp(22)]
            )
            Color(*rgba("#E74C3C", 0.35))
            RoundedRectangle(
                pos=(self.x - 2, self.y - 2),
                size=(self.width + 4, self.height + 4),
                radius=[dp(24)]
            )


class MensajePopup(Popup):
    def __init__(self, titulo, mensaje, color="#4A90D9", **kwargs):
        super().__init__(
            title="", separator_height=0,
            size_hint=(0.85, None), height=dp(230),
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
            text=titulo, font_size=dp(21), bold=True,
            color=rgba("#FFFFFF"), size_hint=(1, None), height=dp(50),
            pos_hint={"center_x": 0.5, "top": 1},
        ))
        layout.add_widget(Label(
            text=mensaje, font_size=dp(15),
            color=rgba("#FFFFFF"), size_hint=(0.9, None), height=dp(90),
            text_size=(dp(280), None), halign="center",
            pos_hint={"center_x": 0.5, "center_y": 0.42},
        ))
        btn = ColorButton(
            text="OK!", bg_color="#FFFFFF", text_color=color,
            size_hint=(0.5, None), height=dp(44),
            pos_hint={"center_x": 0.5, "y": 0.06},
        )
        btn.bind(on_press=self.dismiss)
        layout.add_widget(btn)
        self.content = layout


# ══════════════════════════════════════════════════════════
#  PANTALLA RECUPERAR CONTRASEÑA
# ══════════════════════════════════════════════════════════
class RecoverScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._build_ui()

    def _build_ui(self):
        root = FloatLayout()

        # ── Header ────────────────────────────────────────
        header = BoxLayout(
            size_hint=(1, 0.30),
            pos_hint={"top": 1}
        )
        with header.canvas.before:
            Color(*rgba("#E74C3C"))
            self._hrect = RoundedRectangle(
                radius=[0, 0, dp(60), dp(60)]
            )
        header.bind(
            pos=lambda w, v: setattr(self._hrect, "pos", w.pos),
            size=lambda w, v: setattr(self._hrect, "size", w.size),
        )
        header_inner = BoxLayout(
            orientation="vertical",
            padding=[dp(20), dp(25), dp(20), dp(10)],
            spacing=dp(5)
        )
        btn_back = Button(
            text="  Volver",
            font_size=dp(14),
            color=rgba("#FFFFFF"),
            background_color=(0, 0, 0, 0),
            background_normal="",
            size_hint=(None, None),
            size=(dp(90), dp(30)),
            halign="left"
        )
        btn_back.bind(on_press=self.volver)
        header_inner.add_widget(btn_back)
        header_inner.add_widget(Label(
            text="Recuperar cuenta",
            font_size=dp(28), bold=True,
            color=rgba("#FFFFFF"),
            size_hint=(1, None), height=dp(45),
        ))
        header_inner.add_widget(Label(
            text="No te preocupes, te ayudamos",
            font_size=dp(14),
            color=rgba("#FADBD8"),
            size_hint=(1, None), height=dp(25),
        ))
        header.add_widget(header_inner)
        root.add_widget(header)

        # ── Tarjeta del formulario ─────────────────────────
        card = BoxLayout(
            orientation="vertical",
            size_hint=(0.9, None),
            height=dp(480),
            pos_hint={"center_x": 0.5, "y": 0.04},
            padding=[dp(25), dp(25)],
            spacing=dp(15)
        )
        with card.canvas.before:
            Color(1, 1, 1, 1)
            self._card_rect = RoundedRectangle(radius=[dp(30)])
        card.bind(
            pos=lambda w, v: setattr(self._card_rect, "pos", w.pos),
            size=lambda w, v: setattr(self._card_rect, "size", w.size),
        )

        # Icono y texto explicativo
        card.add_widget(Label(
            text="Para recuperar tu contrasena\nnecesitas tu usuario y la\nrespuesta de seguridad",
            font_size=dp(15),
            color=rgba("#7F8C8D"),
            size_hint=(1, None), height=dp(70),
            halign="center",
            text_size=(dp(300), None),
        ))

        # Separador
        sep = BoxLayout(size_hint=(1, None), height=dp(2))
        with sep.canvas:
            Color(*rgba("#FADBD8"))
            RoundedRectangle(pos=sep.pos, size=sep.size)
        sep.bind(
            pos=lambda w, v: self._upd_sep(w),
            size=lambda w, v: self._upd_sep(w),
        )
        self._sep = sep
        card.add_widget(sep)

        # Campo usuario
        card.add_widget(self._label("Tu nombre de usuario"))
        self.inp_username = RoundedInput(
            hint_text="Escribe tu nombre de usuario",
            size_hint=(1, None), height=dp(52),
        )
        card.add_widget(self.inp_username)

        # Campo respuesta de seguridad
        card.add_widget(self._label("Respuesta de seguridad"))
        self.inp_answer = RoundedInput(
            hint_text="Escribe tu respuesta secreta",
            size_hint=(1, None), height=dp(52),
        )
        card.add_widget(self.inp_answer)

        # Nueva contraseña
        card.add_widget(self._label("Nueva contrasena"))
        self.inp_new_pass = RoundedInput(
            hint_text="Minimo 6 caracteres",
            password=True,
            size_hint=(1, None), height=dp(52),
        )
        card.add_widget(self.inp_new_pass)

        # Confirmar nueva contraseña
        card.add_widget(self._label("Confirmar nueva contrasena"))
        self.inp_new_pass2 = RoundedInput(
            hint_text="Repite la nueva contrasena",
            password=True,
            size_hint=(1, None), height=dp(52),
        )
        card.add_widget(self.inp_new_pass2)

        # Botón recuperar
        btn_recover = ColorButton(
            text="Cambiar mi contrasena",
            bg_color="#E74C3C",
            size_hint=(1, None), height=dp(58),
        )
        btn_recover.bind(on_press=self.recuperar)
        card.add_widget(btn_recover)

        root.add_widget(card)
        self.add_widget(root)

    def _upd_sep(self, widget):
        widget.canvas.clear()
        with widget.canvas:
            Color(*rgba("#FADBD8"))
            RoundedRectangle(pos=widget.pos, size=widget.size)

    def _label(self, texto):
        return Label(
            text=texto,
            font_size=dp(14), bold=True,
            color=rgba("#2C3E50"),
            size_hint=(1, None), height=dp(22),
            halign="left",
            text_size=(dp(340), None),
        )

    # ── Recuperar contraseña ───────────────────────────────
    def recuperar(self, *_):
        username  = self.inp_username.text.strip()
        answer    = self.inp_answer.text.strip()
        new_pass  = self.inp_new_pass.text.strip()
        new_pass2 = self.inp_new_pass2.text.strip()

        # Validaciones
        if not username or not answer or not new_pass:
            MensajePopup(
                titulo="Faltan datos",
                mensaje="Debes llenar todos\nlos campos",
                color="#F5A623"
            ).open()
            return

        if len(new_pass) < 6:
            MensajePopup(
                titulo="Contrasena muy corta",
                mensaje="Tu nueva contrasena debe\ntener al menos 6 caracteres",
                color="#F5A623"
            ).open()
            return

        if new_pass != new_pass2:
            MensajePopup(
                titulo="No coinciden",
                mensaje="Las contrasenas nuevas\nno son iguales",
                color="#E74C3C"
            ).open()
            return

        try:
            resp = requests.post(
                f"{API_URL}/auth/recover-password",
                json={
                    "username":     username,
                    "security_answer": answer,
                    "new_password": new_pass,
                },
                timeout=5
            )

            if resp.status_code == 200:
                MensajePopup(
                    titulo="Listo!",
                    mensaje="Tu contrasena fue cambiada.\nYa puedes entrar con\ntu nueva contrasena",
                    color="#27AE60"
                ).open()
                # Limpiar campos
                self.inp_username.text  = ""
                self.inp_answer.text    = ""
                self.inp_new_pass.text  = ""
                self.inp_new_pass2.text = ""
                # Volver al login después de 2.5 segundos
                Clock.schedule_once(lambda dt: self.volver(), 2.5)

            elif resp.status_code == 400:
                MensajePopup(
                    titulo="Datos incorrectos",
                    mensaje="Tu usuario o respuesta\nde seguridad no son correctos",
                    color="#E74C3C"
                ).open()
            else:
                MensajePopup(
                    titulo="Error",
                    mensaje="Algo salio mal.\nIntentalo de nuevo",
                    color="#E74C3C"
                ).open()

        except requests.exceptions.ConnectionError:
            MensajePopup(
                titulo="Sin conexion",
                mensaje="No puedo conectarme.\nRevisa tu internet",
                color="#E74C3C"
            ).open()

    # ── Navegación ─────────────────────────────────────────
    def volver(self, *_):
        self.manager.transition = SlideTransition(direction="right")
        self.manager.current = "login"