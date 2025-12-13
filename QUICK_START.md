# QuantCoach - Quick Start Guide

## What's New

Your QuantCoach app now has 5 powerful new features to help you become a better trader!

---

## 🚀 Getting Started

### 1. Start the App

```bash
streamlit run interface/app.py
```

Then open your browser to **<http://localhost:8501>**

### 2. Upload Your Trading Journal

- Click "Upload trading journal" in the sidebar
- Select CSV or XLSX file
- Choose currency (auto-detected)
- Toggle additional features in sidebar

---

## 📊 New Dashboard Sections

### Section 1: Performance Benchmarks 📊

**What it shows:**

- Your performance score (0-100)
- Rating vs professional standards
- How you compare on key metrics:
  - Win Rate
  - Profit Factor
  - Sharpe Ratio
  - Max Drawdown

**What to look for:**

- 🟢 Metrics better than benchmark = strength
- 🔴 Metrics worse than benchmark = improvement area
- 💡 Summary explains what to focus on

**Example:**

```
Your Score: 75/100
Rating: Good ✓

You're better on 3 of 4 metrics:
✅ Win Rate: 50% vs 45% benchmark (+5%)
✅ Profit Factor: 1.8 vs 1.5 benchmark
✅ Sharpe Ratio: 0.7 vs 0.5 benchmark
❌ Max Drawdown: 24% vs 25% (room to improve)
```

---

### Section 2: Trading Analysis 🕐📈

**Three tabs to explore:**

#### Tab 1: Best Times

Shows when you make the most money:

```
Morning (6-12):      15 trades, $800 profit,  53% win rate
Afternoon (12-18): 25 trades, $1,500 profit, 58% win rate ⭐
Evening (18-24):     20 trades, $400 profit,  45% win rate
Night (0-6):         5 trades,  -$100 loss,   40% win rate ❌
```

**Action:** Focus trading during profitable hours

#### Tab 2: Best Instruments

Shows which currency pairs/stocks you trade best:

```
EUR/USD:   52 trades, 56% win rate, $2,100 profit ⭐
GBP/USD:   35 trades, 50% win rate, $600 profit
USD/JPY:   20 trades, 45% win rate, -$50 loss ❌
```

**Action:** Specialize in your best instruments

#### Tab 3: Recommendations

Actionable tips based on your data:

```
✅ Focus trading during Afternoon (12-18) - your best time
📈 EUR/USD is your best instrument - 56% win rate
⚠️ Avoid Night hours (0-6) - you lose money
📉 Reduce USD/JPY trades - only 45% win rate
```

---

## 💾 Data & Files

### New Modules Created

1. **action_item_tracker.py** - Track your trading action items
2. **benchmark_comparison.py** - Compare to professional standards
3. **trading_analytics_advanced.py** - Analyze times & instruments
4. **currency_detector_enhanced.py** - 20+ currency support

### Supported Currencies

- **Major**: USD, EUR, GBP, JPY, CHF
- **Emerging**: NGN (Naira), INR, BRL, ZAR
- **Asian**: SGD, HKD, CNY, KRW, THB, MYR, PHP, IDR
- **Others**: CAD, AUD, MXN

---

## 🎯 Example Workflow

### You are a Forex Trader

**Journal:** 85 trades over 3 months

**Step 1: Upload Journal**

- File: "my_forex_trades.xlsx"
- Currency: Auto-detected as USD
- Hit analyze

**Step 2: Review Benchmarks**

- Your Score: 78/100
- Rating: Very Good ⭐
- You beat retail trader on 3/4 metrics
- Win rate is strong (52% vs 45%)

**Step 3: Analyze Trading Times**

- ✅ Morning trading: Most profitable
- ❌ Afternoon trading: Losing money
- Decision: Shift focus to mornings

**Step 4: Analyze Instruments**

- ⭐ EUR/USD: Best performance (55%)
- 📈 GBP/USD: Strong (52%)
- ❌ USD/JPY: Weak (42%)
- Decision: Drop USD/JPY, focus on EUR

**Step 5: Take Action**

- Focus on EUR/USD in mornings
- Skip afternoon sessions
- Stop trading USD/JPY
- Expected improvement: 5-10%

---

## 📈 How Each Feature Helps

| Feature | Benefit | Example |
|---------|---------|---------|
| **Benchmarks** | See how you compare to pros | Realize you're above average |
| **Time Analysis** | Trade when you're profitable | +$2,000 by focusing afternoons |
| **Instrument Analysis** | Focus on your strengths | 55% win rate on best pairs |
| **Strategy Advice** | Get personalized guidance | Specific fixes for your issues |
| **Action Tracking** | Stay focused on goals | Complete training, testing, etc |

---

## 🔄 Workflow Tips

### For Best Results

1. **Upload regularly** - Weekly or monthly
2. **Review benchmarks** - Track improvement over time
3. **Act on recommendations** - Don't just read, implement
4. **Focus on one improvement** - Pick best time or instrument
5. **Re-analyze** - See if changes worked

### Red Flags to Watch

- 🚩 Losing money during peak hours
- 🚩 One instrument dragging down performance
- 🚩 Drawdown creeping up
- 🚩 Win rate declining
- 🚩 Trading too much = overtrading

### Green Lights

- ✅ Win rate improving
- ✅ Profit factor > 1.5
- ✅ Consistent profits on specific pairs
- ✅ Sharp ratio > 1.0
- ✅ Max drawdown under 20%

---

## 💡 Quick Tips

**Q: Which benchmark should I compare to?**
A: Depends on your style:

- Day trader? → Use "Day Trader" benchmark
- Swing trader? → Use "Swing Trader"
- Forex trader? → Use "Forex Trader"
- Just starting? → Use "Retail Trader"

**Q: Why is my best time not profitable overall?**
A: You might have more risk during that time. Check profit factor ratio.

**Q: Can I track action items?**
A: Yes! Use the ActionItemTracker to track progress on recommendations.

**Q: Does currency matter?**
A: App auto-detects! But you can override in sidebar if needed.

**Q: How often should I upload?**
A: Weekly for short-term feedback, monthly for trends.

---

## 📞 Support

If something doesn't work:

1. Check file format (CSV or XLSX)
2. Ensure required columns: date, symbol, pnl
3. Currency should auto-detect, but can override
4. All analysis runs locally (no internet needed)

---

## 🎓 Learn More

- **Full docs**: See ENHANCED_FEATURES.md
- **Code examples**: Each module has docstrings
- **Strategy tips**: See insights/ folder

---

**Happy trading! 🚀**
