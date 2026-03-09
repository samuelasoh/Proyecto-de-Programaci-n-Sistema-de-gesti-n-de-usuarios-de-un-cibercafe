"""
SISTEMA DE GESTION DE CIBER CAFE
POO | JSON + TXT | Diccionarios | os | Funciones | Bucles
"""
import os, sys, json, time, threading, hashlib, secrets
from datetime import datetime

# ── Sonido ────────────────────────────────────────────────────────
def beep():
    def _f():
        for _ in range(3):
            if sys.platform == "win32":
                import winsound; winsound.Beep(1000, 400)
            elif sys.platform == "darwin":
                os.system("afplay /System/Library/Sounds/Ping.aiff 2>/dev/null")
            else:
                sys.stdout.write("\a"); sys.stdout.flush()
            time.sleep(0.3)
    threading.Thread(target=_f, daemon=True).start()

# ── Admin (login del gestor) ──────────────────────────────────────
class Admin:
    FILE = "admin.json"

    def __init__(self):
        if os.path.exists(self.FILE):
            self.d: dict = json.load(open(self.FILE, encoding="utf-8"))
        else:
            self.d = {"admin": self._hash("1234")}  # cambiar en produccion
            self._guardar()

    def _hash(self, pw, salt=None):
        
        if salt is None:
            salt = secrets.token_hex(32)
        dk = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 600_000)
        return salt + "$" + dk.hex()

    def _verificar_hash(self, pw, stored):
        salt = stored.split("$")[0]
        return self._hash(pw, salt) == stored

    def _guardar(self): json.dump(self.d, open(self.FILE,"w",encoding="utf-8"), indent=2)

    def verificar(self, usuario, pw):
        h = self.d.get(usuario.lower())
        if not h: return False
        
        if "$" not in h:
            if hashlib.sha256(pw.encode()).hexdigest() == h:
                self.d[usuario.lower()] = self._hash(pw)
                self._guardar()
                return True
            return False
        return self._verificar_hash(pw, h)

    def cambiar_pw(self, usuario, actual, nueva):
        if not self.verificar(usuario, actual): return "Contrasena actual incorrecta."
        self.d[usuario.lower()] = self._hash(nueva); self._guardar(); return "Contrasena actualizada."

    def agregar(self, usuario, pw):
        self.d[usuario.lower()] = self._hash(pw); self._guardar()

    def eliminar(self, usuario):
        if len(self.d) <= 1: return "Debe existir al menos un administrador."
        self.d.pop(usuario.lower(), None); self._guardar(); return "Eliminado."

def login(admin: Admin):
    cls()
    print("  +=================================+")
    print("  |       ACCESO AL SISTEMA         |")
    print("  |  Usuario por defecto: admin     |")
    print("  |  Contrasena por defecto: 1234   |")
    print("  +=================================+\n")
    for intento in range(3):
        usuario = input("  Usuario    : ").strip()
        pw      = input("  Contrasena : ").strip()
        if admin.verificar(usuario, pw):
            print(f"\n  Bienvenido, {usuario}.")
            time.sleep(0.8)
            return usuario
        restantes = 2 - intento
        print(f"  Incorrecto. Intentos restantes: {restantes}\n")
    print("  Acceso denegado."); time.sleep(1.5)
    return None

# ── Perfil (solo nombre de usuario) ──────────────────────────────
class Perfil:
    SEP  = "|"
    FILE = "perfiles.txt"

    def __init__(self, nombre):
        self.nombre   = nombre.strip()
        self.sesiones = 0
        self.minutos  = 0.0
        self.gasto    = 0.0

    def linea(self):
        return self.SEP.join([self.nombre, str(self.sesiones),
                               str(self.minutos), str(self.gasto)])

    @classmethod
    def cargar(cls, linea):
        p = linea.strip().split(cls.SEP)
        p += [""] * (6 - len(p))
        o = cls(p[0])
        # Detecta formato viejo (nombre|tel|correo|ses|min|gasto)
        # vs formato nuevo (nombre|ses|min|gasto)
        def es_num(v):
            try: float(v); return True
            except: return False
        if es_num(p[1]):
            o.sesiones, o.minutos, o.gasto = int(p[1] or 0), float(p[2] or 0), float(p[3] or 0)
        else:
            o.sesiones, o.minutos, o.gasto = int(p[3] or 0), float(p[4] or 0), float(p[5] or 0)
        return o

    def registrar(self, mins, costo):
        self.sesiones += 1; self.minutos += mins; self.gasto += costo

