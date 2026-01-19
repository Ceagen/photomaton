'''
Python Script to interface MDB-USB as master with cashless reader as slave.
<<<<<<< HEAD
It is advised to run with high permissions.

Accepts following arguments (default):
    -debug or -d   (0)            1=debug mode   0=only essential prints
    -port or -p    (/dev/ttyACM0) chooses serial port for communication 
    -output or -o  (1)            0=supress all output to console.
example (on linux): sudo python3 mdb_dialogV5.py -d 1 -p /dev/ttyACM2 -o 1

Created 6 Sep 2019 by João Costa & João Amaral - QibaConnect LDA
'''

import serial,io
import time
import argparse,sys,os
import os

VEND_TIMEOUT = 10 #SECONDS

# read from serial and block code execution
def readNWait():
    
    global sio

    for i in range(5): #wait for 500 msecs
        
        buf = sio.readline()
        
        if debug:
            print("Read: " + buf + "\n")

        if len(buf)>0:
            break
        else:
            #print("Waiting for serial port...")
            time.sleep(0.1)
         

    return buf

def write2Serial(message):

    sio.write(message + "\n")
    sio.flush()



#parse argument from user input
def parse_arguments():
    parser = argparse.ArgumentParser(allow_abbrev=True)
    parser.add_argument('-debug', dest='debug',type=int,default=False)
    parser.add_argument('-port',dest='port', type=str,default='/dev/ttyACM0')
    parser.add_argument('-output',dest='console_out', type=int,default=1)
    args = parser.parse_args()
    debug=bool(args.debug)

    if not args.console_out:
        sys.stdout = open(os.devnull, "w") #Disable all output
        
    if debug:print('Debug Activated!')

    return args,debug

def closeSerial():

    
    global ser
    ser.close()

# initial serial port configuration
def initserial():
    
    global sio
    global ser

    ser = serial.Serial()
    
    ser.baudrate = 115200
    
    ser.timeout = 1
    
    ser.port = args.port  # choose USB PORT - default=/dev/ttyACM0
    
    ser.open()  # open serial comunication
    
    time.sleep(1)  # wait for serial comunication to be established

    sio = io.TextIOWrapper(io.BufferedRWPair(ser, ser))

    return ser
      # pass the handler

def writeNReadLn(message):

    if debug: 
        print("Sending: "+message)
    
    write2Serial(message)

    buff = readNWait()
    return buff



#Init MDB master and slave (reader device)
def init_devices():

    res = writeNReadLn("D,2")  # start the master device in Direct Vend mode
    if res.find('D,ERR,"cashless master is on"') != -1:
        print("Restarting Cashless...")
        write2Serial("D,0")  # Master Device was already enabled. Restart it
        write2Serial("D,2") 

        
        res = readNWait()

    
    while res.find('d,STATUS,INIT') == -1:  #Wait for cashless reader (slave) to respond
        print('Waiting for STATUS = INIT. Please enable the reader...')
        res = readNWait()
    
    write2Serial("D,READER,1")  # Enable the reader
    while res.find('d,STATUS,IDLE') == -1 :  #Wait for cashless reader (slave) to be IDLE
        print('Waiting for STATUS = IDLE...')
        res = readNWait()
    if debug: print("Slave device is IDLE...")


#detect if cashless device supports direct vend or not. Returns: false if not, response if yes
def detectDirectVend(amount,product):
    res = writeNReadLn("D,REQ,"+amount+","+product)  # Request Vending
    
    if  'd,ERR,"-1"' in res :  #Normal device returns error
        return False
    elif 'd,STATUS,VEND' in res: #to test with normal MDB as slave,put here len(res)>5
        return res
    else:
        exit('Unknown response by the slave. Exiting...')

