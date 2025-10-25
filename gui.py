import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.camera import Camera
from kivy.config import Config
from kivy.graphics import Color, Rectangle
from main import procesar_imagen_qr
import cv2
from PIL import Image as PILImage
import numpy as np
import tempfile

# Configurar tamaño base 
Config.set('graphics', 'width', '480')
Config.set('graphics', 'height', '900')
Config.set('graphics', 'resizable', True)
kivy.require('2.2.0')


class QRAppGUI(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", spacing=10, padding=15, **kwargs)

        with self.canvas.before:
            Color(255, 255, 255, 1)
            self.bg = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_bg, pos=self._update_bg)

        # ---------- ENCABEZADO ----------
        header = BoxLayout(orientation="vertical", size_hint_y=None, height=200, padding=(10, 5), spacing=10)
        header.add_widget(Label(
            text="Lector QR Automático",
            font_size='26sp',
            bold=True,
            color=(0, 0, 0, 1),
            size_hint_y=None,
            height=50
        ))

        self.usuario_input = TextInput(
            hint_text="Usuario",
            multiline=False,
            font_size='18sp',
            size_hint_y=None,
            height=45,
            background_color=(1, 1, 1, 0.15),
            foreground_color=(0, 0, 0, 1),
            cursor_color=(0, 0, 0, 1)
        )
        header.add_widget(self.usuario_input)

        self.barco_input = TextInput(
            hint_text="Barco",
            multiline=False,
            font_size='18sp',
            size_hint_y=None,
            height=45,
            background_color=(1, 1, 1, 0.15),
            foreground_color=(0, 0, 0, 1),
            cursor_color=(0, 0, 0, 1)
        )
        header.add_widget(self.barco_input)
        self.add_widget(header)

        # ---------- CÁMARA ----------
        self.camara = self.obtener_camara_disponible()
        self.camara.size_hint_y = 0.9 
        self.camara.allow_stretch = True
        self.camara.keep_ratio = True
        self.add_widget(self.camara)

        # ---------- BOTÓN INFERIOR ----------
        self.btn = Button(
            text="Procesar QR",
            font_size='22sp',
            size_hint_y=None,
            height=40,
            background_color=(0, 0, 0, 1),
            color=(1, 1, 1, 1),
            bold=True
        )
        self.btn.bind(on_press=self.procesar)
        self.add_widget(self.btn)

        # ---------- RESULTADO ----------
        self.result_label = Label(
            text="",
            font_size='16sp',
            color=(0, 0, 0, 1),
            halign="center",
            valign="middle"
        )
        self.add_widget(self.result_label)

    def _update_bg(self, *args):
        self.bg.size = self.size
        self.bg.pos = self.pos

    def obtener_camara_disponible(self, cam_index=0, resolution=(1280, 720)):
        print("Buscando cámara disponible...")
        cap = cv2.VideoCapture(cam_index)
        if cap.isOpened():
            cap.release()
            print(f"Cámara encontrada en índice {cam_index}")
            cam = Camera(index=cam_index, resolution=resolution, play=True)
        else:
            print(f"No se pudo abrir la cámara {cam_index}, usando la integrada (0).")
            cam = Camera(index=0, resolution=resolution, play=True)
        return cam

    def procesar(self, instance):
        usuario = self.usuario_input.text.strip()
        barco = self.barco_input.text.strip()

        if not usuario or not barco:
            self.result_label.text = "Completa usuario y barco."
            return

        texture = self.camara.texture
        if not texture:
            self.result_label.text = "No se pudo capturar imagen de la cámara."
            return

        arr = np.frombuffer(texture.pixels, np.uint8)
        arr = arr.reshape(texture.height, texture.width, 4)
        image = PILImage.fromarray(arr[:, :, :3])

        with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmpfile:
            image.save(tmpfile.name)
            archivo_imagen = tmpfile.name

        try:
            nombre_excel, ruta_drive = procesar_imagen_qr(archivo_imagen, usuario, barco)
            self.result_label.text = f"Archivo subido:\n{nombre_excel}\nRuta: {ruta_drive}"
        except Exception as e:
            self.result_label.text = f"Error: {str(e)}"


class QRAppMain(App):
    def build(self):
        return QRAppGUI()


if __name__ == "__main__":
    QRAppMain().run()