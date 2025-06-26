import cups
from pathlib import Path
from library import BASE_CAPTURE_FOLDER
from PIL import Image
from tempfile import mktemp
import json
import sys
import os
import logging

base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'base'))
sys.path.append(base_path)

#config json
#config_path = Path(base_path, "config.json")
#with open(config_path, "r") as f:
#    CONFIG = json.load(f)
#
#FORMAT  = CONFIG['format']

CAPTURE_FOLDER = BASE_CAPTURE_FOLDER

def print_image(capture_uuid, FORMAT):
    # impression
    #logging.info("Print Image - start")

    # Set up CUPS
    conn = cups.Connection()
    printers = conn.getPrinters()
    printer_name = list(printers.keys())[0]
    cups.setUser("pi")

    # Save data to a temporary file
    CAPTURE_PATH = Path(CAPTURE_FOLDER, str(capture_uuid))
    imgPrint = Image.open(os.path.join(CAPTURE_PATH, "print.jpg"))

    output = mktemp(prefix="jpg")
    imgPrint.save(output, format="jpeg")


    # Options d'impression incluant le nombre de copies
    if FORMAT == "10x15Paysage":
        print_options = {
            'PageSize': 'w288h432'  # 10x15
        }
    else:
        print_options = {
            'PageSize': 'w288h432-div2'  # 2 x 2x3
        }
    
    print_id = conn.printFile(printer_name, output, "nofilterbooth", print_options)
    imgPrint.close()
    
    logging.info("Print Image - print id: " + str(print_id))
    # Wait until the job finishes
    # from time import sleep
    # while conn.getJobs().get(print_id, None):
    # sleep(1)