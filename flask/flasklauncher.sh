#!/usr/bin/env bash
#Launch photo booth python script at startup

cd /
cd home/minutepapillons/photomaiton/flask
#sudo rm -rf captures
source activatevenv.sh
flask run --host="0.0.0.0"
#python main.py
cd /
