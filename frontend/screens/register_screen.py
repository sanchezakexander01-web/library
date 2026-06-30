import cv2
import os
import tempfile
import threading
import requests
import face_recognition
import numpy as np
from kivy.app import App
from kivy.uix.screenmanager import Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.graphics import Color, RoundedRectangle
from kivy.clock import Clock
from kivy.uix.popup import Popup
from kivy.metrics import dp

API_URL = "http://localhost:8000"


def rgba(hex_color, alpha=1):
    h = str(hex_color).lstrip("#")
    r, g, b = tuple(int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    return (r, g, b, alpha)


def cargar_frame_para_dlib(frame):
    """
    Solución definitiva para dlib en Windows con numpy 2.x:
    Guarda el frame como JPG temporal y lo recarga con
    face_recognition.load_image_file() que usa PIL internamente.
    Esto garantiza 100% compatibilidad con dlib.
    """
    tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
    tmp_path = tmp.name
    tmp.close()
    try:
        cv2.imwrite(tmp_path, frame)
        rgb = face_recognition.load_image_file(tmp_path)
        return rgb
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass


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
        kwargs.setdefault("cursor_color", rgba("#4A90D9"))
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
            Color(*rgba("#4A90D9", 0.35))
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


class SeccionLabel(Label):
    def __init__(self, color_hex, **kwargs):
        super().__init__(**kwargs)
        self._color_hex = color_hex
        self.font_size  = dp(15)
        self.bold       = True
        self.color      = rgba("#FFFFFF")
        self.size_hint  = (1, None)
        self.height     = dp(36)
        self.bind(pos=self._draw, size=self._draw)

    def _draw(self, *_):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*rgba(self._color_hex))
            RoundedRectangle(
                pos=self.pos, size=self.size,
                radius=[dp(10)]
            )


