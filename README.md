
## Deploy on EC2 (Ubuntu 24.04)

Use a t3.small with a 20 GB disk. Allow SSH only.

```bash
# 1. Install Hermes
sudo apt update && sudo apt install -y git curl
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
source ~/.bashrc

# 2. Model and Telegram
hermes setup            # own API key
hermes gateway setup    # bot token, choose "User service"

# 3. Connect the agent
hermes tools enable a2a --platform telegram
systemctl --user restart hermes-gateway   # then send /new in Telegram
```

If the install ends with a `cua-driver` warning, it's optional. Run `sudo apt install -y libxi6` and `hermes pm install cua-driver` to fix it.

Keep API keys and the bot token out of this repo. Use a `.env` file and list the variable names in `.env.example`.
