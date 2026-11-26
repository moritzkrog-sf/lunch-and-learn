# Setup: get ready while we start

You do not need any of this to watch. If you want to follow along, set it up now. It takes 10 to 15 minutes, mostly downloads. Do not start the exercise yet. Wait for the demo.

## 1. Claude Code

Pick one:

- **Claude desktop app (easiest):** open the app and click the **Code** tab. If you do not see the tab, update the app or ask your admin whether Claude Code is enabled for your account.
- **Terminal:**
  - macOS, Linux or WSL: `curl -fsSL https://claude.ai/install.sh | bash`
  - Windows PowerShell: `irm https://claude.ai/install.ps1 | iex`

  Open a new terminal window and check it with `claude --version`.

Claude Code needs a Claude account with access to it. Sign in on first use.

## 2. Docker

1. Install Docker Desktop and start it. Pick your system:
   - macOS: https://docs.docker.com/desktop/setup/install/mac-install/
   - Windows: https://docs.docker.com/desktop/setup/install/windows-install/
   - Linux: https://docs.docker.com/desktop/setup/install/linux/
   - Overview and download page: https://www.docker.com/products/docker-desktop/
2. Check it in a terminal: `docker --version` and `docker compose version`. Both must print a version.

## 3. Pull the two images

Do this on a good connection. Together they are about 200 MB.

```
docker pull python:3.12-slim
docker pull nginx:alpine
```

## 4. Get the project

1. Download the ZIP file and unzip it. You get a folder called `lunch-and-learn`.
2. Open the folder in Claude Code:
   - Desktop app: in the Code tab, choose the folder.
   - Terminal: `cd lunch-and-learn` and then `claude`.

## You are ready when

- Docker is running.
- `docker images` lists `python:3.12-slim` and `nginx:alpine`.
- The `lunch-and-learn` folder is open in Claude Code.

Then wait. The steps for the exercise are in `README.md`.

## If something does not work

- **Docker will not start:** a restart of the computer often fixes it. On a managed laptop, you may need your IT team.
- **A VPN or proxy blocks the downloads:** just watch. You will not miss anything.
- **No Code tab:** use the terminal install, or just watch.
