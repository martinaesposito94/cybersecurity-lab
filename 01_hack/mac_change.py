#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script per cambiare l'indirizzo MAC di un'interfaccia di rete su Linux.
Richiede privilegi di root.

Esecuzione:
    sudo python3 mac_change.py
"""

import re
import subprocess
import sys


# === PARAMETRI DA PERSONALIZZARE =============================================

INTERFACCIA = "eth0"
NUOVO_MAC = "00:11:22:33:44:55"

# ============================================================================


def run(cmd):
    """
    Esegue un comando di sistema e solleva un'eccezione se fallisce.
    """
    subprocess.run(cmd, check=True)


def get_current_mac(iface):
    """
    Restituisce l'indirizzo MAC corrente dell'interfaccia.
    """
    output = subprocess.check_output(
        ["ip", "link", "show", iface],
        text=True
    )

    match = re.search(
        r"link/ether\s+([0-9a-f:]{17})",
        output,
        re.IGNORECASE
    )

    if match:
        return match.group(1)

    return None


def is_valid_mac(addr):
    """
    Verifica che l'indirizzo MAC abbia il formato corretto.
    """
    return re.fullmatch(
        r"[0-9a-fA-F]{2}(:[0-9a-fA-F]{2}){5}",
        addr
    ) is not None


def main():
    iface = INTERFACCIA
    new_mac = NUOVO_MAC

    # 1) Validazione dei parametri
    if not iface:
        print("[!] Interfaccia non specificata.")
        return 1

    if not is_valid_mac(new_mac):
        print(
            "[!] MAC non valido: {} "
            "(usa il formato XX:XX:XX:XX:XX:XX).".format(new_mac)
        )
        return 1

    try:
        # 2) Lettura del MAC attuale
        current_before = get_current_mac(iface)
        print(
            "[i] MAC attuale di {}: {}".format(
                iface,
                current_before
            )
        )

        # 3) Disattivazione dell'interfaccia
        print("[+] Spengo la scheda di rete {}...".format(iface))
        run(["ip", "link", "set", iface, "down"])

        # 4) Modifica del MAC
        print(
            "[+] Imposto il nuovo MAC {} su {}...".format(
                new_mac,
                iface
            )
        )
        run(["ip", "link", "set", iface, "address", new_mac])

        # 5) Riattivazione dell'interfaccia
        print("[+] Riattivo la scheda di rete {}...".format(iface))
        run(["ip", "link", "set", iface, "up"])

        # 6) Verifica finale
        current_after = get_current_mac(iface)
        print(
            "[i] MAC riportato dal sistema: {}".format(
                current_after
            )
        )

        if current_after and current_after.lower() == new_mac.lower():
            print("[✓] Indirizzo MAC cambiato con successo.")
            return 0

        print("[!] Il MAC non coincide con quello richiesto.")
        print(
            "[i] Possibili cause: NetworkManager, "
            "driver o policy del sistema."
        )
        return 2

    except subprocess.CalledProcessError as error:
        print("[!] Errore durante l'esecuzione del comando:")
        print("    {}".format(error))
        return 3

    except FileNotFoundError:
        print("[!] Comando 'ip' non trovato.")
        print("[i] Installa il pacchetto 'iproute2'.")
        return 4

    except Exception as error:
        print("[!] Errore imprevisto: {}".format(error))
        return 5


if __name__ == "__main__":
    sys.exit(main())
