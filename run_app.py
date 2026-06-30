from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, SlideTransition
from frontend.screens.login_screen import LoginScreen
from frontend.screens.home_screen import HomeScreen
from frontend.screens.register_screen import RegisterScreen
from frontend.screens.recover_screen import RecoverScreen


class ColorKidsApp(App):
    token          = None
    user_data      = None
    current_module = None

    def build(self):
        self.title = "ColorKids"
        sm = ScreenManager(transition=SlideTransition())
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(RegisterScreen(name="register"))
        sm.add_widget(RecoverScreen(name="recover"))
        return sm


if __name__ == "__main__":
    ColorKidsApp().run()