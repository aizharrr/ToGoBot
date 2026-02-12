# ToGo – Budget Travel Planner Bot 🧳✈️

**ToGo** is a Telegram chatbot designed to help users plan budget-friendly trips. It collects travel details through an interactive chat interface and provides a summarized travel plan, including estimated expenses for travel and food, as well as suggested places to visit based on the destination and trip type.

Ideal for students and first-time travelers looking for cost-effective travel options in India.

## 🚀 Features

-   **Interactive Planning:** Guided conversation flow to collect trip details (City, Destination, Budget, Duration, etc.).
-   **Budget Estimation:**
    -   Calculates estimated travel costs for **Train**, **Bus**, and **Flight**.
    -   Estimates daily **Food** costs based on trip type (e.g., Party, Nature, Shopping).
-   **Trip Recommendations:** Suggests places to visit by scraping official state tourism websites.
-   **Genre-Based Suggestions:** Tailors recommendations based on trip type:
    -   🎉 **Party:** Adventure, Festivals, Nightlife.
    -   🌿 **Nature:** Hills, Waterfalls, Wildlife, Beaches.
    -   🛍️ **Shopping:** Markets, Heritage sites, Temples.
-   **City Awareness:** Uses a CSV database (`india_cities.csv`) to map cities to states for accurate data fetching (Optional but recommended).

## 🛠️ Tech Stack

-   **Python 3.8+**
-   **[python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot)** (v20+) - For Telegram API interaction.
-   **BeautifulSoup4** - For scraping tourism websites.
-   **Requests** - For making HTTP requests.
-   **python-dotenv** - For managing environment variables.

## 📋 Prerequisites

1.  **Python Installed:** Make sure you have Python installed on your system.
2.  **Telegram Bot Token:**
    -   Open Telegram and search for **@BotFather**.
    -   Send `/newbot` to create a new bot.
    -   Copy the HTTP API Token provided.

## ⚙️ Installation & Setup

1.  **Clone the Repository** (or download the files):
    ```bash
    git clone https://github.com/yourusername/togo-bot.git
    cd togo-bot
    ```

2.  **Install Dependencies:**
    It is recommended to use a virtual environment.
    ```bash
    # Create virtual environment (optional)
    python -m venv venv
    
    # Activate virtual environment
    # Windows:
    venv\Scripts\activate
    # Mac/Linux:
    source venv/bin/activate
    
    # Install requirements
    pip install -r requirements.txt
    ```

3.  **Configure Environment Variables:**
    -   Create a file named `.env` in the project root directory.
    -   Add your Bot Token:
        ```env
        BOT_TOKEN=your_telegram_bot_token_here
        ```
    -   *(Optional)* If you have a custom path for the cities CSV:
        ```env
        # CITIES_CSV_PATH=path/to/your/india_cities.csv
        ```

4.  **Add City Data (Recommended):**
    -   Ensure `india_cities.csv` is present in the project directory for better city-tostate mapping.
    -   Format: `City,State` (CSV with headers).

## 🏃‍♂️ Usage

1.  **Run the Bot:**
    ```bash
    python bot.py
    ```
2.  **Start Chatting:**
    -   Open your bot in Telegram.
    -   Click **Start** or send the command `/start`.
    -   Follow the prompts to plan your trip!

## 📂 Project Structure

```
ToGo/
├── bot.py                # Main bot logic and handlers
├── requirements.txt      # Python dependencies
├── .env                  # Environment variables (Bot Token)
├── india_cities.csv      # (Optional) Database of Indian cities and states
└── README.md             # Project documentation
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1.  Fork the repository.
2.  Create your feature branch (`git checkout -b feature/AmazingFeature`).
3.  Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4.  Push to the branch (`git push origin feature/AmazingFeature`).
5.  Open a Pull Request.

## 📝 License

This project is open-source and available for educational purposes.
