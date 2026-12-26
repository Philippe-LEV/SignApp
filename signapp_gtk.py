#!/usr/bin/env python3
# SignApp 1.0 - Copyright (c) 2026 Philippe LEVEQUE - Licence MIT - Créé avec l'aide de Claude AI
import os, shutil, subprocess, sys
from pathlib import Path
import base64, hashlib, json
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk, GLib

APP_ID = "io.github.philippeleveque.SignApp"

def find_openssl():
    # OpenSSL embarqué dans l'exécutable en priorité
    bundle = getattr(sys, "_MEIPASS", None)
    candidates = [bundle and Path(bundle) / "openssl.exe", shutil.which("openssl")]
    for var in ("ProgramFiles", "LOCALAPPDATA"):
        base = os.environ.get(var)
        if base:
            sub = "Programs/Git" if var == "LOCALAPPDATA" else "Git"
            candidates.append(Path(base) / sub / "usr/bin/openssl.exe")
    return next((str(c) for c in candidates if c and Path(c).is_file()), None)

def openssl(*args, password=None):
    data = None if password is None else (password + "\n").encode("utf-8")
    return subprocess.run([find_openssl(), *args], input=data, capture_output=True,
                          creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

def sign(package, key, public, password):
    """Signe puis vérifie. Renvoie le chemin du .sig ou lève ValueError."""
    target, temp = Path(f"{package}.sig"), Path(f"{package}.sig.tmp")
    try:
        if openssl("dgst", "-sha256", "-sign", key, "-passin", "stdin", "-out", str(temp), package,
                   password=password).returncode:
            raise ValueError("Signature impossible : vérifiez la phrase de passe et la clé privée.")
        if openssl("dgst", "-sha256", "-verify", public, "-signature", str(temp), package).returncode:
            raise ValueError("La clé publique ne correspond pas à la clé privée.")
        temp.replace(target)
        return target
    finally:
        temp.unlink(missing_ok=True)

LOGO = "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"

def create_keys(folder, password):
    """Crée une paire RSA 3072 bits, clé privée chiffrée. N'écrase jamais une clé."""
    key, public = Path(folder) / "cle-privee.pem", Path(folder) / "cle-publique.pem"
    if key.exists() or public.exists():
        raise ValueError("Des clés existent déjà dans ce dossier. Choisissez-en un autre.")
    if openssl("genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:3072", "-aes-256-cbc",
               "-pass", "stdin", "-out", str(key), password=password).returncode or \
       openssl("pkey", "-in", str(key), "-passin", "stdin", "-pubout", "-out", str(public),
               password=password).returncode:
        raise ValueError("La création des clés a échoué.")
    return key, public

def app_dir():
    """Dossier de l'application, ou ~/SignApp s'il est en lecture seule."""
    here = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
    if os.access(here, os.W_OK) and not str(here).startswith("/usr"):
        return here
    home = Path.home() / "SignApp"
    home.mkdir(exist_ok=True)
    return home

def make_keys(base, name, password):
    """Crée le dossier « name » dans base, puis la paire de clés dedans."""
    name = name.strip()
    if not name or name.strip(".") == "" or any(c in '<>:"/\\|?*' for c in name):
        raise ValueError("Indiquez un nom de dossier valide, sans / \\ : * ? \" < > |")
    if len(password) < 8:
        raise ValueError("La phrase de passe doit compter au moins 8 caractères.")
    folder = Path(base) / name
    if folder.exists():
        raise ValueError("Ce dossier existe déjà. Choisissez un autre nom.")
    folder.mkdir()
    try:
        create_keys(folder, password)
    except (ValueError, OSError):
        for f in folder.iterdir():
            f.unlink()
        folder.rmdir()
        raise
    return folder

def find_keys(folder):
    """Renvoie (clé privée, clé publique), ou None pour celle qui manque."""
    paths = (Path(folder) / "cle-privee.pem", Path(folder) / "cle-publique.pem")
    return tuple(str(p) if p.is_file() else None for p in paths)

VAULT = app_dir() / "signapp_coffre.json"
# anciens emplacements du coffre, repris automatiquement
OLD_VAULTS = [Path.home() / ".signapp_coffre.json", Path.home() / ".signature_facile_coffre.json"]
for old in OLD_VAULTS:
    if old.is_file() and not VAULT.exists():
        shutil.move(old, VAULT)

def reset_vault():
    """Efface le coffre : mot de passe maître et phrases enregistrées. Les clés restent."""
    for path in (VAULT, *OLD_VAULTS, VAULT.with_suffix(".tmp")):
        path.unlink(missing_ok=True)

class Vault:
    """Phrases de passe chiffrées. Le mot de passe maître n'est jamais enregistré."""
    def __init__(self, master):
        try:
            from cryptography.fernet import Fernet, InvalidToken
        except ImportError:
            raise ValueError("Module « cryptography » manquant : installez-le (voir la page GitHub).")
        saved = json.loads(VAULT.read_text(encoding="utf-8")) if VAULT.is_file() else None
        if not saved and len(master) < 12:
            raise ValueError("Le mot de passe maître doit compter au moins 12 caractères.")
        self.salt = bytes.fromhex(saved["salt"]) if saved else os.urandom(16)
        key = hashlib.scrypt(master.encode(), salt=self.salt, n=2**15, r=8, p=1, maxmem=2**26, dklen=32)
        self.box = Fernet(base64.urlsafe_b64encode(key))
        try:
            self.items = json.loads(self.box.decrypt(saved["data"].encode())) if saved else {}
        except InvalidToken:
            raise ValueError("Mot de passe maître incorrect.")
        if not saved:
            self.save()

    def save(self):
        data = self.box.encrypt(json.dumps(self.items).encode()).decode()
        temp = VAULT.with_suffix(".tmp")
        temp.touch(mode=0o600)
        temp.write_text(json.dumps({"salt": self.salt.hex(), "data": data}), encoding="utf-8")
        temp.replace(VAULT)

    def add(self, folder, password):
        key = find_keys(folder)[0]
        if not key or openssl("pkey", "-in", key, "-passin", "stdin", "-noout", password=password).returncode:
            raise ValueError("Cette phrase de passe n'ouvre pas la clé privée de ce dossier.")
        self.items[str(folder)] = password
        self.save()

    def remove(self, folder):
        del self.items[folder]
        self.save()

ABOUT = """SignApp 1.0
© 2026 Philippe LEVEQUE
Licence MIT
Avec l’aide de Claude AI
https://github.com/Philippe-LEV/SignApp"""

FIELDS = (("package", "Fichier à signer"), ("folder", "Dossier des clés"))

class Window(Adw.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="SignApp", default_width=760, default_height=480)
        self.paths, self.rows = {}, {}
        stack = Gtk.Stack(hexpand=True, vexpand=True)

        files = Adw.PreferencesGroup(title="Fichiers")
        for name, title in FIELDS:
            row = Adw.ActionRow(title=title, subtitle="Aucun fichier")
            button = Gtk.Button(label="Choisir…", valign=Gtk.Align.CENTER)
            button.connect("clicked", self.on_choose, name)
            row.add_suffix(button); files.add(row); self.rows[name] = row
        secret = Adw.PreferencesGroup()
        self.password = Adw.PasswordEntryRow(title="Phrase de passe")
        self.password.connect("entry-activated", self.on_sign)
        secret.add(self.password)
        self.add_page(stack, "sign", "Signer", [files, secret], "Signer et vérifier", self.on_sign)

        keys = Adw.PreferencesGroup(title="Nouvelles clés RSA 3072 bits",
                                    description="Sauvegardez la clé privée et ne la publiez jamais.")
        self.first = Adw.PasswordEntryRow(title="Phrase de passe (8 caractères minimum)")
        self.second = Adw.PasswordEntryRow(title="Confirmation")
        self.name = Adw.EntryRow(title="Nom du dossier")
        keys.add(self.name); keys.add(self.first); keys.add(self.second)
        self.add_page(stack, "keys", "Mes clés", [keys], "Créer les clés", self.on_new_keys)

        self.vault = None
        self.vault_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18,
                                 margin_top=24, margin_bottom=24, margin_start=12, margin_end=12)
        stack.add_titled(Gtk.ScrolledWindow(child=Adw.Clamp(child=self.vault_box)), "vault", "Mes mots de passe")
        self.stack = stack

        about = Adw.PreferencesGroup(title="SignApp 1.0",
                                     description="© 2026 Philippe LEVEQUE\nLicence MIT\nAvec l’aide de Claude AI\nhttps://github.com/Philippe-LEV/SignApp")
        self.add_page(stack, "about", "À propos", [about])

        split = Adw.NavigationSplitView()
        for setter, title, child in ((split.set_sidebar, "SignApp", Gtk.StackSidebar(stack=stack)),
                                     (split.set_content, "", stack)):
            view = Adw.ToolbarView(content=child)
            view.add_top_bar(Adw.HeaderBar())
            setter(Adw.NavigationPage(title=title or "Signature", child=view))
        self.toasts = Adw.ToastOverlay(child=split)
        self.set_content(self.toasts)
        self.load_folder(app_dir())
        self.render_vault()

    def add_page(self, stack, name, title, groups, label=None, action=None):
        page = Adw.PreferencesPage()
        for group in groups:
            page.add(group)
        if label:
            group = Adw.PreferencesGroup()
            button = Gtk.Button(label=label, halign=Gtk.Align.CENTER, css_classes=["suggested-action", "pill"])
            button.connect("clicked", action)
            group.add(button); page.add(group)
        stack.add_titled(page, name, title)

    def say(self, text):
        dialog = Adw.MessageDialog(transient_for=self, heading="SignApp", body=text)
        dialog.add_response("ok", "OK")
        dialog.present()

    def set_path(self, name, path):
        self.paths[name] = path
        self.rows[name].set_subtitle(GLib.markup_escape_text(path) if path else "Aucun fichier")

    def render_vault(self):
        while child := self.vault_box.get_first_child():
            self.vault_box.remove(child)
        def button(label, action, *args, **kw):
            b = Gtk.Button(label=label, valign=Gtk.Align.CENTER, **kw)
            b.connect("clicked", lambda _b: action(*args))
            return b
        group = Adw.PreferencesGroup()
        self.vault_box.append(group)
        if self.vault is None:
            new = not VAULT.is_file()
            group.set_title("Créer le coffre" if new else "Coffre verrouillé")
            if new:
                group.set_description("12 caractères minimum. Si le mot de passe est oublié, les phrases sont perdues.")
            master = Adw.PasswordEntryRow(title="Mot de passe maître"); group.add(master)
            confirm = Adw.PasswordEntryRow(title="Confirmation") if new else None
            if confirm:
                group.add(confirm)
            def unlock(*_):
                if confirm and confirm.get_text() != master.get_text():
                    return self.say("Les deux saisies diffèrent.")
                try:
                    self.vault = Vault(master.get_text())
                except (ValueError, OSError, KeyError) as e:
                    return self.say(str(e))
                self.render_vault()
            master.connect("entry-activated", unlock)
            self.vault_box.append(button("Déverrouiller", unlock, halign=Gtk.Align.CENTER))
            if not new:
                self.vault_box.append(button("Réinitialiser le mot de passe maître", self.reset,
                                             halign=Gtk.Align.CENTER, css_classes=["destructive-action"]))
            return
        folder = self.paths.get("folder", "")
        group.set_title("Ajouter pour le dossier : " + GLib.markup_escape_text(Path(folder).name))
        phrase = Adw.PasswordEntryRow(title="Phrase de passe"); group.add(phrase)
        def store():
            try:
                self.vault.add(folder, phrase.get_text())
            except (ValueError, OSError) as e:
                return self.say(str(e))
            self.render_vault()
        self.vault_box.append(button("Enregistrer la phrase", store, halign=Gtk.Align.CENTER))
        saved = Adw.PreferencesGroup(title="Mes dossiers")
        for f in sorted(self.vault.items):
            row = Adw.ActionRow(title=GLib.markup_escape_text(Path(f).name), subtitle=GLib.markup_escape_text(f))
            row.add_suffix(button("Utiliser", self.use, f))
            row.add_suffix(button("Supprimer", self.forget, f))
            saved.add(row)
        self.vault_box.append(saved)
        self.vault_box.append(button("Verrouiller", self.lock, halign=Gtk.Align.CENTER))
        self.vault_box.append(button("Réinitialiser le mot de passe maître", self.reset,
                                     halign=Gtk.Align.CENTER, css_classes=["destructive-action"]))

    def use(self, folder):
        self.load_folder(folder)
        self.password.set_text(self.vault.items[folder])
        self.stack.set_visible_child_name("sign")

    def forget(self, folder):
        dialog = Adw.MessageDialog(transient_for=self, heading="Supprimer cette phrase ?", body=folder)
        dialog.add_response("no", "Annuler"); dialog.add_response("yes", "Supprimer")
        def answer(_d, response):
            if response == "yes":
                self.vault.remove(folder)
                self.render_vault()
        dialog.connect("response", answer)
        dialog.present()

    def reset(self):
        dialog = Adw.MessageDialog(transient_for=self, heading="Réinitialiser le mot de passe ?",
                                   body="Toutes les phrases de passe enregistrées seront effacées. Vos clés sont conservées.")
        dialog.add_response("no", "Annuler"); dialog.add_response("yes", "Tout effacer")
        dialog.set_response_appearance("yes", Adw.ResponseAppearance.DESTRUCTIVE)
        def answer(_d, response):
            if response == "yes":
                try:
                    reset_vault()
                except OSError as e:
                    return self.say(str(e))
                self.lock()
        dialog.connect("response", answer)
        dialog.present()

    def lock(self):
        self.vault = None
        self.password.set_text("")
        self.render_vault()

    def load_folder(self, folder):
        self.set_path("folder", str(folder))
        self.password.set_text("")
        key, public = find_keys(folder)
        self.paths["key"], self.paths["public"] = key, public
        state = "✔ clés privée et publique chargées" if key and public else "aucune paire de clés"
        self.rows["folder"].set_subtitle(GLib.markup_escape_text(f"{folder}\n{state}"))

    def on_choose(self, _button, name):
        def done(dialog, result):
            try:
                if name == "folder":
                    self.load_folder(dialog.select_folder_finish(result).get_path())
                else:
                    self.set_path(name, dialog.open_finish(result).get_path())
            except GLib.Error:
                return
            self.render_vault()
        dialog = Gtk.FileDialog()
        if name == "folder":
            dialog.select_folder(self, None, done)
        else:
            dialog.open(self, None, done)

    def on_sign(self, _widget):
        values = [self.paths.get(name) for name in ("package", "key", "public")]
        password = self.password.get_text()
        if not find_openssl():
            return self.say("OpenSSL introuvable. Installez le paquet openssl.")
        if not all(values) or not password:
            return self.say("Choisissez le fichier et un dossier contenant les clés, puis tapez la phrase de passe.")
        try:
            self.say(f"Signature vérifiée : {sign(*values, password)}")
        except (ValueError, OSError) as e:
            self.say(str(e))
        finally:
            self.password.set_text("")

    def on_new_keys(self, _button):
        if not find_openssl():
            return self.say("OpenSSL introuvable. Installez le paquet openssl.")
        if self.first.get_text() != self.second.get_text():
            return self.say("Les deux saisies diffèrent.")
        try:
            folder = make_keys(app_dir(), self.name.get_text(), self.first.get_text())
        except (ValueError, OSError) as e:
            return self.say(str(e))
        if self.vault:
            try:
                self.vault.add(folder, self.first.get_text())
            except (ValueError, OSError) as e:
                self.say(str(e))
        for entry in (self.name, self.first, self.second):
            entry.set_text("")
        self.load_folder(folder)
        self.render_vault()
        self.say(f"Clés créées dans : {folder}")

def activate(app):
    (app.get_active_window() or Window(app)).present()

if __name__ == "__main__":
    app = Adw.Application(application_id=APP_ID)
    app.connect("activate", activate)
    app.run(None)
