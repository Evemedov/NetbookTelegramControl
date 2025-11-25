#!/bin/bash
set -e

BOT_USER=$USER
BOT_DIR="/opt/tg-bot"
SYSTEMD_FILE="/etc/systemd/system/tg-bot.service"
BIN_FILE="/usr/local/bin/tg-bot"

for f in main.py variables.py commands.py; do
    if [ ! -f "$f" ]; then
      echo "$f not found!"
      exit 1
    fi
done

#
echo "Installing dependencies..."
sudo -u $BOT_USER python -m venv "$BOT_DIR/venv"
sudo -u $BOT_USER "$BOT_DIR/venv/bin/pip" install --upgrade pip
sudo -u $BOT_USER "$BOT_DIR/venv/bin/pip" install python-telegram-bot

# Copying bot
echo "Copying $BOT_DIR"
sudo mkdir -p "$BOT_DIR"
sudo cp main.py variables.py commands.py "$BOT_DIR/"
sudo chown -R $BOT_USER:$BOT_USER "$BOT_DIR"

# Create shortcut
echo "Creating shortcut $BIN_FILE"
echo "#!/bin/bash
exec python $BOT_DIR/$BOT_FILE \"\$@\"" | sudo tee "$BIN_FILE" > /dev/null
sudo chmod +x "$BIN_FILE"

# Create systemd service
echo "Creating systemd service $SYSTEMD_FILE"
sudo tee "$SYSTEMD_FILE" > /dev/null <<EOF
[Unit]
Description=Telegram Control Bot
After=network.target

[Service]
ExecStart=$BOT_DIR/venv/bin/python $BOT_DIR/main.py
WorkingDirectory=$BOT_DIR
Restart=always
User=$BOT_USER

[Install]
WantedBy=multi-user.target
EOF

# Service activation
echo "Service activation..."
sudo systemctl daemon-reload
sudo systemctl enable --now tg-bot.service

echo "Installation complete"
