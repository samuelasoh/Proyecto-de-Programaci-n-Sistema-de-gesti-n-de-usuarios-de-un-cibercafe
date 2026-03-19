"""
SISTEMA DE GESTION DE CIBER CAFE
Temas: POO, JSON, TXT, Diccionarios, Funciones, Bucles
"""

import os, json, time
from datetime import datetime


# ════════════════════════════════════════════════════════
# PARTE 1 — Admin y Login
# ════════════════════════════════════════════════════════

class Admin:
    ARCHIVO = "admins.json"

    def __init__(self):
        if os.path.exists(self.ARCHIVO):
            with open(self.ARCHIVO, encoding="utf-8") as f:
                self.datos = json.load(f)
        else:
            self.datos = {}

    def guardar(self):
        with open(self.ARCHIVO, "w", encoding="utf-8") as f:
            json.dump(self.datos, f, indent=2)

    def verificar(self, usuario, contrasena):
        return self.datos.get(usuario.lower()) == contrasena

    def agregar(self, usuario, contrasena):
        self.datos[usuario.lower()] = contrasena
        self.guardar()

    def eliminar(self, usuario):
        if len(self.datos) <= 1:
            return "Debe quedar al menos un administrador."
        self.datos.pop(usuario.lower(), None)
        self.guardar()
        return "Eliminado."

    def cambiar_contrasena(self, usuario, actual, nueva):
        if not self.verificar(usuario, actual):
            return "Contrasena actual incorrecta."
        self.datos[usuario.lower()] = nueva
        self.guardar()
        return "Contrasena actualizada."


def login(admin):
    while True:
        limpiar()
        print("================================")
        print("      SISTEMA CIBER CAFE        ")
        print("================================\n")
        print("  [1] Iniciar sesion")
        print("  [2] Crear cuenta")
        print("  [0] Salir")
        op = input("\nOpcion: ").strip()

        if op == "0":
            return None

        elif op == "2":
            limpiar()
            print("=== CREAR CUENTA ===\n")
            usuario    = input("Nombre de usuario : ").strip()
            contrasena = input("Contrasena        : ").strip()
            confirmar  = input("Repite contrasena : ").strip()
            if not usuario or not contrasena:
                print("\nCompleta todos los campos.")
            elif contrasena != confirmar:
                print("\nLas contrasenas no coinciden.")
            elif admin.datos.get(usuario.lower()):
                print(f"\nEl usuario '{usuario}' ya existe.")
            else:
                admin.agregar(usuario, contrasena)
                print(f"\nCuenta '{usuario}' creada. Entrando...")
                time.sleep(1)
                return usuario
            pausar()

        elif op == "1":
            limpiar()
            print("=== INICIAR SESION ===\n")
            for intento in range(3):
                usuario    = input("Usuario    : ").strip()
                contrasena = input("Contrasena : ").strip()
                if admin.verificar(usuario, contrasena):
                    print(f"\nBienvenido, {usuario}.")
                    time.sleep(0.8)
                    return usuario
                print(f"Incorrecto. Intentos restantes: {2 - intento}\n")
            print("Acceso denegado.")
            time.sleep(1.5)


# ════════════════════════════════════════════════════════
# PARTE 2 — Clientes
# ════════════════════════════════════════════════════════

class Cliente:
    ARCHIVO = "clientes.txt"

    def __init__(self, nombre):
        self.nombre   = nombre.strip()
        self.sesiones = 0
        self.minutos  = 0.0
        self.gasto    = 0.0

    def a_texto(self):
        return f"{self.nombre}|{self.sesiones}|{self.minutos}|{self.gasto}"

    @classmethod
    def desde_texto(cls, linea):
        p = linea.strip().split("|")
        c = cls(p[0])
        c.sesiones, c.minutos, c.gasto = int(p[1]), float(p[2]), float(p[3])
        return c

    def registrar_sesion(self, minutos, costo):
        self.sesiones += 1
        self.minutos  += minutos
        self.gasto    += costo


class Clientes:
    def __init__(self):
        self.lista = {}
        if os.path.exists(Cliente.ARCHIVO):
            with open(Cliente.ARCHIVO, encoding="utf-8") as f:
                for linea in f:
                    if linea.strip() and not linea.startswith("#"):
                        c = Cliente.desde_texto(linea)
                        self.lista[c.nombre.lower()] = c

    def guardar(self):
        with open(Cliente.ARCHIVO, "w", encoding="utf-8") as f:
            f.write("# nombre|sesiones|minutos|gasto\n")
            for c in self.lista.values():
                f.write(c.a_texto() + "\n")

    def buscar(self, nombre):
        return self.lista.get(nombre.strip().lower())

    def todos(self):
        return sorted(self.lista.values(), key=lambda c: c.nombre.lower())

    def crear(self, nombre):
        c = Cliente(nombre)
        self.lista[c.nombre.lower()] = c
        self.guardar()
        return c

    def actualizar(self, cliente):
        self.lista[cliente.nombre.lower()] = cliente
        self.guardar()

    def eliminar(self, nombre):
        self.lista.pop(nombre.strip().lower(), None)
        self.guardar()


