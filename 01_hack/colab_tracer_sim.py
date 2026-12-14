#colab_tacer_sim.ipynb
#colab_tracer_sim.ipynb                         # Nome/etichetta di riferimento del notebook su Google Colab.
import random                                   # Modulo standard per generare numeri casuali (perdita pacchetti e jitter).
import time                                     # Modulo standard per introdurre pause temporali tra un hop e l'altro.
from dataclasses import dataclass               # Decoratore per creare facilmente classi dati con metodi già pronti (__init__, __repr__, ecc.).
from typing import List, Optional               # Tipi statici per annotare liste (List) e valori opzionali (Optional, qui non usato).


@dataclass                                      # Trasforma la classe Hop in una dataclass: genera automaticamente il costruttore __init__.
class Hop:                                      # Rappresenta un singolo nodo/router attraversato lungo il percorso simulato.
    ip: str                                     # Indirizzo IP dell'hop (es. "10.0.0.1").
    hostname: str                               # Nome host o etichetta del nodo (es. "gw-local.lab").
    base_rtt_ms: float                          # Latenza media (Round-Trip Time) base dell'hop espressa in millisecondi.
    loss_prob: float = 0.05  # probabilità di timeout (*) su questo hop  # Probabilità (0.0–1.0, default 5%) che una sonda vada in timeout.


def simulate_traceroute(                        # Definisce la funzione che esegue la simulazione di traceroute.
    target: str,                                # Destinazione finale da raggiungere (IP o hostname).
    hops: List[Hop],                            # Lista ordinata degli oggetti Hop che compongono il percorso.
    max_ttl: int = 30,                          # Numero massimo di salti (Time-To-Live) da simulare (default 30).
    probes_per_hop: int = 3,                    # Quante sonde (pacchetti di test) inviare per ogni singolo TTL (default 3).
    timeout_ms: float = 1000.0,                 # Soglia massima in ms oltre cui una risposta vale come timeout "*" (default 1000 ms).
    delay_between_hops: float = 0.15,           # Pausa in secondi tra un TTL e il successivo per simulare l'avanzamento reale.
) -> None:                                      # Indica che la funzione stampa l'output e non restituisce un valore.
    """
    Simula il comportamento di un traceroute con TTL incrementale e sonde multiple.
    """                                         # Docstring: descrive sinteticamente lo scopo della funzione.
    print(f"traceroute simulation to {target}, {max_ttl} hops max, {probes_per_hop} probes/hop\n")
                                                # Stampa l'intestazione della simulazione con target, max_ttl e numero sonde.

    for ttl in range(1, max_ttl + 1):           # Ciclo esterno: il TTL parte da 1 e arriva fino a max_ttl (estremo superiore escluso in range).
        if ttl > len(hops):                     # Controlla se il TTL corrente supera il numero di hop definiti nella lista.
            # Se la destinazione non è ancora stata raggiunta entro gli hop definiti  # Commento esplicativo del caso "fuori lista".
            print(f"{ttl:2d}  " + "  ".join(["*"] * probes_per_hop) + "  (no route / unreachable)")
                                                # Stampa il TTL allineato su 2 cifre, tanti "*" quante sono le sonde e l'avviso di nessuna rotta.
            time.sleep(delay_between_hops)      # Attende delay_between_hops secondi prima di passare al TTL successivo.
            continue                            # Salta il resto del ciclo e passa direttamente al prossimo valore di ttl.

        hop = hops[ttl - 1]                     # Recupera l'hop corrispondente al TTL (indice 0 per TTL=1, quindi ttl - 1).
        probe_outputs: List[str] = []           # Lista che conterrà il risultato formattato di ciascuna sonda per questo hop.

        for _ in range(probes_per_hop):         # Ciclo interno: esegue una sonda alla volta ("_" indica una variabile indice non usata).
            if random.random() < hop.loss_prob: # Estrae un float in [0.0, 1.0): se è minore di loss_prob, la sonda è persa.
                probe_outputs.append("*")       # Registra un timeout ("*") per la sonda persa.
            else:                               # Altrimenti la sonda riceve una risposta simulata.
                # Variazione realistica attorno al RTT base dell'hop  # Commento sul calcolo della variabilità di latenza.
                jitter = random.gauss(0, max(0.5, hop.base_rtt_ms * 0.12))
                                                # Calcola lo scarto (jitter) con distribuzione normale: media 0, deviazione standard almeno 0.5 ms o 12% del RTT base.
                rtt = max(0.2, hop.base_rtt_ms + jitter)
                                                # Somma il jitter al RTT base e impone un minimo di 0.2 ms per evitare valori nulli o negativi.
                if rtt > timeout_ms:            # Verifica se il RTT simulato supera la soglia di timeout impostata.
                    probe_outputs.append("*")   # Se supera timeout_ms, segna timeout ("*").
                else:                           # Se rientra nei tempi limite:
                    probe_outputs.append(f"{rtt:.2f} ms")
                                                # Formatta il RTT con 2 decimali seguito da " ms" e lo aggiunge alla lista.

        hop_label = f"{hop.hostname} ({hop.ip})" if hop.hostname != hop.ip else hop.ip
                                                # Se hostname e ip sono diversi mostra "hostname (ip)", altrimenti solo ip.
        print(f"{ttl:2d}  {hop_label:<36}  " + "  ".join(f"{p:>9s}" for p in probe_outputs))
                                                # Stampa riga formattata: TTL (2 cifre), nome/IP (allineato a sinistra su 36 char) e risultati sonde (9 char a destra).

        time.sleep(delay_between_hops)          # Pausa breve prima di passare al TTL successivo.

        # Interrompe quando si raggiunge il target finale  # Commento sulla condizione di arresto anticipato.
        if hop.ip == target or hop.hostname == target:
                                                # Controlla se l'hop appena stampato coincide con il target (per IP o per hostname).
            print(f"\n[+] Destinazione {target} raggiunta al TTL {ttl}.")
                                                # Stampa il messaggio di conferma del raggiungimento della destinazione.
            return                              # Termina immediatamente la funzione simulate_traceroute.

    print(f"\n[!] Raggiunto max_ttl ({max_ttl}) senza confermare la destinazione {target}.")
                                                # Se il ciclo finisce senza aver incontrato il target, avvisa che max_ttl è stato esaurito.