# ── Gestor de perfiles ────────────────────────────────────────────
class Perfiles:
    def __init__(self):
        self.d: dict = {}
        if os.path.exists(Perfil.FILE):
            for ln in open(Perfil.FILE, encoding="utf-8"):
                if ln.strip() and not ln.startswith("#"):
                    p = Perfil.cargar(ln); self.d[p.nombre.lower()] = p

    def guardar(self):
        with open(Perfil.FILE, "w", encoding="utf-8") as f:
            f.write("# nombre|sesiones|minutos|gasto\n")
            for p in self.d.values(): f.write(p.linea() + "\n")

    def get(self, nombre): return self.d.get(nombre.strip().lower())
    def lista(self): return sorted(self.d.values(), key=lambda p: p.nombre.lower())
    def crear(self, nombre):
        p = Perfil(nombre); self.d[p.nombre.lower()] = p; self.guardar(); return p
    def actualizar(self, p): self.d[p.nombre.lower()] = p; self.guardar()
    def eliminar(self, n): self.d.pop(n.strip().lower(), None); self.guardar()

# ── Computadora ───────────────────────────────────────────────────
class PC:
    TARIFA = 5.0

    def __init__(self, num):
        self.num = num; self.ocupada = False; self.perfil = ""
        self.ini = None; self.mins = 0; self.alerta = False

    def iniciar(self, perfil, mins):
        self.ocupada = True; self.perfil = perfil
        self.ini = datetime.now(); self.mins = mins; self.alerta = False

    def transcurridos(self): return (datetime.now()-self.ini).total_seconds()/60 if self.ini else 0
    def restantes(self):     return max(0.0, self.mins - self.transcurridos())
    def expirado(self):      return self.ocupada and self.restantes() == 0
    def costo(self):         return round(self.mins * self.TARIFA, 2)
    def hms(self):
        s = int(self.restantes() * 60)
        return f"{s//3600:02d}:{(s%3600)//60:02d}:{s%60:02d}"

    def liberar(self):
        r = {"pc": self.num, "perfil": self.perfil,
             "inicio": self.ini.strftime("%d/%m/%Y %H:%M") if self.ini else "",
             "fin": datetime.now().strftime("%d/%m/%Y %H:%M"),
             "mins": round(self.transcurridos(), 1), "costo": self.costo()}
        self.ocupada = False; self.perfil = ""; self.ini = None
        self.mins = 0; self.alerta = False
        return r

    def a_dict(self):
        return {"num": self.num, "ocupada": self.ocupada, "perfil": self.perfil,
                "ini": self.ini.isoformat() if self.ini else None,
                "mins": self.mins, "alerta": self.alerta}

    @classmethod
    def de_dict(cls, d):
        pc = cls(d["num"]); pc.ocupada = d["ocupada"]; pc.perfil = d.get("perfil","")
        pc.ini = datetime.fromisoformat(d["ini"]) if d.get("ini") else None
        pc.mins = d["mins"]; pc.alerta = d.get("alerta", False); return pc

    def estado(self):
        if not self.ocupada: return f"  PC {self.num:02d}  [ LIBRE ]"
        bar = "#"*round(self.restantes()/self.mins*10) + "-"*(10-round(self.restantes()/self.mins*10)) if self.mins else "-"*10
        exp = " !! EXPIRADO" if self.expirado() else ""
        return f"  PC {self.num:02d}  [OCUPADA]  {self.perfil:<14} {bar} {self.hms()}  Bs.{self.costo():.2f}{exp}"

