# SQL-stock-evaluation-model-IDX-
# IDX Intrinsic Value Analyzer

A full-stack financial analysis application that calculates the intrinsic value of Indonesian stocks (IDX) using the Graham Number formula. Features real-time data fetching, automated valuation calculations, and a professional dark-themed dashboard.

![Python](https://img.shields.io/badge/Python-3.13-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Supabase-blue)
![Flask](https://img.shields.io/badge/Flask-API-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🎯 Overview

This application provides automated stock valuation for Indonesian Exchange (IDX) stocks using Benjamin Graham's intrinsic value formula. It combines:

- **Real-time data ingestion** from Yahoo Finance
- **Cloud PostgreSQL database** for persistent storage
- **Automated valuation calculations** using SQL
- **Professional web interface** for easy analysis
- **AI-powered insights** using local LLMs

## ✨ Features

### Core Functionality
- 📊 **Graham Number Calculation**: `√(22.5 × EPS × BVPS)`
- 💰 **Margin of Safety Analysis**: Identifies undervalued/overvalued stocks
- 📈 **Historical Price Data**: 2 years of daily OHLCV data
- 🏢 **Company Information**: Sector, industry, shares outstanding
- 🔄 **Real-time Data Fetching**: Automatically downloads data for any IDX stock

### Technical Features
- 🗄️ **Cloud Database**: PostgreSQL on Supabase with connection pooling
- 🔌 **RESTful API**: Flask backend serving JSON data
- 🎨 **Modern UI**: Dark-themed glassmorphism design
- 🤖 **AI Assistant**: Local LLM integration (Ollama + LangChain)
- 📱 **Responsive Design**: Works on desktop, tablet, and mobile

## 🏗️ Architecture

┌─────────────────┐ │ Web Browser │ │ (HTML/CSS/JS) │ └────────┬────────┘ │ HTTP/JSON ▼ ┌─────────────────┐ │ Flask API │ │ (flask_app.py) │ └────────┬────────┘ │ SQL Queries ▼ ┌─────────────────┐ ┌─────────────────┐ │ PostgreSQL DB │◄────►│ Data Pipeline │ │ (Supabase) │ │ (ingest_data.py)│ └─────────────────┘ └────────┬────────┘ │ API Calls ▼ ┌─────────────────┐ │ Yahoo Finance │ │ (yfinance) │ └─────────────────┘


12345678910111213141516171819202122232425262728293031323334353637383940
## 🛠️ Tech Stack### Backend- **Python 3.13** - Core programming language- **Flask** - Web framework for API- **SQLAlchemy** - Database ORM- **psycopg2** - PostgreSQL adapter- **yfinance** - Yahoo Finance data API- **pandas** - Data manipulation- **python-dotenv** - Environment variable management### Database- **PostgreSQL** - Relational database- **Supabase** - Cloud hosting with connection pooling### Frontend- **HTML5** - Structure- **CSS3** - Styling with glassmorphism effects- **JavaScript** - Dynamic interactions- **Fetch API** - HTTP requests### AI Integration (Optional)- **Ollama** - Local LLM runtime- **LangChain** - LLM orchestration- **Llama 3.2** - Free local language model## 📋 Prerequisites- Python 3.13 or higher- PostgreSQL database (local or cloud)- pip (Python package manager)## 🚀 Installation### 1. Clone the Repository```bashgit clone https://github.com/yourusername/idx-intrinsic-value-analyzer.gitcd idx-intrinsic-value-analyzer
2. Install Python Dependencies

bash


1
pip install -r requirements.txt
3. Set Up Environment Variables

Create a .env file in the root directory:
env


123456789
# Database Configuration (Supabase)DB_HOST=your-host.supabase.coDB_PORT=6543DB_NAME=postgresDB_USER=postgres.your-project-refDB_PASSWORD=your-password# Optional: OpenAI API Key (if using OpenAI instead of Ollama)OPENAI_API_KEY=your-api-key-here
Note: For Supabase pooler connections, the username format is postgres.project-reference-id
4. Create Database Tables

bash


1
python3 setup_database.py
This will create three tables:
idx_stocks - Company information
daily_prices - Historical price data
financial_metrics - EPS, BVPS, debt, cash flow
🎯 Usage

Option 1: Web Interface (Recommended)

Start the Flask web server:
bash


1
python3 flask_app.py
Open your browser to: http://127.0.0.1:5000
Type any IDX ticker (e.g., BBCA, BBRI, TLKM) and click "Analyze Stock"
Option 2: Command Line

Fetch data for a specific stock:
bash


1
python3 ingest_data.py BBCA.JK
Run valuation analysis:
bash


1
python3 run_valuation.py
Option 3: Streamlit Dashboard

bash


1
streamlit run app.py
📊 Valuation Methodology

Graham Number Formula

The Graham Number represents the maximum price a defensive investor should pay for a stock:


1
Intrinsic Value = √(22.5 × EPS × BVPS)
Where:
EPS = Earnings Per Share (most recent fiscal year)
BVPS = Book Value Per Share (Total Equity / Shares Outstanding)
Margin of Safety



1
Margin of Safety (%) = ((Intrinsic Value - Market Price) / Market Price) × 100
Interpretation:
> 30% = Strong Undervalued (Excellent buying opportunity)
0% to 30% = Fair Value Range
< 0% = Premium / Overvalued
🗄️ Database Schema

Table: idx_stocks

Stores company基本信息

Column
Type
Description
ticker
VARCHAR(4)
Stock ticker (Primary Key)
company_name
VARCHAR(100)
Full company name
sector
VARCHAR(50)
Industry sector
sub_sector
VARCHAR(50)
Industry sub-sector
listed_shares
BIGINT
Total shares outstanding
Table: daily_prices

Stores historical price data

Column
Type
Description
ticker
VARCHAR(4)
Stock ticker (Foreign Key)
trade_date
DATE
Trading date
open_price
INT
Opening price
high_price
INT
Daily high
low_price
INT
Daily low
close_price
INT
Closing price
volume
BIGINT
Trading volume
Table: financial_metrics

Stores financial ratios and metrics

Column
Type
Description
ticker
VARCHAR(4)
Stock ticker (Foreign Key)
year
INT
Fiscal year
quarter
VARCHAR(2)
Quarter (Q1, Q2, Q3, FY)
eps
DECIMAL(10,2)
Earnings per share
bvps
DECIMAL(10,2)
Book value per share
free_cash_flow
DECIMAL(18,2)
Free cash flow
expected_growth_rate
DECIMAL(4,2)
Historical EPS growth rate
total_debt
DECIMAL(18,2)
Total debt
🤖 AI Assistant (Optional)

The application includes an AI assistant powered by local LLMs:
Setup Ollama

Install Ollama:
bash


1
curl -fsSL https://ollama.com/install.sh | sh
Start the Ollama service:
bash


1
ollama serve
Download a model:
bash


1
ollama pull llama3.2
Use the AI

In the web interface, scroll to the "AI Stock Analyst" section and ask questions like:
"Which stocks are undervalued by more than 30%?"
"Show me the top 5 banks by margin of safety"
"Compare BBCA and BBRI intrinsic values"
📁 Project Structure



1234567891011121314151617
idx-intrinsic-value-analyzer/│├── flask_app.py              # Flask web server (main application)├── app.py                    # Streamlit dashboard (alternative UI)├── ingest_data.py            # Data ingestion pipeline├── config.py                 # Database connection configuration├── ai_assistant.py           # AI assistant with LangChain├── run_valuation.py          # Command-line valuation tool├── setup_database.py         # Database initialization script│├── schema.sql                # SQL table definitions├── requirements.txt          # Python dependencies├── .env                      # Environment variables (NOT in git)├── README.md                 # This file│└── templates/    └── index.html            # Web interface HTML/CSS/JS
🔒 Security Notes

Never commit .env file - It contains sensitive credentials
Use environment variables for all secrets
Supabase connection pooling - Use port 6543 for pooler connections
Username format - For Supabase pooler: postgres.project-reference-id
🌐 Deployment

Deploy to Render.com (Recommended)

Push your code to GitHub
Go to Render.com and sign up
Create a new "Web Service"
Connect your GitHub repository
Set environment variables in Render dashboard
Deploy!
Deploy to Railway

Install Railway CLI: npm i -g @railway/cli
Run railway login
Run railway init
Set environment variables: railway variables set DB_HOST=...
Run railway up
🐛 Troubleshooting

Database Connection Errors

Error: could not translate host name
Solution: Check your DB_HOST in .env file
For Supabase, use the exact hostname from your dashboard
Error: no tenant identifier provided
Solution: Update username format to postgres.project-reference-id
Find your project reference in Supabase dashboard URL
Error: relation "idx_stocks" does not exist
Solution: Run python3 setup_database.py to create tables
Data Fetching Errors

Error: cannot convert float NaN to integer
Solution: The script now handles NaN values automatically
Some stocks may have incomplete data on Yahoo Finance
AI Assistant Not Working

Error: could not connect to a running Ollama instance
Solution: Start Ollama with ollama serve in a separate terminal
Ensure the model is downloaded: ollama pull llama3.2
📈 Future Enhancements

Add price charts with Chart.js
Implement multiple stock comparison
Add more valuation models (DCF, P/E, P/B)
Create automated daily data updates
Build mobile app with React Native
Add user authentication and watchlists
Implement dividend yield calculations
Add sector rotation analysis
📚 Resources

Benjamin Graham's Intelligent Investor
Yahoo Finance API Documentation
SQLAlchemy Documentation
Flask Documentation
Supabase Documentation
📄 License

This project is licensed under the MIT License - see the LICENSE file for details.
🙏 Acknowledgments

Yahoo Finance for providing free stock data
Supabase for free PostgreSQL hosting
Ollama for local LLM runtime
Benjamin Graham for the intrinsic value formula
📧 Contact

For questions or feedback, please open an issue on GitHub.
Built with ❤️ for Indonesian stock investors


1234567
---## 📦 Files to Include on GitHub### ✅ **INCLUDE these files:**
✅ README.md ✅ flask_app.py ✅ app.py ✅ ingest_data.py ✅ config.py ✅ ai_assistant.py ✅ run_valuation.py ✅ setup_database.py ✅ schema.sql ✅ requirements.txt ✅ templates/index.html ✅ .gitignore (create this!)


123
### ❌ **EXCLUDE these files:**
❌ .env (contains your database password!) ❌ pycache/ (Python cache folder) ❌ .DS_Store (Mac system file) ❌ emplates/ (typo folder you renamed) ❌ Any .pyc files


123456789101112131415161718192021222324252627282930313233343536373839404142434445464748495051
---## 🛡️ Create `.gitignore` FileCreate a file called `.gitignore` in your project folder:```gitignore# Environment variables (NEVER commit secrets).env# Python__pycache__/*.py[cod]*$py.class*.so.Pythonbuild/develop-eggs/dist/downloads/eggs/.eggs/lib/lib64/parts/sdist/var/wheels/*.egg-info/.installed.cfg*.egg# Virtual environmentsvenv/env/ENV/# IDE.vscode/.idea/*.swp*.swo*~# OS.DS_StoreThumbs.db# Logs*.log
🚀 Push to GitHub

Once you have all the files ready:
bash


12345678910111213
# Initialize git repositorygit init# Add all filesgit add .# Commitgit commit -m "Initial commit: IDX Intrinsic Value Analyzer"# Create repository on GitHub, then:git remote add origin https://github.com/yourusername/idx-intrinsic-value-analyzer.gitgit branch -M maingit push -u origin main