# ════════════════════════════════════════════════════════
# PARTE 3 — Computadoras y CiberCafe
# ════════════════════════════════════════════════════════

class PC:
    TARIFA = 5.0

    def __init__(self, numero):
        self.numero  = numero
        self.ocupada = False
        self.cliente = ""
        self.inicio  = None
        self.minutos = 0

    def iniciar(self, cliente, minutos):
        self.ocupada = True
        self.cliente = cliente
        self.inicio  = datetime.now()
        self.minutos = minutos

    def tiempo_restante(self):
        if not self.inicio:
            return 0.0
        pasados = (datetime.now() - self.inicio).total_seconds() / 60
        return max(0.0, self.minutos - pasados)

    def expirada(self):
        return self.ocupada and self.tiempo_restante() == 0

    def costo(self):
        return round(self.minutos * self.TARIFA, 2)

    def restante_hms(self):
        s = int(self.tiempo_restante() * 60)
        return f"{s//3600:02d}:{(s%3600)//60:02d}:{s%60:02d}"

    def liberar(self):
        pasados = (datetime.now() - self.inicio).total_seconds() / 60
        resumen = {
            "pc"     : self.numero,
            "cliente": self.cliente,
            "inicio" : self.inicio.strftime("%d/%m/%Y %H:%M"),
            "fin"    : datetime.now().strftime("%d/%m/%Y %H:%M"),
            "minutos": round(pasados, 1),
            "costo"  : self.costo()
        }
        self.ocupada = False
        self.cliente = ""
        self.inicio  = None
        self.minutos = 0
        return resumen

    def a_dict(self):
        return {
            "numero" : self.numero,
            "ocupada": self.ocupada,
            "cliente": self.cliente,
            "inicio" : self.inicio.isoformat() if self.inicio else None,
            "minutos": self.minutos
        }

    @classmethod
    def desde_dict(cls, d):
        numero = d.get("numero") or d.get("num")
        pc = cls(numero)
        pc.ocupada = d.get("ocupada", False)
        pc.cliente = d.get("cliente") or d.get("perfil", "")
        pc.minutos = d.get("minutos") or d.get("mins", 0)
        if d.get("inicio") or d.get("ini"):
            pc.inicio = datetime.fromisoformat(d.get("inicio") or d.get("ini"))
        return pc

    def estado(self):
        if not self.ocupada:
            return f"  PC {self.numero:02d}  [ LIBRE ]"
        exp = " !! EXPIRADA" if self.expirada() else ""
        return f"  PC {self.numero:02d}  [OCUPADA]  {self.cliente:<15} {self.restante_hms()}  Bs.{self.costo():.2f}{exp}"


class CiberCafe:
    ESTADO    = "estado.json"
    HISTORIAL = "historial.json"

    def __init__(self, nombre="", cantidad=10):
        self.nombre    = nombre
        self.pcs       = {}
        self.historial = []

        if os.path.exists(self.ESTADO):
            with open(self.ESTADO, encoding="utf-8") as f:
                datos = json.load(f)
            self.nombre = datos["nombre"]
            for k, v in datos["pcs"].items():
                self.pcs[int(k)] = PC.desde_dict(v)
        else:
            for i in range(1, cantidad + 1):
                self.pcs[i] = PC(i)

        if os.path.exists(self.HISTORIAL):
            with open(self.HISTORIAL, encoding="utf-8") as f:
                self.historial = json.load(f)

    def guardar(self):
        datos = {"nombre": self.nombre, "pcs": {str(k): v.a_dict() for k, v in self.pcs.items()}}
        with open(self.ESTADO, "w", encoding="utf-8") as f:
            json.dump(datos, f, indent=2)
        with open(self.HISTORIAL, "w", encoding="utf-8") as f:
            json.dump(self.historial, f, indent=2)

    def agregar_pc(self):
        numero = max(self.pcs, default=0) + 1
        self.pcs[numero] = PC(numero)
        self.guardar()
        return f"PC {numero} agregada."

    def eliminar_pc(self, numero):
        if numero not in self.pcs:      return "Esa PC no existe."
        if self.pcs[numero].ocupada:    return "No se puede eliminar, esta ocupada."
        del self.pcs[numero]
        self.guardar()
        return f"PC {numero} eliminada."

    def asignar(self, numero, cliente, minutos):
        pc = self.pcs.get(numero)
        if not pc:        return f"PC {numero} no existe."
        if pc.ocupada:    return f"PC {numero} esta ocupada por '{pc.cliente}'."
        pc.iniciar(cliente, minutos)
        self.guardar()
        return f"PC {numero} asignada a '{cliente}' — {minutos} min — Bs.{pc.costo():.2f}"

    def liberar(self, numero, clientes):
        pc = self.pcs.get(numero)
        if not pc or not pc.ocupada:
            return "Esa PC no esta ocupada."
        resumen = pc.liberar()
        self.historial.append(resumen)
        self.guardar()
        c = clientes.buscar(resumen["cliente"])
        if c:
            c.registrar_sesion(resumen["minutos"], resumen["costo"])
            clientes.actualizar(c)
        return f"PC {numero} liberada — {resumen['cliente']} — {resumen['minutos']} min — Bs.{resumen['costo']:.2f}"