# ── CiberCafe ─────────────────────────────────────────────────────
class Ciber:
    F_ESTADO = "estado.json"; F_HIST = "historial.json"

    def __init__(self, nombre="", n=10):
        self.nombre = nombre; self.pcs: dict = {}; self.hist: list = []
        if os.path.exists(self.F_ESTADO):
            d = json.load(open(self.F_ESTADO, encoding="utf-8"))
            self.nombre = d["nombre"]
            for k, v in d["pcs"].items(): self.pcs[int(k)] = PC.de_dict(v)
        else:
            for i in range(1, n+1): self.pcs[i] = PC(i)
        if os.path.exists(self.F_HIST):
            self.hist = json.load(open(self.F_HIST, encoding="utf-8"))

    def guardar(self):
        json.dump({"nombre": self.nombre, "pcs": {str(k): v.a_dict() for k,v in self.pcs.items()}},
                  open(self.F_ESTADO,"w",encoding="utf-8"), indent=2)

    def guardar_hist(self):
        json.dump(self.hist, open(self.F_HIST,"w",encoding="utf-8"), indent=2)

    def asignar(self, num, perfil, mins):
        pc = self.pcs.get(num)
        if not pc:     return f"PC {num} no existe."
        if pc.ocupada: return f"PC {num} ocupada por '{pc.perfil}'."
        pc.iniciar(perfil, mins); self.guardar()
        return f"PC {num} -> '{perfil}'  {mins}min  Bs.{pc.costo():.2f}"

    def liberar(self, num, perfiles: Perfiles):
        pc = self.pcs.get(num)
        if not pc or not pc.ocupada: return "PC no disponible.", None
        r = pc.liberar(); self.hist.append(r); self.guardar(); self.guardar_hist()
        p = perfiles.get(r["perfil"])
        if p: p.registrar(r["mins"], r["costo"]); perfiles.actualizar(p)
        return f"PC {num} liberada | {r['perfil']} | {r['mins']}min | Bs.{r['costo']:.2f}", r

    def agregar(self):
        n = max(self.pcs, default=0)+1; self.pcs[n] = PC(n); self.guardar(); return f"PC {n} agregada."

    def eliminar(self, n):
        if n not in self.pcs:    return "No existe."
        if self.pcs[n].ocupada:  return "Esta ocupada."
        del self.pcs[n]; self.guardar(); return f"PC {n} eliminada."

    def check_exp(self):
        nuevas = [pc.num for pc in self.pcs.values() if pc.expirado() and not pc.alerta]
        for pc in self.pcs.values():
            if pc.expirado() and not pc.alerta: pc.alerta = True
        if nuevas: self.guardar()
        return nuevas

    def resumen(self):
        ocp = [pc for pc in self.pcs.values() if pc.ocupada]
        return {"total": len(self.pcs), "ocupadas": len(ocp), "libres": len(self.pcs)-len(ocp),
                "cobrado": sum(r["costo"] for r in self.hist),
                "pendiente": sum(pc.costo() for pc in ocp)}

# ── UI helpers ────────────────────────────────────────────────────
def cls():
    try: os.system("cls" if os.name=="nt" else "clear")
    except: pass
def pausa(): input("\n  [Enter para continuar]")
def entero(msg, mn=1):
    while True:
        try:
            v = int(input(msg)); assert v >= mn; return v
        except: print(f"  Ingresa un numero >= {mn}.")

def cabecera(ciber: Ciber, usuario: str):
    r = ciber.resumen()
    print("="*66)
    print(f"  {ciber.nombre:<30} {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}  [{usuario}]")
    print(f"  PCs:{r['total']}  Ocupadas:{r['ocupadas']}  Libres:{r['libres']}  "
          f"Cobrado:Bs.{r['cobrado']:.2f}  Pendiente:Bs.{r['pendiente']:.2f}")
    print("="*66)

