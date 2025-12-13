"""Enhanced currency detection and conversion.

Detects and handles multiple currencies with extended support.
"""

from typing import Dict, Tuple, Optional
import re


class CurrencyDetector:
    """Enhanced currency detection system."""

    # Extended currency mappings
    CURRENCY_CODES = {
        "USD": {"symbol": "$", "name": "US Dollar", "countries": ["USA", "US"]},
        "EUR": {
            "symbol": "€",
            "name": "Euro",
            "countries": ["EU", "Germany", "France"],
        },
        "GBP": {"symbol": "£", "name": "British Pound", "countries": ["UK", "GB"]},
        "JPY": {"symbol": "¥", "name": "Japanese Yen", "countries": ["Japan", "JP"]},
        "NGN": {
            "symbol": "₦",
            "name": "Nigerian Naira",
            "countries": ["Nigeria", "NG"],
        },
        "CAD": {
            "symbol": "C$",
            "name": "Canadian Dollar",
            "countries": ["Canada", "CA"],
        },
        "AUD": {
            "symbol": "A$",
            "name": "Australian Dollar",
            "countries": ["Australia", "AU"],
        },
        "CHF": {
            "symbol": "CHF",
            "name": "Swiss Franc",
            "countries": ["Switzerland", "CH"],
        },
        "INR": {"symbol": "₹", "name": "Indian Rupee", "countries": ["India", "IN"]},
        "MXN": {"symbol": "$", "name": "Mexican Peso", "countries": ["Mexico", "MX"]},
        "SGD": {
            "symbol": "S$",
            "name": "Singapore Dollar",
            "countries": ["Singapore", "SG"],
        },
        "HKD": {
            "symbol": "HK$",
            "name": "Hong Kong Dollar",
            "countries": ["Hong Kong", "HK"],
        },
        "ZAR": {
            "symbol": "R",
            "name": "South African Rand",
            "countries": ["South Africa", "ZA"],
        },
        "BRL": {
            "symbol": "R$",
            "name": "Brazilian Real",
            "countries": ["Brazil", "BR"],
        },
        "CNY": {"symbol": "¥", "name": "Chinese Yuan", "countries": ["China", "CN"]},
        "KRW": {
            "symbol": "₩",
            "name": "South Korean Won",
            "countries": ["South Korea", "KR"],
        },
        "THB": {"symbol": "฿", "name": "Thai Baht", "countries": ["Thailand", "TH"]},
        "MYR": {
            "symbol": "RM",
            "name": "Malaysian Ringgit",
            "countries": ["Malaysia", "MY"],
        },
        "PHP": {
            "symbol": "₱",
            "name": "Philippine Peso",
            "countries": ["Philippines", "PH"],
        },
        "IDR": {
            "symbol": "Rp",
            "name": "Indonesian Rupiah",
            "countries": ["Indonesia", "ID"],
        },
    }

    # Forex pair patterns to detect base currency
    FOREX_PATTERNS = [
        (r"([A-Z]{3})/([A-Z]{3})", "forex_pair"),  # EUR/USD
        (r"([A-Z]{3})([A-Z]{3})", "forex_no_slash"),  # EURUSD
    ]

    # P&L magnitude heuristics for currency detection
    PNL_THRESHOLDS = {
        "NGN": (30000, 500000),  # Naira: typical range
        "INR": (20000, 300000),  # Rupee: typical range
        "JPY": (500000, 10000000),  # Yen: very large numbers
        "BRL": (5000, 50000),  # Real: medium range
        "MXN": (5000, 50000),  # Peso: medium range
        "ZAR": (10000, 100000),  # Rand: medium-high range
        "USD": (100, 10000),  # Dollar: moderate range
        "EUR": (100, 10000),  # Euro: moderate range
        "GBP": (100, 10000),  # Pound: moderate range
        "AUD": (100, 10000),  # AUD: moderate range
    }

    def detect_from_data(
        self, df, pnl_column: str = "pnl", symbol_column: Optional[str] = "symbol"
    ) -> Tuple[str, str]:
        """Detect currency from data using multiple strategies.

        Args:
            df: DataFrame with trade data
            pnl_column: Name of P&L column
            symbol_column: Name of symbol/currency column

        Returns:
            Tuple of (currency_code, symbol)
        """
        # Strategy 1: Look for explicit currency column
        if "currency" in df.columns:
            currency = df["currency"].mode()
            if not currency.empty:
                code = currency.iloc[0].upper()
                if code in self.CURRENCY_CODES:
                    return code, self.CURRENCY_CODES[code]["symbol"]

        # Strategy 2: Check symbol column for forex pairs
        if symbol_column and symbol_column in df.columns:
            for pattern, ptype in self.FOREX_PATTERNS:
                matches = df[symbol_column].astype(str).str.findall(pattern)
                for match in matches:
                    if match and len(match) > 0:
                        if isinstance(match, tuple) and match[0]:
                            code = match[0].upper()
                            if code in self.CURRENCY_CODES:
                                return code, self.CURRENCY_CODES[code]["symbol"]

        # Strategy 3: P&L magnitude heuristics
        if pnl_column in df.columns:
            pnl_values = df[pnl_column].dropna().abs()
            if not pnl_values.empty:
                median_pnl = pnl_values.median()

                for currency, (min_val, max_val) in self.PNL_THRESHOLDS.items():
                    if min_val <= median_pnl <= max_val:
                        return currency, self.CURRENCY_CODES[currency]["symbol"]

        # Default to USD
        return "USD", "$"

    def format_value(
        self, value: float, currency_code: str = "USD", decimals: int = 2
    ) -> str:
        """Format a numeric value with currency.

        Args:
            value: Numeric value to format
            currency_code: Currency code (e.g., 'USD', 'NGN')
            decimals: Decimal places

        Returns:
            Formatted string (e.g., "$1,234.56")
        """
        if currency_code not in self.CURRENCY_CODES:
            currency_code = "USD"

        symbol = self.CURRENCY_CODES[currency_code]["symbol"]

        # Format with comma separators
        if abs(value) >= 1000:
            formatted = f"{value:,.{decimals}f}"
        else:
            formatted = f"{value:.{decimals}f}"

        return f"{symbol}{formatted}"

    def convert(
        self, value: float, from_currency: str, to_currency: str, rate: float
    ) -> float:
        """Convert between currencies using provided rate.

        Args:
            value: Value to convert
            from_currency: Source currency code
            to_currency: Target currency code
            rate: Exchange rate (to_currency per from_currency)

        Returns:
            Converted value
        """
        return value * rate

    def get_currency_info(self, currency_code: str) -> Dict:
        """Get information about a currency.

        Args:
            currency_code: Currency code (e.g., 'USD')

        Returns:
            Dict with currency information
        """
        if currency_code in self.CURRENCY_CODES:
            return self.CURRENCY_CODES[currency_code]
        return {
            "symbol": currency_code,
            "name": "Unknown Currency",
            "countries": [],
        }

    def detect_from_text(self, text: str) -> Optional[str]:
        """Detect currency from text mentions.

        Args:
            text: Text that might mention currency

        Returns:
            Currency code if found, None otherwise
        """
        text_upper = text.upper()

        # Check for currency names
        for code, info in self.CURRENCY_CODES.items():
            if info["name"].upper() in text_upper or code in text_upper:
                return code

            # Check for country names
            for country in info["countries"]:
                if country.upper() in text_upper:
                    return code

        # Check for currency symbols
        symbol_map = {v["symbol"]: k for k, v in self.CURRENCY_CODES.items()}
        for symbol, code in symbol_map.items():
            if symbol in text:
                return code

        return None

    def get_all_currencies(self) -> Dict[str, Dict]:
        """Get all supported currencies.

        Returns:
            Dict mapping currency codes to info
        """
        return self.CURRENCY_CODES.copy()

    def suggest_currency(self, data_snippet: str) -> Tuple[Optional[str], float]:
        """Suggest currency based on data snippet with confidence.

        Args:
            data_snippet: Sample of data to analyze

        Returns:
            Tuple of (currency_code, confidence_0_to_1)
        """
        detected = self.detect_from_text(data_snippet)
        if detected:
            return detected, 0.9  # High confidence if text match

        # Try to extract numbers and guess by magnitude
        numbers = re.findall(r"\d+(?:,\d+)*(?:\.\d+)?", data_snippet)
        if numbers:
            values = [float(n.replace(",", "")) for n in numbers if n]
            if values:
                median = sorted(values)[len(values) // 2]
                for curr, (min_v, max_v) in self.PNL_THRESHOLDS.items():
                    if min_v <= median <= max_v:
                        return curr, 0.6  # Medium confidence

        return "USD", 0.3  # Low confidence fallback