# ════════════════════════════════════════════════════════
# PARTE 4 — Menus e interfaz
# ════════════════════════════════════════════════════════

def limpiar():
    os.system("cls" if os.name == "nt" else "clear")

def pausar():
    input("\n[Enter para continuar]")

def cabecera(ciber, usuario):
    ocupadas = sum(1 for pc in ciber.pcs.values() if pc.ocupada)
    cobrado  = sum(r["costo"] for r in ciber.historial)
    print("=" * 55)
    print(f"  {ciber.nombre}  —  {datetime.now().strftime('%d/%m/%Y %H:%M')}  [{usuario}]")
    print(f"  PCs: {len(ciber.pcs)}   Ocupadas: {ocupadas}   Cobrado: Bs.{cobrado:.2f}")
    print("=" * 55)

def elegir_cliente(clientes):
    limpiar()
    todos = clientes.todos()
    print("--- SELECCIONAR CLIENTE ---")
    for i, c in enumerate(todos, 1):
        print(f"  [{i}] {c.nombre}  (sesiones: {c.sesiones}, gasto: Bs.{c.gasto:.2f})")
    print("  [N] Nuevo cliente   [0] Cancelar")
    op = input("\nOpcion: ").strip().lower()
    if op == "0":
        return None
    if op == "n":
        nombre = input("Nombre: ").strip()
        if not nombre:
            return None
        return clientes.buscar(nombre) or clientes.crear(nombre)
    try:
        idx = int(op) - 1
        if 0 <= idx < len(todos):
            return todos[idx]
    except ValueError:
        pass
    return None

