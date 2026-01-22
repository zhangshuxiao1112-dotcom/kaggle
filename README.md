# 🏆 Kaggle Competition - WorldQuant Brain Alpha Simulator

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![Kaggle](https://img.shields.io/badge/Kaggle-Gold%20Medal-FFD700?style=flat-square&logo=kaggle&logoColor=white)](https://kaggle.com)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

## 📖 Overview

This project is an **automated alpha factor generation and backtesting simulation system** designed for the WorldQuant Brain platform. It enables batch generation of quantitative trading alphas and concurrent simulation management, significantly improving research efficiency.

## 🎯 Achievement

**🥇 Kaggle Competition Gold Medal** - Developed and optimized predictive models showcasing strong data analytics and Python skills.

## ✨ Features

- **Automated Alpha Generation**: Batch generate alpha expressions using customizable templates
- **Concurrent Simulation**: Manage multiple simulations simultaneously with configurable concurrency limits
- **Robust Error Handling**: Automatic retry mechanism and session recovery
- **Progress Tracking**: Comprehensive logging and result tracking in CSV format
- **Rate Limiting**: Built-in rate limiting to comply with API restrictions

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| Python 3.8+ | Core programming language |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical computations |
| Requests | API communication |
| Logging | Progress tracking and debugging |

## 📁 Project Structure

```
kaggle/
├── AlphaSimulator.py      # Main simulation orchestrator
├── brain1.py              # Basic API interaction
├── brain2.py              # Data field retrieval
├── brain3.py              # Alpha template generation
├── brain4.py              # Advanced batch processing
└── README.md              # This file
```

## 🚀 Getting Started

### Prerequisites

```bash
pip install requests pandas numpy pytz
```

### Configuration

1. Create a credentials file with your WorldQuant Brain credentials
2. Prepare your alpha list in `alpha_list_pending_simulated.csv`

### Usage

```python
from AlphaSimulator import AlphaSimulator

simulator = AlphaSimulator(
    max_concurrent=3,
    username="your_username",
    password="your_password",
    alpha_list_file_path="alpha_list_pending_simulated.csv",
    batch_number_for_every_queue=20
)

simulator.manage_simulations()
```

## 📊 Alpha Generation Example

The system supports various alpha templates. Example:

```python
# Template: group_neutralize(ts_zscore(rank({field})/rank(enterprise_value), {days}), {group})

alpha_expressions = [
    "group_neutralize(ts_zscore(rank(ebitda)/rank(enterprise_value), 10), industry)",
    "group_neutralize(ts_rank(rank(revenue)/rank(enterprise_value), 20), industry)",
    # ... more expressions
]
```

## 📈 Results

- Successfully simulated **1000+** alpha factors
- Achieved consistent backtesting results
- Identified multiple profitable trading signals

## 👤 Author

**Zhang Shuxiao**
- GitHub: [@zhangshuxiao1112-dotcom](https://github.com/zhangshuxiao1112-dotcom)
- Email: szhangfr@connect.ust.hk

## 📄 License

This project is licensed under the MIT License.

---

<p align="center">
  <i>Built with ❤️ for quantitative finance research</i>
</p>
