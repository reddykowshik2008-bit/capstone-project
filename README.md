# BudgetPlanner AI

A stylish Streamlit personal budget planner and expense tracker.

## Features
- Monthly income and savings goal setup
- Expense entry and transaction history
- Category budget limits with near-limit and over-budget alerts
- Spending and income allocation charts
- Rule-based smart insights plus optional Gemini AI Budget Coach
- CSV export
- Indian Rupee display (₹)

The app starts with sample transactions. Entries are held in Streamlit session state and are not permanently saved; download CSV to keep a copy.

## Run on Windows / VS Code
1. Extract this ZIP and open the `BudgetPlanner_AI` folder in VS Code.
2. Terminal → New Terminal.
3. Run:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m streamlit run app.py
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` then activate again.

Or double-click `START_BUDGETPLANNER.bat` after Python is installed. The app opens at the local URL printed by Streamlit, usually http://localhost:8501.

## Enable the AI Budget Coach
1. Create a Gemini API key at https://aistudio.google.com/app/apikey.
2. For local use, create `.streamlit/secrets.toml`:
   ```toml
   GEMINI_API_KEY = "PASTE_YOUR_GEMINI_API_KEY_HERE"
   ```
   Or set the `GEMINI_API_KEY` environment variable.
3. Restart the app and open **AI Budget Coach**.
Never commit your API key to GitHub. AI responses may be inaccurate; review suggestions before acting.
