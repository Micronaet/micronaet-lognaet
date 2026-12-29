# -*- coding: utf-8 -*-
###############################################################################
#
# OpenERP, Open Source Management Solution
# Copyright (C) 2001-2015 Micronaet S.r.l. (<http://www.micronaet.it>)
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as
# published by the Free Software Foundation, either version 3 of the
# License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.
#
###############################################################################

import re
import os
import glob
import pdb
import pandas as pd
from datetime import datetime


# Funzione di analisi del singolo file (leggermente modificata per l'output in DataFrame)
def analizza_log_di_stato(percorso_file_log):
    """
    Legge e analizza un file di log di stato di Windows.
    Restituisce un dizionario piatto con le informazioni chiave.
    """
    
    # Dizionario che conterrà i dati in formato "piatto" per la riga del DataFrame
    dati_piatti = {}
    
    try:
        # Test on: 'cp1252' 'utf-8' 'utf-16' 'utf-16-le'
        with open(percorso_file_log, 'r', encoding='latin-1') as f:
            contenuto = f.read()
    except Exception as e:
        print(f"ERRORE durante la lettura del file {os.path.basename(percorso_file_log)}: {e}")
        return None

    # 1. Estrazione Intestazione (saranno le colonne iniziali)
    match_pc = re.search(r"Rapporto di Stato Sistema - (.*)", contenuto)
    match_utente = re.search(r"Utente Esecuzione: (.*)", contenuto)
    match_data = re.search(r"Data/Ora Esecuzione: (.*)", contenuto)
    
    # Aggiunge i dati chiave al dizionario piatto
    dati_piatti['Nome Computer'] = match_pc.group(1).strip() if match_pc else 'N/A'
    dati_piatti['Utente Esecuzione'] = match_utente.group(1).strip() if match_utente else 'N/A'
    
    if match_data:
        try:
            # Tenta di convertire la data/ora per avere una colonna pulita
            data_str = match_data.group(1).strip()
            # La formattazione può variare, si tenta di normalizzare
            dati_piatti['Data/Ora Log'] = pd.to_datetime(data_str, errors='coerce', dayfirst=True)
        except:
            dati_piatti['Data/Ora Log'] = data_str
    else:
        dati_piatti['Data/Ora Log'] = 'N/A'

    # Suddivide il file in sezioni
    sezioni = re.split(r'\s*##\s*(.*?)\s*---+', contenuto, re.DOTALL)
    
    for i in range(1, len(sezioni), 2):
        titolo_sezione = sezioni[i].strip()
        contenuto_sezione = sezioni[i+1]

        # 2. INFORMAZIONI GENERALI DI SISTEMA (systeminfo)
        if "INFORMAZIONI GENERALI DI SISTEMA" in titolo_sezione:
        
            # --- Cattura la riga del processore ([01]:...) ---
            # Cerchiamo [XX]: seguito da qualsiasi testo fino alla fine della riga.
            match_cpu = re.search(r'\[01\]:\s*(.*)', contenuto_sezione)
            
            if match_cpu:
                # Se trovato, salviamo la descrizione completa della CPU
                dati_piatti['Processore Dettaglio'] = match_cpu.group(1).strip()        
                
            for riga in contenuto_sezione.split('\n'):
                if ":" in riga:
                    chiave, valore = riga.split(':', 1)
                    
                    # Ignoriamo la prima riga "Processore:" che è generica.
                    if "Processore" in chiave.strip():
                         continue
                         
                    # Aggiungiamo solo informazioni chiave (es. OS, Produttore)
                    if any(k in chiave.strip() for k in [
                            "Nome SO", "Numero di serie", "Modello sistema", "Processore", "Memoria fisica totale",
                            "Dominio", "Sistema operativo", "Produttore", "Data di installazione originale"]):
                         dati_piatti[chiave.strip()] = valore.strip()


        # 3. STATO DEL DISCO (wmic logicaldisk)
        elif "STATO DEL DISCO" in titolo_sezione:
            # Cerchiamo i dati del disco C: o dell'unità principale se non specificata
            blocchi_disco = re.findall(r'(\w+)=(.*?)\n', contenuto_sezione, re.DOTALL)
            
            # Uniamo i blocchi di un singolo disco (C:)
            disco_corrente = {}
            for chiave, valore in blocchi_disco:
                if chiave == "Caption" and disco_corrente: # Trovato l'inizio del prossimo disco
                    break
                
                # Normalizza i valori di dimensione in GB
                if chiave in ["Size", "Freespace"] and valore.isdigit():
                    valore_gb = round(int(valore) / (1024**3), 2)
                    disco_corrente[chiave] = valore_gb # Salviamo come numero per Excel
                else:
                    disco_corrente[chiave] = valore.strip()
                
                if chiave == "Caption" and disco_corrente['Caption'].upper() == 'C:':
                    # Aggiungiamo solo i dati del disco C: per semplicità nella riga singola
                    for k, v in disco_corrente.items():
                        dati_piatti[f'Disco C: {k}'] = v
                    break # Passa oltre se trovato il disco C:

        # 4. STATO DELLA MEMORIA (wmic OS)
        elif "STATO DELLA MEMORIA" in titolo_sezione:
            blocchi_memoria = re.findall(r'(\w+)=(.*?)\n', contenuto_sezione, re.DOTALL)
            for chiave, valore in blocchi_memoria:
                # Normalizza i valori di memoria da KB a GB
                if valore.isdigit():
                    valore_gb = round(int(valore) / 1024**2, 2)
                    dati_piatti[f'Memoria {chiave}'] = valore_gb # Salviamo come numero
                else:
                    dati_piatti[f'Memoria {chiave}'] = valore.strip()
        
        # 5. INFORMAZIONI DI RETE (Indirizzo IP)
        elif "INFORMAZIONI DI RETE" in titolo_sezione:

            # Cerchiamo l'indirizzo IPv4 principale
            match_ipv4 = re.search(r'Indirizzo IPv4.*?:\s*(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}).*', contenuto_sezione)
            dati_piatti['Indirizzo IP'] = match_ipv4.group(1) if match_ipv4 else 'N/A'
            # --- Indirizzo Fisico (Nuova Aggiunta) ---

            # Cerca etichetta 'Indirizzo fisico', salta i caratteri nel mezzo, trova i due punti, e cattura il MAC Address.
            # Il pattern cattura gruppi di due caratteri esadecimali separati da trattini o due punti.
            mac_pattern = r'Indirizzo fisico.*?:\s*([0-9A-Fa-f]{2}[-:][0-9A-Fa-f]{2}[-:][0-9A-Fa-f]{2}[-:][0-9A-Fa-f]{2}[-:][0-9A-Fa-f]{2}[-:][0-9A-Fa-f]{2})'
            match_mac = re.search(mac_pattern, contenuto_sezione, re.IGNORECASE)
            
            # Se la ricerca fallisce, potremmo provare un pattern più semplice in caso di variazioni.
            if match_mac:
                dati_piatti['Indirizzo Fisico (MAC)'] = match_mac.group(1).upper()
            else:
                dati_piatti['Indirizzo Fisico (MAC)'] = 'N/A'
    return dati_piatti


