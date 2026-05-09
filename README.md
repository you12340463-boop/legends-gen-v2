# Legends Gen V2 Discord Bot

This is a Discord bot designed to provide various utility and generation features for a Discord server. It is built using `discord.py` and is configured for easy deployment on platforms like Railway.

## Features

*   **Account Generation (Stock System):** Distributes accounts (e.g., Minecraft, Steam, Netflix) from pre-loaded stock files based on different tiers (free, booster, VIP).
*   **Status Role Management:** Automatically assigns or removes a specific role to users based on their custom Discord status.
*   **Vouch System:** (Partially implemented/referenced) A system to encourage users to vouch for generated accounts.
*   **Modular Commands:** Commands are organized into separate files for easy extension and management.
*   **Configuration:** Uses a `config.json` file for bot settings, channel IDs, role IDs, and custom emojis.

## Getting Started

Follow these instructions to set up and run your bot.

### Prerequisites

*   **Python 3.8+:** Ensure you have a compatible Python version installed.
*   **Discord Bot Token:** Create a bot application and get its token from the [Discord Developer Portal](https://discord.com/developers/applications).
*   **Privileged Gateway Intents:** Enable `Message Content Intent` and `Members Intent` in your bot's application settings on the Discord Developer Portal.

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/you12340463-boop/legends-gen-v2.git
    cd legends-gen-v2
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure `config.json`:**
    *   Open `config.json`.
    *   Replace `"YOUR_DISCORD_TOKEN_HERE"` with your actual Discord bot token.
    *   Adjust `genChannelId`, `logsChannelId`, `statusRoleId`, and other IDs to match your server's setup.
    *   **Alternatively, you can set the `DISCORD_TOKEN` as an environment variable, which is recommended for production environments.**

4.  **Populate Stock Files:**
    *   The bot relies on `.txt` files in the `stock`, `paidstock`, and `bosststock` directories for account generation.
    *   Each line in these files should represent an account in the format `email:password` or `username:password`.
    *   Example: `user@example.com:password123`

### Running the Bot

To run the bot locally:

```bash
python main.py
```

If you are using an environment variable for the token:

```bash
export DISCORD_TOKEN="YOUR_DISCORD_TOKEN_HERE"
python main.py
```

## Deployment on Railway

This project is configured for easy deployment on [Railway.app](https://railway.app/).

1.  **Create a New Project on Railway:**
    *   Log in to Railway.
    *   Click "New Project" and select "Deploy from GitHub repo".
    *   Choose the `you12340463-boop/legends-gen-v2` repository.

2.  **Configure Environment Variables:**
    *   In your Railway project settings, go to the "Variables" tab.
    *   Add a new variable: `DISCORD_TOKEN` with your bot's token as its value.

3.  **Deployment:**
    *   Railway will automatically detect the `Procfile` and `requirements.txt` and deploy your bot.
    *   Monitor the deployment logs for any issues.

## Commands

This bot uses a `$` prefix for commands.

*   `$free <service_name>`: Generates an account from the free stock.
*   `$bosst <service_name>`: Generates an account from the booster stock.
*   `$vip <service_name>`: Generates an account from the VIP stock.
*   `$cstatus`: Checks if your custom status matches the required text for a role.
*   Other commands (e.g., `$ban`, `$stock`, `$genhelp`, `$inventory`, `$restock`, `$vouch`) are available and can be explored in the `commands/` directory.

## Important Notes

*   **Security:** Never hardcode sensitive information like bot tokens directly into your code. Use environment variables for production deployments.
*   **Discord Terms of Service:** Ensure your bot's usage complies with Discord's [Terms of Service](https://discord.com/terms) and Developer Terms of Service.
*   **Stock Management:** Regularly update your stock files to ensure accounts are available and valid.

## License

This project is licensed under the MIT License.