# ── Seleccion de perfil (solo nombre) ────────────────────────────
def sel_perfil(perfiles: Perfiles):
    while True:
        cls(); lista = perfiles.lista()
        print("  +-- SELECCIONAR USUARIO ----------------------+")
        for i, p in enumerate(lista, 1):
            print(f"  | [{i:>2}] {p.nombre:<20} Ses:{p.sesiones:>3}  Bs.{p.gasto:>8.2f} |")
        print("  |  [N] Nuevo usuario                          |")
        print("  |  [0] Cancelar                               |")
        print("  +---------------------------------------------+")
        e = input("  Opcion: ").strip().lower()
        if e == "0": return None
        if e == "n":
            nombre = input("  Nombre de usuario: ").strip()
            if not nombre: continue
            if perfiles.get(nombre):
                print(f"  Ya existe. Usando '{nombre}'."); time.sleep(0.8)
                return perfiles.get(nombre)
            p = perfiles.crear(nombre)
            print(f"  Usuario '{p.nombre}' creado."); time.sleep(0.8); return p
        try:
            idx = int(e)-1
            if 0 <= idx < len(lista): return lista[idx]
        except: pass
        print("  Opcion invalida."); time.sleep(0.7)

# ── Asignar PC ────────────────────────────────────────────────────
def asignar(ciber: Ciber, perfiles: Perfiles, usuario: str):
    perfil = sel_perfil(perfiles)
    if not perfil: return
    cls(); cabecera(ciber, usuario)
    libres = sorted(n for n, pc in ciber.pcs.items() if not pc.ocupada)
    if not libres: print("  No hay PCs libres."); pausa(); return
    print(f"  Usuario: {perfil.nombre}\n")
    for n in libres: print(f"  [{n:>2}] PC {n:02d}")
    print("  [ 0] Cancelar")
    try: num = int(input("\n  PC: "))
    except: pausa(); return
    if num == 0 or num not in libres: return
    cls()
    PAQUETES = {"1":30,"2":60,"3":90,"4":120}
    print(f"  PC {num:02d}  |  Usuario: {perfil.nombre}\n")
    for k,m in PAQUETES.items(): print(f"  [{k}] {m:>3}min  Bs.{m*PC.TARIFA:.2f}")
    print("  [5] Otro\n  [0] Cancelar")
    op = input("  Tiempo: ").strip()
    if op == "0": return
    mins = PAQUETES.get(op) or (entero("  Minutos: ") if op=="5" else None)
    if not mins: return
    print(f"\n  {ciber.asignar(num, perfil.nombre, mins)}"); pausa()

# ── Menu usuarios (admin) ─────────────────────────────────────────
def menu_usuarios(perfiles: Perfiles):
    while True:
        cls()
        print("  +-- USUARIOS ----------+")
        print("  | [1] Ver todos        |")
        print("  | [2] Eliminar         |")
        print("  | [0] Volver           |")
        print("  +----------------------+")
        op = input("  Opcion: ").strip()
        if op == "0": break
        elif op == "1":
            cls(); lista = perfiles.lista()
            if not lista: print("  Sin usuarios.")
            else:
                print(f"  {'Nombre':<22} {'Sesiones':>8} {'Minutos':>8} {'Gasto':>10}")
                print("  "+"-"*52)
                for p in lista:
                    print(f"  {p.nombre:<22} {p.sesiones:>8} {p.minutos:>8.1f} Bs.{p.gasto:>7.2f}")
            pausa()
        elif op == "2":
            n = input("  Nombre: ").strip()
            if input(f"  Eliminar '{n}'? s/n: ").lower()=="s":
                perfiles.eliminar(n); print("  Eliminado.")
            pausa()

# ── Menu administradores ─────────────────────────────────────────
def menu_admins(admin: Admin, usuario_actual: str):
    while True:
        cls()
        print("  +-- ADMINISTRADORES --------+")
        print("  | [1] Agregar admin         |")
        print("  | [2] Eliminar admin        |")
        print("  | [3] Cambiar contrasena    |")
        print("  | [0] Volver                |")
        print("  +---------------------------+")
        op = input("  Opcion: ").strip()
        if op == "0": break
        elif op == "1":
            u = input("  Nuevo usuario : ").strip()
            pw = input("  Contrasena    : ").strip()
            if u and pw: admin.agregar(u, pw); print("  Admin agregado.")
            pausa()
        elif op == "2":
            u = input("  Usuario a eliminar: ").strip()
            if u.lower() == usuario_actual.lower(): print("  No puedes eliminarte a ti mismo.")
            else: print(f"  {admin.eliminar(u)}")
            pausa()
        elif op == "3":
            actual = input("  Contrasena actual : ").strip()
            nueva  = input("  Nueva contrasena  : ").strip()
            print(f"  {admin.cambiar_pw(usuario_actual, actual, nueva)}")
            pausa()

