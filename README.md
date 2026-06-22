# Robot de trading DAX — IG Markets (compte démo)

Bot modulaire qui trade le DAX sur IG Markets via croisement de moyennes mobiles (MM60 / MM240), avec take profit et stop loss de 10 points.

## Architecture

```
src/trading_bot/
├── config/          # Configuration (variables d'environnement)
├── domain/          # Modèles et interfaces (Strategy, Broker)
├── indicators/      # Indicateurs techniques réutilisables
├── strategies/      # Logiques de trading (plug-and-play)
├── brokers/         # Connecteurs broker (IG Markets, extensible)
├── engine/          # Boucle principale d'exécution
├── backtest/        # Moteur de backtest + rapport
├── data/            # Fournisseurs de données historiques
└── main.py          # Point d'entrée
```

Pour ajouter une nouvelle stratégie : implémentez le protocole `Strategy` dans `domain/interfaces.py` et branchez-la dans `main.py`.

Pour changer de broker : implémentez la classe abstraite `Broker` et injectez-la dans `TradingEngine`.

## Prérequis

- Python 3.11+
- Compte démo IG Markets avec clé API ([IG Labs](https://labs.ig.com/))

## Installation

```powershell
cd C:\Users\Xavier\source\repos\tradingBot
.\setup.ps1
# Éditez .env avec vos identifiants IG
```

> **Important** : utilisez toujours le Python du venv (`.venv`), pas le Python système seul.
> Le module `trading_bot` n'est disponible qu'après `.\setup.ps1`.

## Lancement

```powershell
.\run.ps1              # bot live
.\run-backtest.ps1     # backtest (données IG)
```

Ou manuellement :

```powershell
.venv\Scripts\Activate.ps1
python -m trading_bot.main
python -m trading_bot.backtest.main --source ig
```

## Stratégie

| Signal | Condition |
|--------|-----------|
| **Long** | MM60 croise MM240 à la hausse |
| **Short** | MM60 croise MM240 à la baisse |

Chaque position est ouverte avec :
- **TP** : +10 points
- **SL** : -10 points

Si un signal opposé apparaît alors qu'une position est ouverte, le bot ferme la position avant d'en ouvrir une nouvelle.

## Configuration

Tous les paramètres sont dans `.env` :

| Variable | Description | Défaut |
|----------|-------------|--------|
| `EPIC` | Code marché IG pour le DAX | `IX.D.DAX.DAILY.IP` |
| `RESOLUTION` | Timeframe des bougies | `MINUTE_5` |
| `FAST_MA_PERIOD` | Période MM rapide | `60` |
| `SLOW_MA_PERIOD` | Période MM lente | `240` |
| `TAKE_PROFIT_POINTS` | Take profit en points | `10` |
| `STOP_LOSS_POINTS` | Stop loss en points | `10` |
| `POSITION_SIZE` | Taille de position | `1` |
| `POLL_INTERVAL_SECONDS` | Intervalle entre cycles | `60` |

> Vérifiez l'epic exact de votre compte avec une recherche IG (`Germany 40`). L'epic peut varier selon le type de compte (CFD vs Spread Bet).

## Backtest

Le backtest réutilise la même stratégie et les mêmes règles TP/SL que le bot live.

### Données IG (historique API)

```powershell
.\run-backtest.ps1
# ou
.venv\Scripts\python.exe -m trading_bot.backtest.main --source ig
```

### Données CSV

Format attendu : `timestamp,open,high,low,close`

```powershell
python -m trading_bot.backtest.main --source csv --csv data/dax.csv
```

### Export des trades

```powershell
python -m trading_bot.backtest.main --source ig --export-trades results/trades.csv
```

### Métriques calculées

- Nombre de trades, taux de réussite
- PnL total (points et capital)
- Profit factor, drawdown maximum
- Détail des 10 derniers trades

| Variable | Description | Défaut |
|----------|-------------|--------|
| `BACKTEST_CANDLE_COUNT` | Nombre de bougies IG à charger | `2000` |
| `BACKTEST_INITIAL_CAPITAL` | Capital de départ simulé | `10000` |

## Évolutions possibles

- Nouvelle stratégie : RSI, Bollinger, multi-timeframe…
- Nouveau broker : Interactive Brokers, Binance…
- Notifications : Telegram / Discord sur chaque signal
- Streaming temps réel : remplacer le polling par l'API streaming IG

## Avertissement

Ce bot est fourni à des fins éducatives. Le trading comporte des risques. Testez toujours sur un compte démo avant tout usage réel.