# ══════════════════════════════════════════════════════════
#  PANTALLA DE REGISTRO
# ══════════════════════════════════════════════════════════
class RegisterScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.face_encoding_capturado = None
        self._build_ui()

    def _build_ui(self):
        root = FloatLayout()

        # ── Header ────────────────────────────────────────
        header = BoxLayout(
            size_hint=(1, 0.22),
            pos_hint={"top": 1}
        )
        with header.canvas.before:
            Color(*rgba("#9B59B6"))
            self._hrect = RoundedRectangle(
                radius=[0, 0, dp(50), dp(50)]
            )
        header.bind(
            pos=lambda w, v: setattr(self._hrect, "pos", w.pos),
            size=lambda w, v: setattr(self._hrect, "size", w.size),
        )
        header_inner = BoxLayout(
            orientation="vertical",
            padding=[dp(20), dp(15), dp(20), dp(5)],
            spacing=dp(2)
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
            text="Crear mi cuenta",
            font_size=dp(26), bold=True,
            color=rgba("#FFFFFF"),
            size_hint=(1, None), height=dp(40),
        ))
        header_inner.add_widget(Label(
            text="Completa todos los campos",
            font_size=dp(13),
            color=rgba("#E8DAEF"),
            size_hint=(1, None), height=dp(22),
        ))
        header.add_widget(header_inner)
        root.add_widget(header)

        # ── ScrollView con formulario ──────────────────────
        scroll = ScrollView(
            size_hint=(1, 0.80),
            pos_hint={"x": 0, "y": 0},
            do_scroll_x=False
        )
        form = BoxLayout(
            orientation="vertical",
            size_hint=(1, None),
            padding=[dp(25), dp(15)],
            spacing=dp(10)
        )
        form.bind(minimum_height=form.setter("height"))

        # Datos basicos
        form.add_widget(SeccionLabel("#9B59B6", text="  Datos basicos"))
        form.add_widget(self._label("Nombre de usuario"))
        self.inp_username = RoundedInput(
            hint_text="Ej: sofia123",
            size_hint=(1, None), height=dp(50),
        )
        form.add_widget(self.inp_username)
        self.lbl_username_check = Label(
            text="", font_size=dp(13),
            size_hint=(1, None), height=dp(20),
            halign="left", text_size=(dp(320), None),
        )
        form.add_widget(self.lbl_username_check)
        form.add_widget(self._label("Nombre completo"))
        self.inp_fullname = RoundedInput(
            hint_text="Ej: Sofia Garcia",
            size_hint=(1, None), height=dp(50),
        )
        form.add_widget(self.inp_fullname)
        form.add_widget(self._label("Rol"))
        self.inp_role = RoundedInput(
            hint_text="child o tutor",
            text="child",
            size_hint=(1, None), height=dp(50),
        )
        form.add_widget(self.inp_role)

        # Contrasena
        form.add_widget(SeccionLabel("#4A90D9", text="  Contrasena"))
        form.add_widget(self._label("Contrasena"))
        self.inp_pass = RoundedInput(
            hint_text="Minimo 6 caracteres",
            password=True,
            size_hint=(1, None), height=dp(50),
        )
        form.add_widget(self.inp_pass)
        form.add_widget(self._label("Repetir contrasena"))
        self.inp_pass2 = RoundedInput(
            hint_text="Escribe la contrasena de nuevo",
            password=True,
            size_hint=(1, None), height=dp(50),
        )
        form.add_widget(self.inp_pass2)

        # Pregunta de seguridad
        form.add_widget(SeccionLabel(
            "#1ABC9C", text="  Pregunta de seguridad"
        ))
        form.add_widget(self._label("Pregunta"))
        self.inp_question = RoundedInput(
            hint_text="Ej: Cual es tu animal favorito?",
            size_hint=(1, None), height=dp(50),
        )
        form.add_widget(self.inp_question)
        form.add_widget(self._label("Respuesta"))
        self.inp_answer = RoundedInput(
            hint_text="Ej: perro",
            size_hint=(1, None), height=dp(50),
        )
        form.add_widget(self.inp_answer)

        # Reconocimiento facial
        form.add_widget(SeccionLabel(
            "#F5A623", text="  Reconocimiento facial (opcional)"
        ))
        self.lbl_face_status = Label(
            text="No has registrado tu cara todavia",
            font_size=dp(14),
            color=rgba("#888888"),
            size_hint=(1, None), height=dp(30),
            halign="center",
        )
        form.add_widget(self.lbl_face_status)
        btn_face = ColorButton(
            text="Capturar mi cara",
            bg_color="#F5A623",
            size_hint=(1, None), height=dp(52),
        )
        btn_face.bind(on_press=self._capturar_rostro)
        form.add_widget(btn_face)
        form.add_widget(Label(size_hint=(1, None), height=dp(10)))

        btn_reg = ColorButton(
            text="Crear mi cuenta",
            bg_color="#9B59B6",
            size_hint=(1, None), height=dp(58),
        )
        btn_reg.bind(on_press=self.registrar)
        form.add_widget(btn_reg)
        form.add_widget(Label(size_hint=(1, None), height=dp(20)))

        scroll.add_widget(form)
        root.add_widget(scroll)
        self.add_widget(root)

    def _label(self, texto):
        return Label(
            text=texto,
            font_size=dp(14), bold=True,
            color=rgba("#2C3E50"),
            size_hint=(1, None), height=dp(24),
            halign="left",
            text_size=(dp(340), None),
        )

    def _check_username(self):
        username = self.inp_username.text.strip()
        if not username:
            return
        try:
            resp = requests.get(
                f"{API_URL}/auth/check-username/{username}",
                timeout=3
            )
            if resp.json().get("exists"):
                self.lbl_username_check.text  = "  Ese nombre ya existe"
                self.lbl_username_check.color = rgba("#E74C3C")
            else:
                self.lbl_username_check.text  = "  Nombre disponible"
                self.lbl_username_check.color = rgba("#27AE60")
        except Exception:
            pass

    # ── Captura facial ─────────────────────────────────────
    def _capturar_rostro(self, *_):
        MensajePopup(
            titulo="Prepara tu cara",
            mensaje="Voy a abrir la camara.\nMirame de frente y sonrie!",
            color="#F5A623"
        ).open()
        Clock.schedule_once(
            lambda dt: threading.Thread(
                target=self._proceso_facial, daemon=True
            ).start(), 1.5
        )

    def _proceso_facial(self):
        try:
            print("Iniciando captura facial...")
            cap = cv2.VideoCapture(0)
            print(f"Camara abierta: {cap.isOpened()}")

            if not cap.isOpened():
                Clock.schedule_once(
                    lambda dt: self._face_error("No encontre tu camara")
                )
                return

            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

            # Calentar camara
            for _ in range(5):
                cap.read()

            encoding     = None
            intentos     = 0
            max_intentos = 60

            while intentos < max_intentos:
                ret, frame = cap.read()
                if not ret or frame is None:
                    intentos += 1
                    continue

                display = frame.copy()
                cv2.putText(
                    display,
                    f"Mira de frente... {max_intentos - intentos}",
                    (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, (0, 200, 0), 2
                )
                cv2.imshow("ColorKids - Mira aqui!", display)
                cv2.waitKey(50)

                # Cargar via archivo temporal — 100% compatible con dlib
                rgb = cargar_frame_para_dlib(frame)
                print(f"Intento {intentos} | shape:{rgb.shape} dtype:{rgb.dtype}")

                locations = face_recognition.face_locations(
                    rgb, number_of_times_to_upsample=1, model="hog"
                )
                print(f"Caras encontradas: {len(locations)}")

                if locations:
                    encodings = face_recognition.face_encodings(
                        rgb, locations
                    )
                    if encodings:
                        encoding = encodings[0]
                        print("Encoding capturado exitosamente!")
                        cv2.putText(
                            display, "Cara detectada!",
                            (20, 80), cv2.FONT_HERSHEY_SIMPLEX,
                            1.0, (0, 255, 0), 3
                        )
                        cv2.imshow("ColorKids - Mira aqui!", display)
                        cv2.waitKey(1000)
                        break

                intentos += 1

            cap.release()
            cv2.destroyAllWindows()

            if encoding is None:
                print("No se pudo capturar encoding")
                Clock.schedule_once(
                    lambda dt: self._face_error(
                        "No pude detectar tu cara.\n"
                        "Necesitas buena iluminacion\n"
                        "y mirar directo a la camara"
                    )
                )
            else:
                self.face_encoding_capturado = encoding
                Clock.schedule_once(lambda dt: self._face_ok())

        except Exception as ex:
            import traceback
            traceback.print_exc()
            msg = str(ex)
            Clock.schedule_once(
                lambda dt: self._face_error(f"Error: {msg}")
            )

    def _face_ok(self):
        self.lbl_face_status.text  = "Cara registrada correctamente!"
        self.lbl_face_status.color = rgba("#27AE60")
        MensajePopup(
            titulo="Cara registrada!",
            mensaje="Perfecto! Ya guarde tu cara.\nAhora crea tu cuenta.",
            color="#27AE60"
        ).open()

    def _face_error(self, msg):
        MensajePopup(titulo="Ups!", mensaje=msg, color="#E74C3C").open()

    # ── Registrar usuario ──────────────────────────────────
    def registrar(self, *_):
        username  = self.inp_username.text.strip()
        fullname  = self.inp_fullname.text.strip()
        role      = self.inp_role.text.strip() or "child"
        password  = self.inp_pass.text.strip()
        password2 = self.inp_pass2.text.strip()
        question  = self.inp_question.text.strip()
        answer    = self.inp_answer.text.strip()

        if not username or not password or not fullname:
            MensajePopup(
                titulo="Faltan datos",
                mensaje="Debes llenar nombre,\nusuario y contrasena",
                color="#F5A623"
            ).open()
            return

        if len(password) < 6:
            MensajePopup(
                titulo="Contrasena muy corta",
                mensaje="Tu contrasena debe tener\nal menos 6 caracteres",
                color="#F5A623"
            ).open()
            return

        if password != password2:
            MensajePopup(
                titulo="No coinciden",
                mensaje="Escribe la misma contrasena\nen los dos campos",
                color="#E74C3C"
            ).open()
            return

        if not question or not answer:
            MensajePopup(
                titulo="Pregunta de seguridad",
                mensaje="Necesitas una pregunta\ny respuesta de seguridad",
                color="#F5A623"
            ).open()
            return

        try:
            resp = requests.post(
                f"{API_URL}/auth/register",
                json={
                    "username":          username,
                    "password":          password,
                    "full_name":         fullname,
                    "role":              role,
                    "security_question": question,
                    "security_answer":   answer,
                },
                timeout=5
            )

            if resp.status_code == 201:
                data    = resp.json()
                user_id = data["user_id"]

                if self.face_encoding_capturado is not None:
                    try:
                        requests.post(
                            f"{API_URL}/auth/register/face",
                            params={"user_id": user_id},
                            json={
                                "face_encoding":
                                    self.face_encoding_capturado.tolist()
                            },
                            timeout=5
                        )
                        print("Cara registrada en el servidor!")
                    except Exception as ex:
                        print(f"Error registrando cara: {ex}")

                MensajePopup(
                    titulo="Cuenta creada!",
                    mensaje=f"Bienvenido {fullname}!\nYa puedes entrar",
                    color="#9B59B6"
                ).open()
                Clock.schedule_once(lambda dt: self.volver(), 2.5)

            elif resp.status_code == 400:
                MensajePopup(
                    titulo="Usuario repetido",
                    mensaje="Ese nombre ya lo tiene\notra persona",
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

    def volver(self, *_):
        self.manager.transition = SlideTransition(direction="right")
        self.manager.current = "login"