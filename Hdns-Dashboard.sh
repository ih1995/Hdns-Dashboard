#! /bin/bash
# Programming and idea by : Iman Homayouni
# GitLab : http://gitlab.homayouni.info/
# Email : iman@homayouni.info
# Last update : Sat, 25 Oct 2025 17:18:20
# Hdns-Dashboard v1.0.0 [main branch]
# -------------------------------------------------------------------------------------------------------------------- #

# checking directory
[ "$(pwd)" != "/opt/Hdns-Dashboard" ] && echo -e "[!] You are not in /opt/Hdns-Dashboard" && exit 1

# change dir to temp
cd /tmp/

# download check-root-privilege project
git -c http.sslVerify=false clone https://gitlab.homayouni.info/homayouni/check-root-privilege -b main

# run check-root-privilege script
bash check-root-privilege/check-root-privilege.sh &> /dev/null
[ "$?" != "0" ] && echo 'Permission denied. use root user' && exit 1

# download find-os-version project
git -c http.sslVerify=false clone https://gitlab.homayouni.info/homayouni/find-os-version -b main

# run find-os-version script
bash find-os-version/find-os-version.sh | grep -i 'focal\|jammy\|noble' &> /dev/null
[ "$?" != "0" ] && echo 'Only focal|jammy|noble distribution [Linux Ubuntu 20.04|22.04|24.04] supported' && exit 1

# back to orig dir
cd /opt/Hdns-Dashboard/

# update packages and install some dependencies
apt-get update
apt-get install python3-flask python3-pandas -y

# copy service file to /etc
cp Hdns-Dashboard.service /etc/systemd/system/

# reload daemon
systemctl daemon-reload

# run service at boot
systemctl enable Hdns-Dashboard

# finaly start service
systemctl start Hdns-Dashboard

# print msg on terminal
echo "[>] ------------------------------------------------------------------------------------- [<]"
echo "[>]  _   _     _                 ____            _     _                         _ "
echo "[>] | | | | __| |_ __  ___      |  _ \  __ _ ___| |__ | |__   ___   __ _ _ __ __| |"
echo "[>] | |_| |/ _\` | '_ \/ __|_____| | | |/ _\` / __| '_ \| '_ \ / _ \ / _\` | '__/ _\` |"
echo "[>] |  _  | (_| | | | \__ \_____| |_| | (_| \__ \ | | | |_) | (_) | (_| | | | (_| |"
echo "[>] |_| |_|\__,_|_| |_|___/     |____/ \__,_|___/_| |_|_.__/ \___/ \__,_|_|  \__,_|"
echo "[>]                                                                                "
echo "[>] You can see service status using : systemctl status Hdns-Dashboard"
echo "[>] You can config program using : /opt/Hdns-Dashboard/Hdns-Dashboard.conf"
echo "[>] You can access to dashboard using : http://0.0.0.0:5000"
echo "[>] ------------------------------------------------------------------------------------- [<]"