def main():
    admin   = Admin()
    usuario = login(admin)
    if not usuario:
        return

    # Configuracion inicial: solo si no existe el archivo de estado
    if not os.path.exists(CiberCafe.ESTADO):
        limpiar()
        print("=== CONFIGURACION INICIAL ===\n")
        nombre = input("Nombre del ciber      : ").strip() or "Mi Ciber"
        while True:
            try:
                cantidad = int(input("Numero de computadoras: "))
                if cantidad >= 1:
                    break
            except ValueError:
                pass
            print("Ingresa un numero valido.")
        ciber = CiberCafe(nombre, cantidad)
        ciber.guardar()
        print(f"\n'{nombre}' listo con {cantidad} PCs.")
        time.sleep(1.5)
    else:
        ciber = CiberCafe()

    clientes = Clientes()

    while True:
        limpiar()
        cabecera(ciber, usuario)

        expiradas = [n for n, pc in ciber.pcs.items() if pc.expirada()]
        if expiradas:
            print(f"\n  *** TIEMPO VENCIDO: {', '.join(f'PC{n}' for n in expiradas)} ***")

        print("\n  [1] Ver PCs         [2] Asignar PC")
        print("  [3] Liberar PC      [4] Ver clientes")
        print("  [5] Historial       [6] Configuracion del local")
        print("  [7] Administradores")
        print("  [0] Salir")
        op = input("\nOpcion: ").strip()

        # — Ver PCs —
        if op == "1":
            limpiar()
            cabecera(ciber, usuario)
            for pc in ciber.pcs.values():
                print(pc.estado())
            pausar()

        # — Asignar PC —
        elif op == "2":
            cliente = elegir_cliente(clientes)
            if not cliente:
                continue
            limpiar()
            libres = [n for n, pc in ciber.pcs.items() if not pc.ocupada]
            if not libres:
                print("No hay PCs libres."); pausar(); continue
            print(f"Cliente: {cliente.nombre}\n")
            for n in sorted(libres):
                print(f"  [{n}] PC {n:02d}")
            print("  [0] Cancelar")
            try:
                numero = int(input("\nPC: "))
            except ValueError:
                continue
            if numero == 0 or numero not in libres:
                continue
            PAQUETES = {"1": 30, "2": 60, "3": 90, "4": 120}
            print(f"\nPC {numero:02d}  |  {cliente.nombre}\n")
            for k, m in PAQUETES.items():
                print(f"  [{k}] {m} min  ->  Bs.{m * PC.TARIFA:.2f}")
            print("  [5] Otro tiempo   [0] Cancelar")
            op2 = input("\nTiempo: ").strip()
            if op2 == "0":
                continue
            if op2 in PAQUETES:
                minutos = PAQUETES[op2]
            elif op2 == "5":
                try:
                    minutos = int(input("Minutos: "))
                except ValueError:
                    continue
            else:
                continue
            print(f"\n{ciber.asignar(numero, cliente.nombre, minutos)}")
            pausar()

        # — Liberar PC —
        elif op == "3":
            limpiar()
            cabecera(ciber, usuario)
            ocupadas = [(n, pc) for n, pc in ciber.pcs.items() if pc.ocupada]
            if not ocupadas:
                print("No hay PCs ocupadas."); pausar(); continue
            for n, pc in sorted(ocupadas):
                exp = " !! EXPIRADA" if pc.expirada() else ""
                print(f"  [{n}] PC {n:02d}  {pc.cliente:<16} {pc.restante_hms()}{exp}")
            print("  [0] Cancelar")
            try:
                numero = int(input("\nPC a liberar: "))
            except ValueError:
                continue
            if numero:
                print(f"\n{ciber.liberar(numero, clientes)}")
                pausar()

        # — Ver clientes —
        elif op == "4":
            limpiar()
            todos = clientes.todos()
            if not todos:
                print("No hay clientes registrados.")
            else:
                print(f"{'Nombre':<22} {'Sesiones':>8} {'Minutos':>8} {'Gasto':>10}")
                print("-" * 52)
                for c in todos:
                    print(f"{c.nombre:<22} {c.sesiones:>8} {c.minutos:>8.1f} Bs.{c.gasto:>7.2f}")
            pausar()

        # — Historial —
        elif op == "5":
            limpiar()
            if not ciber.historial:
                print("Todavia no hay historial.")
            else:
                print(f"{'PC':<4} {'Cliente':<18} {'Inicio':<17} {'Fin':<17} {'Min':>5} {'Costo':>8}")
                print("-" * 72)
                for r in ciber.historial[-20:]:
                    print(f"{r['pc']:<4} {r['cliente']:<18} {r['inicio']:<17} {r['fin']:<17} {r['minutos']:>5} Bs.{r['costo']:>5.2f}")
            pausar()

        # — Configuracion del local —
        elif op == "6":
            limpiar()
            print(f"  Nombre del ciber : {ciber.nombre}")
            print(f"  PCs registradas  : {len(ciber.pcs)}")
            print(f"  Tarifa actual    : Bs.{PC.TARIFA:.2f} por minuto\n")
            print("  [1] Cambiar nombre del ciber")
            print("  [2] Agregar una PC")
            print("  [3] Eliminar una PC")
            print("  [4] Cambiar tarifa por minuto")
            print("  [0] Volver")
            sub = input("\nOpcion: ").strip()
            if sub == "1":
                nuevo = input("Nuevo nombre: ").strip()
                if nuevo:
                    ciber.nombre = nuevo
                    ciber.guardar()
                    print("Nombre actualizado.")
            elif sub == "2":
                print(ciber.agregar_pc())
            elif sub == "3":
                try:
                    print(ciber.eliminar_pc(int(input("Numero de PC a eliminar: "))))
                except ValueError:
                    print("Numero invalido.")
            elif sub == "4":
                try:
                    PC.TARIFA = float(input("Nueva tarifa (Bs. por minuto): "))
                    print(f"Tarifa actualizada a Bs.{PC.TARIFA:.2f}/min")
                except ValueError:
                    print("Valor invalido.")
            pausar()

        # — Administradores —
        elif op == "7":
            limpiar()
            print("  [1] Agregar admin")
            print("  [2] Eliminar admin")
            print("  [3] Cambiar contrasena")
            print("  [0] Volver")
            sub = input("\nOpcion: ").strip()
            if sub == "1":
                u = input("Usuario   : ").strip()
                c = input("Contrasena: ").strip()
                if u and c:
                    admin.agregar(u, c)
                    print("Admin agregado.")
            elif sub == "2":
                u = input("Usuario a eliminar: ").strip()
                if u.lower() == usuario.lower():
                    print("No puedes eliminarte a ti mismo.")
                else:
                    print(admin.eliminar(u))
            elif sub == "3":
                actual = input("Contrasena actual : ").strip()
                nueva  = input("Nueva contrasena  : ").strip()
                print(admin.cambiar_contrasena(usuario, actual, nueva))
            pausar()

        # — Salir —
        elif op == "0":
            ciber.guardar()
            limpiar()
            print("\nHasta luego!\n")
            break


if __name__ == "__main__":
    main()