#if device dont supports direct vend, call this function
def normalVend(amount, product):
    print('Please insert payment media in the cashless device...')

    req_str="D,REQ,"+amount+","+product+"\n"
    
    res=readNWait()

    if debug:
        print(res)
    
    if res.find('d,STATUS,CREDIT,')!=-1:
        
        cash= res[res.find('d,STATUS,CREDIT,')+16:len(res)-3]
        
        print('Media Detected with '+cash)
        
        if float(cash)>=float(amount):
        
            res = writeNReadLn(req_str)
        
            if res.find('d,STATUS,VEND')!=-1:
        
                endTransaction(amount,product,res)
        
            else:
        
                exit('Bad Response from the reader. Exiting...')

        else:
        
            exit('Payment media has no sufficient funds to purchase the desired product.\nExiting...')
    
    else:
    
        exit('Bad Response from the reader. Exiting...')


#Call this function when waiting for confirmation by the slave device)
def endTransaction(amount,product,response):
    print('Waiting for transaction to be confirmed...')
    # Joao Amaral , this read is actually made in main ,
    # so no need to wait again res=read_and_wait(ser)

    print("readNWait RES:" + response +"\n")

    if response.find('SUCCESS')!=-1 or response.find('d,STATUS,RESULT,1')!=-1 :
        print('Success! Deviced was charged for '+amount+', for product '+product)
        # envoi de l'ordre au serveur de démarrer la session photo avec timeout
        # si ok
        res = writeNReadLn("D,END")
        #sinon
        print('Annulation transaction')
        res = writeNReadLn("D,END, -1")
    elif response.find('FAILED')!=-1 or response.find('d,STATUS,RESULT,-1')!=-1:
        print('Transaction Denied by cashless device!')
    else:
        print('Transaction Failed!')
    if debug:
        print('Going back to IDLE state...')
    

#Disable the slave, master and close serial port.
def end_comunication():
    writeNReadLn("D,READER,0")  # Disable the reader (slave)
    writeNReadLn("D,0")  # Disable the host (master)
    closeSerial()
    
def cancelTransaction():

    res = writeNReadLn("D,REQ,-1")
    if debug:
        print("Transaction cancelled:" + res)
# Main
if __name__ == "__main__":
    args,debug=parse_arguments() #parse user input
    print("Initializing serial port: "+args.port)
    ser = initserial()
    if  ser.is_open:
        init_devices()                
        #amount,product=input("Enter the amount and the product to dispense, separated by a space and hit enter\n(ex.:1.2 10): ").strip().split() #wait for user input
        #print(amount)
        #print(product)
        amount='0.16'
        product='1'
        while True:
            direct = detectDirectVend(amount,product)        
            if not direct: #Automatically falls back to D,1 (normal Vend) and proceed
                normalVend(amount,product)  
            else: #Direct Vend detected
                if debug:
                    print('Direct Vend detected')
                
                while True:
                    res = readNWait()
                    print(res)
                    if res.find("d,STATUS,RESULT,") != -1:
                        endTransaction(amount,product,res)
                        break
                    #elif i == VEND_TIMEOUT:
                    #    cancelTransaction()
                    else:
                        time.sleep(1)
                init_devices()
        end_comunication()
        
        print("Finished...")
    else:
        print("Failed to open Serial port")
=======
Adapté pour fonctionner en tant que module thread-safe avec callback.

Usage:
    manager = MDBManager(callback=ma_fonction_callback)
    manager.start()
    manager.start_payment(1.50)  # Montant en euros