if __name__ == "__main__":                      # Esegue questo blocco solo se il file/cella viene avviato direttamente (non importato come modulo).
    # Esempio di percorso simulato verso un host remoto  # Commento introduttivo ai dati di test.
    simulated_path = [                          # Definisce una lista di 5 hop che rappresentano il percorso verso la destinazione.
        Hop(ip="10.0.0.1", hostname="gw-local.lab", base_rtt_ms=1.2, loss_prob=0.0),
                                                # Hop 1 (TTL=1): gateway locale, ~1.2 ms, 0% perdita.
        Hop(ip="172.16.251.140", hostname="agg-router-1.lab", base_rtt_ms=4.8, loss_prob=0.02),
                                                # Hop 2 (TTL=2): router di aggregazione su subnet privata 172.16.0.0/12, ~4.8 ms, 2% perdita.
        Hop(ip="198.51.100.1", hostname="core-pe1.isp.net", base_rtt_ms=14.5, loss_prob=0.15),
                                                # Hop 3 (TTL=3): router core (IP TEST-NET-2 RFC 5737), ~14.5 ms, 15% perdita.
        Hop(ip="198.51.100.42", hostname="edge-fw2.isp.net", base_rtt_ms=22.1, loss_prob=0.05),
                                                # Hop 4 (TTL=4): firewall/edge router, ~22.1 ms, 5% perdita.
        Hop(ip="93.184.216.34", hostname="example.com", base_rtt_ms=28.4, loss_prob=0.0),
                                                # Hop 5 (TTL=5): destinazione finale ("example.com"), ~28.4 ms, 0% perdita.
    ]

    simulate_traceroute(                        # Avvia la simulazione passando i parametri configurati.
        target="example.com",                   # Destinazione da raggiungere (coincide con l'hostname del 5° hop).
        hops=simulated_path,                    # Percorso di hop definito sopra.
        max_ttl=10,                             # Limite massimo di 10 TTL (qui ci si fermerà prima, al TTL 5).
        probes_per_hop=3,                       # 3 sonde per ogni hop.
    )                                           # Chiude la chiamata a simulate_traceroute.
