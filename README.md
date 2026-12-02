# Deploy on AWS EC2 (Ubuntu 24.04)

**Instance:** t3.small, 20 GB disk. Allow SSH (port 22) only. 

## 1. Run the flight agent (Docker)

```bash
sudo apt update && sudo apt install -y docker.io

docker login
sudo docker pull asherlf/flight-agent-v1:latest
```

Create the `.env` on the server (never bake it into the image):

```bash
nano .env   # add your keys
```
Paste your keys:

```
OPENROUTER_API_KEY=your_openrouter_key
SERP_API_KEY=your_serpapi_key
```

```bash
sudo docker run -d --name {YOUR AGENT NAME} --env-file .env -p 8000:8000 asherlf/flight-agent-v1:latest
sudo docker ps  
```

## 2. Install Hermes

```bash
sudo apt install -y git curl
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash # Take awhile 
source ~/.bashrc
```

**Troubleshooting**

If you see `cua-driver was not installed: staged entry failed verification`:

```bash
sudo apt install -y libxi6
ls -lah ~/.local/bin                      # check that `hermes` is there
~/.local/bin/hermes pm install cua-driver
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

## 3. Configure the model and Telegram

```bash
hermes setup            # enter your own API key
hermes gateway setup    # enter the bot token, choose "User service"
```

**Create the Telegram bot**
1. Open **@BotFather** in Telegram.
2. Send `/start`, then `/newbot`.
3. Pick a name, and a username ending in `_bot`.
4. Paste the token BotFather gives you into `hermes gateway setup`.

## 4. Connect the flight agent

Add this to `nano ~/.hermes/config.yaml`:

```yaml
a2a_agents:
  flight:
    url: "http://127.0.0.1:8000"
    timeout: 180
```

Then enable it and restart:

```bash
hermes tools enable a2a --platform telegram
systemctl --user restart hermes-gateway
```

Send `/new` in Telegram to start a fresh session.

## Verify

```bash
sudo docker logs -f {YOUR AGENT NAME}   

```
Modify the tools 
```bash
hermes tools
```

1. Choose **Configure 📱 Telegram** (the platform your bot uses).
2. Use ↑/↓ to move and **Space** to tick or untick, then **Enter** to save.
3. Set the checklist like this:

```text
[ ] 🔍 Web Search & Scraping   (web_search, web_extract)
[ ] 🌐 Browser Automation      (navigate, click, type, scroll)
[ ] 👥 Task Delegation         (delegate_task)
[✓] 🔌 A2A                     (a2a_call)
```