# ── Monitor expiraciones ──────────────────────────────────────────
def monitor(ciber: Ciber, stop: threading.Event):
    while not stop.is_set():
        if ciber.check_exp(): beep()
        stop.wait(10)

# ── Main ──────────────────────────────────────────────────────────
def main():
    admin = Admin()
    usuario = login(admin)
    if not usuario: return

    if not os.path.exists(Ciber.F_ESTADO):
        cls()
        print("  CONFIGURACION INICIAL")
        nombre = input("  Nombre del ciber       : ").strip() or "Mi Ciber"
        n      = entero("  Numero de computadoras : ")
        ciber  = Ciber(nombre, n); ciber.guardar()
        print(f"  '{nombre}' listo con {n} PCs."); time.sleep(1.5)
    else:
        ciber = Ciber()

    perfiles = Perfiles()
    stop = threading.Event()
    threading.Thread(target=monitor, args=(ciber, stop), daemon=True).start()

    while True:
        cls(); cabecera(ciber, usuario)
        exp = [num for num, pc in ciber.pcs.items() if pc.expirado()]
        if exp: print(f"\n  *** EXPIRADAS: {', '.join(f'PC{num}' for num in exp)} ***")
        print()
        print("  [1] Ver PCs        [2] Asignar PC")
        print("  [3] Liberar PC     [4] Usuarios")
        print("  [5] Historial      [6] Configuracion")
        print("  [7] Administradores")
        print("  [0] Salir")
        op = input("\n  Opcion: ").strip()

        if op == "1":
            cls(); cabecera(ciber, usuario)
            for pc in ciber.pcs.values(): print(pc.estado())
            pausa()

        elif op == "2": asignar(ciber, perfiles, usuario)

        elif op == "3":
            cls(); cabecera(ciber, usuario)
            ocupadas = [(n,pc) for n,pc in ciber.pcs.items() if pc.ocupada]
            if not ocupadas: print("  No hay PCs ocupadas."); pausa(); continue
            for n,pc in sorted(ocupadas):
                exp = " !! EXPIRADO" if pc.expirado() else ""
                print(f"  [{n:>2}] PC {n:02d}  {pc.perfil:<16} {pc.hms()}{exp}")
            print("  [ 0] Cancelar")
            try: num = int(input("\n  PC a liberar: "))
            except: continue
            if num: msg,_ = ciber.liberar(num, perfiles); print(f"\n  {msg}"); pausa()

        elif op == "4": menu_usuarios(perfiles)

        elif op == "5":
            cls()
            if not ciber.hist: print("  Sin historial.")
            else:
                print(f"  {'PC':<4} {'Usuario':<18} {'Inicio':<17} {'Fin':<17} {'Min':>5} {'Costo':>10}")
                print("  "+"-"*74)
                for r in ciber.hist[-25:]:
                    print(f"  {r['pc']:<4} {r['perfil']:<18} {r['inicio']:<17} {r['fin']:<17} {r['mins']:>5} Bs.{r['costo']:>7.2f}")
            pausa()

        elif op == "6":
            cls()
            print(f"  [1] Tarifa: Bs.{PC.TARIFA:.2f}/min  [2] Agregar PC  [3] Eliminar PC  [0] Volver")
            o = input("  Opcion: ").strip()
            if o == "1":
                try: PC.TARIFA = float(input("  Nueva tarifa: ")); print(f"  Tarifa: Bs.{PC.TARIFA:.2f}/min")
                except: print("  Invalido.")
            elif o == "2": print(f"  {ciber.agregar()}")
            elif o == "3":
                try: print(f"  {ciber.eliminar(int(input('  PC a eliminar: ')))}")
                except: pass
            pausa()

        elif op == "7": menu_admins(admin, usuario)

        elif op == "0":
            stop.set(); ciber.guardar()
            cls(); print("\n  Hasta luego!\n"); break

if __name__ == "__main__":
    main()