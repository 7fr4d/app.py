code = '''from datetime import datetime
import sqlite3
from pathlib import Path
from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView

EVENTOS = [("Entrada","entrada"),("Saída para almoço","saida_almoco"),
           ("Regresso do almoço","regresso_almoco"),("Saída","saida")]

class SistemaPonto(App):
    def build(self):
        self.title = "Meu Ponto"
        self.db = sqlite3.connect(str(Path(self.user_data_dir) / "ponto.db"))
        self.db.execute("""CREATE TABLE IF NOT EXISTS registos
            (id INTEGER PRIMARY KEY, data TEXT, hora TEXT, tipo TEXT, observacao TEXT)""")
        self.db.commit()
        raiz = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
        raiz.add_widget(Label(text="[b]MEU REGISTO DE PONTO[/b]", markup=True,
                              font_size="22sp", size_hint_y=None, height=dp(42)))
        self.relogio = Label(size_hint_y=None, height=dp(30))
        raiz.add_widget(self.relogio)
        self.atualizar_relogio()
        raiz.add_widget(Label(text="Observações (opcional):",
                              size_hint_y=None, height=dp(26)))
        self.obs = TextInput(hint_text="Escreva uma observação...", multiline=True,
                             size_hint_y=None, height=dp(75))
        raiz.add_widget(self.obs)
        self.msg = Label(text="Escolha o tipo de registo.",
                         size_hint_y=None, height=dp(40))
        raiz.add_widget(self.msg)
        for nome, tipo in EVENTOS:
            b = Button(text=nome, size_hint_y=None, height=dp(48))
            b.bind(on_release=lambda _, t=tipo: self.registar(t))
            raiz.add_widget(b)
        raiz.add_widget(Label(text="[b]Histórico recente[/b]", markup=True,
                              size_hint_y=None, height=dp(30)))
        scroll = ScrollView()
        self.lista = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(5))
        self.lista.bind(minimum_height=self.lista.setter("height"))
        scroll.add_widget(self.lista)
        raiz.add_widget(scroll)
        b = Button(text="Atualizar histórico", size_hint_y=None, height=dp(42))
        b.bind(on_release=lambda *_: self.atualizar_historico())
        raiz.add_widget(b)
        self.atualizar_historico()
        return raiz

    def atualizar_relogio(self):
        self.relogio.text = datetime.now().strftime("%d/%m/%Y | %H:%M:%S")

    def registar(self, tipo):
        agora = datetime.now()
        data, hora = agora.strftime("%Y-%m-%d"), agora.strftime("%H:%M:%S")
        existe = self.db.execute("SELECT id FROM registos WHERE data=? AND tipo=?",
                                 (data, tipo)).fetchone()
        if existe:
            self.msg.text = "Este tipo de registo já foi feito hoje."
            return
        self.db.execute("INSERT INTO registos (data,hora,tipo,observacao) VALUES (?,?,?,?)",
                        (data, hora, tipo, self.obs.text.strip()))
        self.db.commit()
        self.obs.text = ""
        self.msg.text = f"Registo efetuado às {hora}."
        self.atualizar_historico()

    def atualizar_historico(self):
        self.lista.clear_widgets()
        nomes = dict((tipo, nome) for nome, tipo in EVENTOS)
        rows = self.db.execute(
            "SELECT data,hora,tipo,observacao FROM registos ORDER BY data DESC,hora DESC LIMIT 100"
        ).fetchall()
        if not rows:
            rows = []
            self.lista.add_widget(Label(text="Ainda não existem registos.",
                                        size_hint_y=None, height=dp(35)))
        for data, hora, tipo, obs in rows:
            texto = f"{data} | {hora} | {nomes.get(tipo,tipo)}"
            if obs:
                texto += f"\\nObservação: {obs}"
            self.lista.add_widget(Label(text=texto, size_hint_y=None,
                                        height=dp(58 if obs else 35), halign="left"))

    def on_stop(self):
        self.db.close()

if __name__ == "__main__":
    SistemaPonto().run()
'''
path = "/mnt/data/sistema_ponto_corrigido.py"
with open(path, "w", encoding="utf-8") as f:
    f.write(code)
print(path)
