nano /etc/ssh/sshd_config
sudo nano /etc/ssh/sshd_config
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn
from fastapi import FastAPI
app = FastAPI()
@app.get("/")
def read_root():
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
udo apt update && sudo apt upgrade -y
sudo apt install git python3 python3-venv python3-pip -y
lsb_release -a
sudo apt update
python3 --version
sudo apt install python3.12-venv python3-pip -y
pip3 --version
python3 -m venv venv
sudo apt update && sudo apt upgrade -y
ssh-keygen -t ed25519 -C "votre-email@github.com"
ssh-keygen -t ed25519 -C "equinoxial@gmail.com"
cat ~/.ssh/id_ed25519.pub
git clone git@github.com:votre-user/votre-repo.git
git clone git@github.com:equinoxial2/microserveur.git
source /home/equinoxial/venv/bin/activate
/home/equinoxial/venv/bin/python /home/equinoxial/microserveur/main.py
pip install pydantic-settings fastapi[standard] python-binance
/home/equinoxial/venv/bin/python /home/equinoxial/microserveur/main.py
source /home/equinoxial/venv/bin/activate
pip install fastapi[standard] pydantic python-binance  uvicorn
pip install fastapi uvicorn pydantic-settings python-binance
source ~/microserveur/venv/bin/activate
pip install fastapi uvicorn pydantic-settings python-binance
uvicorn main:app --reload
ls
cd microserveur/binance
cd microserveur
ls
uvicorn main:app --reload
sudo apt update && sudo apt install pagekite -y
pagekite.py 8000 monserveur.pagekite.me
pagekite 8000 wwd.pagekite.me
sudo apt install python3.11 python3.11-venv -y
sudo apt update
python3.11 --version
sudo apt install python3.11
curl https://pyenv.run | bash
source /home/equinoxial/venv/bin/activate
/home/equinoxial/venv/bin/python /home/equinoxial/microserveur/main.py
/home/equinoxial/venv/bin/python /home/equinoxial/microserveur/input.py
buy btc 0.1
git status
git init
git remote add origin https://github.com/equinoxial2/vps.git
git branch -M main
git push -u origin main
git branch
git add .
git commit -m "Premier commit"
git config --global user.email "equinoxial@gmail.com"
git commit -m "Premier commit"
git add .
# Nettoyer les erreurs
git rm --cached -r .pyenv
rm -rf microserveur/.git
# Ignorer ce qui ne doit pas être suivi
echo ".pyenv/" >> .gitignore
echo "venv/" >> .gitignore
echo ".vscode-server/" >> .gitignore
echo ".cache/" >> .gitignore
echo "__pycache__/" >> .gitignore
# Ajouter fichiers utiles
git add .
git commit -m "Premier commit : ajout du projet microserveur"
git push -u origin main
git rm --cached -r .ssh
echo ".ssh/" >> .gitignore
git commit --amend --allow-empty -m "Premier commit : ajout du projet microserveur (nettoyé)"
git filter-branch --force --index-filter   "git rm --cached --ignore-unmatch -r .ssh"   --prune-empty --tag-name-filter cat -- --all
git filter-repo --path .ssh --invert-paths
git push -u origin main --force
source /home/equinoxial/venv/bin/activate
curl -X POST http://localhost:8000/orders      -H "Content-Type: application/json"      -d '{
           "command": "Achète 0,5 BTCUSDT au marché",
           "testnet": true
         }'
uvicorn main:app --reload
sudo apt install uvicorn
uvicorn main:app --reload
cd microserveur/binance
cd microserveur
ls
uvicorn main:app --reload
cd ~/microserveur
source venv/bin/activate
uvicorn main:app --reload
curl -X POST http://localhost:8000/orders      -H "Content-Type: application/json"      -d '{
           "command": "Achète 0,01 BTCETH au marché",
           "testnet": true
         }'
uvicorn main:app --reload
cd ~/microserveur
uvicorn main:app --reload
source venv/bin/activate
pip install fastapi uvicorn
uvicorn main:app --reload
sudo netstat -tulpn | grep 8000
kill -9 37458
uvicorn main:app --reload