def consolida_in_excel(percorso_cartella_log, nome_file_excel="Riepilogo_Stato_Sistemi.xlsx"):
    """
    Legge tutti i file di log in una cartella, li analizza e crea un file Excel.
    """
    # Lista che conterrà i dizionari piatti di tutti i computer
    lista_dati = []
    
    # 1. Trova tutti i file di log
    modello_file = os.path.join(percorso_cartella_log, "Stato_*.txt")
    tutti_i_file = glob.glob(modello_file)
    
    if not tutti_i_file:
        print(f"Nessun file di log trovato in: {percorso_cartella_log}. Impossibile creare l'Excel.")
        return

    print(f"Trovati {len(tutti_i_file)} file di log. Inizio l'analisi...")

    # 2. Analizza ogni file
    for percorso_file in tutti_i_file:
        dati_computer = analizza_log_di_stato(percorso_file)
        # pdb.set_trace()
        if dati_computer:
            lista_dati.append(dati_computer)
            print(f"Analizzato con successo: {dati_computer.get('Nome Computer', 'Sconosciuto')}")

    if not lista_dati:
        print("Nessun dato valido analizzato.")
        return

    # 3. Conversione in DataFrame
    df = pd.DataFrame(lista_dati)

    # 4. Ordina le colonne per avere le informazioni chiave all'inizio
    colonne_chiave = ['Nome Computer', 'Utente Esecuzione', 'Data/Ora Log', 'Indirizzo IP']
    
    # Riordina per mettere le colonne chiave all'inizio, poi tutte le altre
    colonne_esistenti = [col for col in colonne_chiave if col in df.columns]
    altre_colonne = [col for col in df.columns if col not in colonne_chiave]
    df = df[colonne_esistenti + altre_colonne]
    
    # 5. Esportazione in Excel
    percorso_excel = os.path.join(percorso_cartella_log, nome_file_excel)
    
    try:
        df.to_excel(percorso_excel, index=False, engine='openpyxl')
        print(f"\n✅ File Excel creato con successo! Trovabile in:\n{percorso_excel}")
    except Exception as e:
        print(f"\nERRORE durante la scrittura del file Excel: {e}")
        print("Assicurati che il file non sia già aperto da un altro programma.")


# Start:
if __name__ == "__main__":
    # Data folder:
    PERCORSO_CARTELLA_LOG = r"./data"  
    consolida_in_excel(PERCORSO_CARTELLA_LOG)
