# Binance Futures Trading Bot

A Python-based CLI tool for placing orders on the Binance Futures Testnet.

## Project Structure
- `bot/`: Core logic (API client, orders, validation, logging).
- `cli.py`: Entry point for the command-line interface.
- `logs/`: Application logs.
- `requirements.txt`: Project dependencies.

## Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Set environment variables for Binance Testnet:
   - `BINANCE_API_KEY`
   - `BINANCE_API_SECRET`

## Usage
Run `python cli.py --help` for available commands and options.