'''

import serial
import io
import time
import argparse
import sys
import os
import threading
import queue
import logging

VEND_TIMEOUT = 10  # SECONDES

# Variables globales
ser = None
sio = None
debug = False
args = None

class MDBManager:
    """Manager thread-safe pour les transactions MDB"""
    
    def __init__(self, port='/dev/ttyACM0', debug_mode=False, callback=None):
        """
        Initialiser le manager MDB
        
        Args:
            port: Port série (défaut: /dev/ttyACM0)
            debug_mode: Mode debug
            callback: Fonction callback appelée avec (event, data)
                     event: 'PAYMENT_APPROVED', 'PAYMENT_FAILED'
                     data: Montant de la transaction
        """
        self.port = port
        self.debug = debug_mode
        self.callback = callback
        self.payment_queue = queue.Queue()
        self.running = False
        self.worker_thread = None
        self.current_transaction = None
        self.initialized = False
        
        # Configuration du logging
        self.logger = logging.getLogger('MDBManager')
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            self.logger.setLevel(logging.DEBUG if debug_mode else logging.INFO)
    
    def start(self):
        """Démarrer le manager et initialiser la communication série"""
        if self.running:
            self.logger.warning("Manager déjà en cours d'exécution")
            return False
            
        try:
            # Initialiser la communication série
            global ser, sio, debug, args
            debug = self.debug
            
            # Simuler les arguments pour la compatibilité
            class Args:
                def __init__(self, port, debug):
                    self.port = port
                    self.debug = debug
                    self.console_out = 1
            
            args = Args(self.port, int(self.debug))
            
            ser = serial.Serial()
            ser.baudrate = 115200
            ser.timeout = 1
            ser.port = self.port
            
            self.logger.info(f"Ouverture du port série: {self.port}")
            ser.open()
            time.sleep(1)  # Attendre l'établissement de la communication
            
            sio = io.TextIOWrapper(io.BufferedRWPair(ser, ser))
            
            # Initialiser les appareils MDB
            self._init_devices()
            
            self.running = True
            self.worker_thread = threading.Thread(target=self._worker, daemon=True)
            self.worker_thread.start()
            
            self.initialized = True
            self.logger.info("MDB Manager démarré avec succès")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur démarrage MDB Manager: {str(e)}")
            self.stop()
            return False
    
    def stop(self):
        """Arrêter le manager et fermer la communication"""
        self.running = False
        if self.worker_thread:
            self.payment_queue.put(('STOP', None))
            self.worker_thread.join(timeout=5)
        
        if self.initialized:
            self._end_communication()
        
        if ser and ser.is_open:
            ser.close()
            
        self.logger.info("MDB Manager arrêté")
    
    def start_payment(self, amount):
        """
        Démarrer une transaction de paiement
        
        Args:
            amount: Montant en euros (ex: 1.50)
        """
        if not self.initialized:
            self.logger.error("Manager non initialisé")
            if self.callback:
                self.callback('PAYMENT_FAILED', {'error': 'Manager non initialisé', 'amount': amount})
            return False
            
        if self.current_transaction:
            self.logger.warning("Transaction déjà en cours")
            return False
            
        self.logger.info(f"Démarrage transaction: {amount}€")
        self.current_transaction = {
            'amount': amount,
            'product': '1',
            'start_time': time.time(),
            'status': 'pending'
        }
        
        self.payment_queue.put(('START_PAYMENT', amount))
        return True
    
    def confirm_service(self):
        """Confirmer que le service a été délivré avec succès"""
        if not self.current_transaction:
            self.logger.warning("Aucune transaction en cours à confirmer")
            return False
            
        if self.current_transaction['status'] != 'approved':
            self.logger.warning(f"Transaction non approuvée (status: {self.current_transaction['status']})")
            return False
            
        self.logger.info("Confirmation du service")
        self.payment_queue.put(('CONFIRM_SERVICE', None))
        return True
    
    def cancel_service(self):
        """Annuler le service (en cas d'erreur)"""
        if not self.current_transaction:
            self.logger.warning("Aucune transaction en cours à annuler")
            return False
            
        self.logger.info("Annulation du service")
        self.payment_queue.put(('CANCEL_SERVICE', None))
        return True
    
    def _worker(self):
        """Thread worker pour gérer les transactions"""
        self.logger.info("Thread worker démarré")
        
        while self.running:
            try:
                cmd, data = self.payment_queue.get(timeout=0.5)
                
                if cmd == 'STOP':
                    break
                elif cmd == 'START_PAYMENT':
                    self._process_payment(data)
                elif cmd == 'CONFIRM_SERVICE':
                    self._confirm_transaction()
                elif cmd == 'CANCEL_SERVICE':
                    self._cancel_transaction()
                    
            except queue.Empty:
                # Pas de timeout global, le terminal CB gère son propre timeout
                continue
                
            except Exception as e:
                self.logger.error(f"Erreur dans worker: {str(e)}")
                
        self.logger.info("Thread worker terminé")
    
    def _process_payment(self, amount):
        """Traiter un paiement"""
        self.logger.info(f"Traitement paiement: {amount}€")
        
        try:
            # Réinitialiser les appareils
            self._init_devices()
            
            # Détecter si le terminal supporte le Direct Vend
            direct = self._detect_direct_vend(str(amount), "1")
            
            if not direct:
                # Mode normal (attente carte/pièces)
                self._normal_vend(str(amount), "1")
            else:
                # Mode Direct Vend
                self._direct_vend(str(amount), "1")
                
        except Exception as e:
            self.logger.error(f"Erreur traitement paiement: {str(e)}")
            if self.callback:
                self.callback('PAYMENT_FAILED', {
                    'error': str(e),
                    'amount': amount
                })
            self.current_transaction = None
    
    def _direct_vend(self, amount, product):
        """Traiter un paiement en mode Direct Vend"""
        self.logger.info("Mode Direct Vend détecté")
        
        while self.running and self.current_transaction:
            try:
                res = self._read_wait()
                if not res:
                    time.sleep(0.1)
                    continue
                    
                self.logger.debug(f"Réponse MDB: {res}")
                
                # Vérifier le résultat de la transaction
                if "d,STATUS,RESULT," in res:
                    if "d,STATUS,RESULT,1" in res or "SUCCESS" in res:
                        # Paiement accepté !
                        self.logger.info(f"Paiement accepté: {amount}€")
                        self.current_transaction['status'] = 'approved'
                        
                        if self.callback:
                            self.callback('PAYMENT_APPROVED', {
                                'amount': float(amount),
                                'timestamp': time.time(),
                                'response': res.strip()
                            })
                        
                        # Attendre confirmation du service
                        # Le terminal CB attend maintenant notre réponse
                        break
                        
                    else:
                        # Paiement refusé
                        self.logger.warning(f"Paiement refusé: {res}")
                        self.current_transaction['status'] = 'failed'
                        
                        if self.callback:
                            self.callback('PAYMENT_FAILED', {
                                'amount': float(amount),
                                'reason': 'Transaction refusée par le terminal',
                                'response': res.strip()
                            })
                        
                        # Réinitialiser pour prochaine transaction
                        self._reset_for_next_transaction()
                        break
                        
            except Exception as e:
                self.logger.error(f"Erreur lecture MDB: {str(e)}")
                time.sleep(0.5)
    
    def _normal_vend(self, amount, product):
        """Mode normal (pour terminaux sans Direct Vend)"""
        self.logger.info("Mode normal - Attente insertion carte/pièces...")
        
        req_str = f"D,REQ,{amount},{product}\n"
        
        try:
            # Attendre crédit
            while self.running and self.current_transaction:
                res = self._read_wait()
                if not res:
                    time.sleep(0.1)
                    continue
                    
                self.logger.debug(f"Réponse MDB (normal): {res}")
                
                if 'd,STATUS,CREDIT,' in res:
                    # Détecter le montant inséré
                    try:
                        credit_str = res[res.find('d,STATUS,CREDIT,')+16:len(res)-3]
                        cash = float(credit_str)
                        self.logger.info(f"Crédit détecté: {cash}€")
                        
                        if cash >= float(amount):
                            # Assez d'argent, démarrer la vente
                            res_vend = self._write_read(req_str.strip())
                            
                            if 'd,STATUS,VEND' in res_vend:
                                # Transaction en attente de confirmation
                                self.logger.info("Vente démarrée, attente résultat...")
                                # Continuer à écouter le résultat
                                continue
                            
                    except (ValueError, IndexError) as e:
                        self.logger.error(f"Erreur parsing crédit: {str(e)}")
                        
                elif "d,STATUS,RESULT," in res:
                    # Résultat de la transaction
                    if "d,STATUS,RESULT,1" in res or "SUCCESS" in res:
                        self.logger.info(f"Paiement accepté (normal): {amount}€")
                        self.current_transaction['status'] = 'approved'
                        
                        if self.callback:
                            self.callback('PAYMENT_APPROVED', {
                                'amount': float(amount),
                                'timestamp': time.time(),
                                'mode': 'normal',
                                'response': res.strip()
                            })
                        break
                    else:
                        self.logger.warning(f"Paiement refusé (normal): {res}")
                        self.current_transaction['status'] = 'failed'
                        
                        if self.callback:
                            self.callback('PAYMENT_FAILED', {
                                'amount': float(amount),
                                'reason': 'Transaction refusée',
                                'mode': 'normal',
                                'response': res.strip()
                            })
                        
                        self._reset_for_next_transaction()
                        break
                        
        except Exception as e:
            self.logger.error(f"Erreur mode normal: {str(e)}")
            if self.callback:
                self.callback('PAYMENT_FAILED', {
                    'amount': float(amount),
                    'error': str(e),
                    'mode': 'normal'
                })
            self.current_transaction = None
    
    def _confirm_transaction(self):
        """Confirmer la transaction après service réussi"""
        if not self.current_transaction or self.current_transaction['status'] != 'approved':
            self.logger.warning("Tentative de confirmation sans transaction approuvée")
            return False
            
        try:
            self.logger.info("Finalisation transaction après service réussi")
            
            # Envoyer la commande de fin (confirmation)
            res = self._write_read("D,END")
            self.logger.debug(f"Confirmation transaction: {res}")
            
            if 'SUCCESS' in res or 'd,STATUS,IDLE' in res:
                transaction = self.current_transaction.copy()
                self._reset_for_next_transaction()
                
                self.logger.info(f"Transaction {transaction['amount']}€ confirmée avec succès")
                return True
            else:
                self.logger.error(f"Erreur confirmation: {res}")
                return False
                
        except Exception as e:
            self.logger.error(f"Erreur confirmation transaction: {str(e)}")
            return False
    
    def _cancel_transaction(self):
        """Annuler la transaction après échec de service"""
        if not self.current_transaction:
            self.logger.warning("Aucune transaction à annuler")
            return False
            
        try:
            self.logger.info("Annulation transaction")
            
            # Envoyer commande d'annulation
            res = self._write_read("D,END,-1")
            self.logger.debug(f"Annulation: {res}")
            
            transaction = self.current_transaction.copy()
            self._reset_for_next_transaction()
            
            self.logger.info(f"Transaction {transaction['amount']}€ annulée")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur annulation transaction: {str(e)}")
            return False
    
    def _reset_for_next_transaction(self):
        """Réinitialiser pour la prochaine transaction"""
        if self.current_transaction:
            self.logger.debug(f"Réinitialisation transaction {self.current_transaction['amount']}€")
        self.current_transaction = None
        
        # Remettre le terminal en état IDLE
        #try:
        #    self._init_devices()
        #except Exception as e:
        #    self.logger.error(f"Erreur réinitialisation terminal: {str(e)}")
    
    # Méthodes de communication série
    
    def _read_wait(self):
        """Lire depuis le port série avec attente"""
        global sio
        
        for i in range(5):  # Attendre 500ms max
            try:
                buf = sio.readline()
                
                if buf and len(buf) > 0:
                    if self.debug:
                        self.logger.debug(f"Read: {buf}")
                    return buf
                else:
                    time.sleep(0.1)
            except Exception as e:
                self.logger.error(f"Erreur lecture série: {str(e)}")
                return ""
        
        return ""
    
    def _write_serial(self, message):
        """Écrire sur le port série"""
        global sio
        
        if self.debug:
            self.logger.debug(f"Write: {message}")
        
        try:
            sio.write(message + "\n")
            sio.flush()
        except Exception as e:
            self.logger.error(f"Erreur écriture série: {str(e)}")
    
    def _write_read(self, message):
        """Écrire et lire une réponse"""
        self._write_serial(message)
        return self._read_wait()
    
    def _init_devices(self):
        """Initialiser les appareils MDB"""
        res = self._read_wait()
        self.logger.info("Init res: " + res)
        if 'd,STATUS,IDLE' in res:
            self.logger.info("Appareils MDB déjà initialisés (IDLE)")
            return
        
        self.logger.info("Initialisation appareils MDB...")
        
        # Démarrer le master en mode Direct Vend
        res = self._write_read("D,2")
        
        if 'D,ERR,"cashless master is on"' in res:
            self.logger.info("Redémarrage Cashless...")
            self._write_serial("D,0")
            self._write_serial("D,2")
            res = self._read_wait()
        
        # Attendre INIT du slave
        start_time = time.time()
        while 'd,STATUS,INIT' not in res:
            if time.time() - start_time > 30:  # Timeout 30s pour l'initialisation
                self.logger.error("Timeout initialisation MDB")
                raise Exception("Timeout initialisation MDB")
                
            self.logger.debug("Attente STATUS = INIT...")
            res = self._read_wait()
            time.sleep(1)
        
        # Activer le reader
        self._write_serial("D,READER,1")
        
        # Attendre IDLE
        start_time = time.time()
        while 'd,STATUS,IDLE' not in res:
            if time.time() - start_time > 30:  # Timeout 30s pour IDLE
                self.logger.error("Timeout attente IDLE")
                raise Exception("Timeout attente IDLE")
                
            self.logger.debug("Attente STATUS = IDLE...")
            res = self._read_wait()
            time.sleep(1)
        
        self.logger.info("Appareils MDB initialisés (IDLE)")
    
    def _detect_direct_vend(self, amount, product):
        """Détecter si le terminal supporte Direct Vend"""
        res = self._write_read(f"D,REQ,{amount},{product}")
        
        if 'd,ERR,"-1"' in res:
            self.logger.info("Terminal ne supporte pas Direct Vend")
            return False
        elif 'd,STATUS,VEND' in res:
            self.logger.info("Terminal supporte Direct Vend")
            return True
        else:
            self.logger.warning(f"Réponse inconnue pour détection Direct Vend: {res}")
            return False
    
    def _end_communication(self):
        """Terminer la communication MDB"""
        try:
            if self.current_transaction:
                self._cancel_transaction()
                
            self._write_read("D,READER,0")  # Désactiver le reader
            self._write_read("D,0")         # Désactiver le host
            self.logger.info("Communication MDB terminée")
        except Exception as e:
            self.logger.error(f"Erreur fin communication: {str(e)}")

# Fonctions de compatibilité pour l'ancien code
def initCB(port='/dev/ttyACM0', debug_mode=False):
    """Fonction de compatibilité - Initialiser MDB"""
    manager = MDBManager(port=port, debug_mode=debug_mode)
    return manager

# Mode standalone pour tests
if __name__ == "__main__":
    print("Test standalone MDB Manager")
    print("=" * 50)
    
    def test_callback(event, data):
        print(f"\n[Callback] Événement: {event}")
        print(f"[Callback] Données: {data}")
        print("-" * 30)
    
    # Créer et démarrer le manager
    manager = MDBManager(port='/dev/ttyACM0', debug_mode=True, callback=test_callback)
    
    if manager.start():
        print("✓ Manager démarré avec succès")
        print("Appuyez sur:")
        print("  1. Démarrer transaction 0.16€")
        print("  2. Confirmer service (après succès)")
        print("  3. Annuler service")
        print("  q. Quitter")
        
        try:
            while True:
                choice = input("\nVotre choix (1-3, q): ").strip().lower()
                
                if choice == '1':
                    success = manager.start_payment(0.16)
                    if success:
                        print("✓ Transaction démarrée")
                    else:
                        print("✗ Échec démarrage transaction")
                        
                elif choice == '2':
                    success = manager.confirm_service()
                    if success:
                        print("✓ Service confirmé")
                    else:
                        print("✗ Échec confirmation")
                        
                elif choice == '3':
                    success = manager.cancel_service()
                    if success:
                        print("✓ Service annulé")
                    else:
                        print("✗ Échec annulation")
                        
                elif choice == 'q':
                    print("Arrêt...")
                    break
                    
                else:
                    print("Choix invalide")
                    
        except KeyboardInterrupt:
            print("\nArrêt par Ctrl+C...")
        finally:
            manager.stop()
            print("Manager arrêté")
    else:
        print("✗ Échec démarrage manager")
>>>>>>> 3dbf1a7b0552a7a7ef9622eecedf4fe8482d22df
