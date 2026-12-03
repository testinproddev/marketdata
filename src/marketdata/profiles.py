# marketdata/profiles.py
"""
What an instrument is, apart from where it is listed.

The id namespace (`AssetClass`) is the class the listing venue files an asset under, and it is
identity: Hyperliquid files every xyz fund under "stocks", so TLT is `stock__TLT`. Re-keying the
funds would break cache files, frozen lists and tests for nothing a record does not give, so ids
stay put and a `Profile` records the truth beside them.

Exposure follows holdings, not theme: URNM holds miners' shares, so it is equity. Themes (memory,
photonics, neocloud, uranium miners) are sectors; MAGS is market.

The table is declared, not discovered: it was seeded from Yahoo's quoteType/category and
Hyperliquid's descriptions. A fund absent from it reads as a company share until a row is added,
so a new listing is misclassified silently; the research notebook audits the table against Yahoo.

Pure: no network, no registry state. This module imports `assets`, never the reverse.
"""

from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Mapping, Optional

from marketdata.assets import AssetClass, split_asset_id


class Vehicle(StrEnum):
    SHARE     = "share"
    PREFERRED = "preferred"
    ETF       = "etf"


class Exposure(StrEnum):
    EQUITY    = "equity"
    BONDS     = "bonds"
    COMMODITY = "commodity"
    FX        = "fx"
    CRYPTO    = "crypto"


class Focus(StrEnum):
    MARKET       = "market"
    COUNTRY      = "country"
    SECTOR       = "sector"
    SINGLE_STOCK = "single_stock"


@dataclass(frozen=True)
class Profile:
    """
    The instrument behind an asset id.

    `vehicle` is set only in the stock namespace and `focus` only for funds. `leverage` is the
    signed daily-reset multiple (SOXL 3; an inverse fund -3).
    """

    vehicle:  Optional[Vehicle]
    exposure: Exposure
    leverage: int = 1
    focus:    Optional[Focus] = None


def _etf(exposure: Exposure, focus: Focus, leverage: int = 1) -> Profile:
    return Profile(Vehicle.ETF, exposure, leverage, focus)


_EQ, _BONDS = Exposure.EQUITY, Exposure.BONDS
_MARKET, _COUNTRY, _SECTOR, _SINGLE = (
    Focus.MARKET, Focus.COUNTRY, Focus.SECTOR, Focus.SINGLE_STOCK,
)

DECLARED: Mapping[str, Profile] = MappingProxyType({
    "stock__TLT":  _etf(_BONDS, _MARKET),             # US Treasuries 20y+
    "stock__TQQQ": _etf(_EQ, _MARKET, 3),             # Nasdaq-100
    "stock__MAGS": _etf(_EQ, _MARKET),                # Magnificent Seven
    "stock__EWJ":  _etf(_EQ, _COUNTRY),               # Japan
    "stock__EWT":  _etf(_EQ, _COUNTRY),               # Taiwan
    "stock__EWY":  _etf(_EQ, _COUNTRY),               # South Korea
    "stock__EWZ":  _etf(_EQ, _COUNTRY),               # Brazil
    "stock__KSTR": _etf(_EQ, _COUNTRY),               # China STAR 50
    "stock__KORU": _etf(_EQ, _COUNTRY, 3),            # South Korea
    "stock__SMH":  _etf(_EQ, _SECTOR),                # semiconductors
    "stock__SOXL": _etf(_EQ, _SECTOR, 3),             # semiconductors
    "stock__DRAM": _etf(_EQ, _SECTOR),                # memory chips
    "stock__XBI":  _etf(_EQ, _SECTOR),                # biotech
    "stock__XLE":  _etf(_EQ, _SECTOR),                # energy
    "stock__LYTE": _etf(_EQ, _SECTOR),                # photonics
    "stock__NCLD": _etf(_EQ, _SECTOR),                # neocloud
    "stock__URNM": _etf(_EQ, _SECTOR),                # uranium miners
    "stock__MUU":  _etf(_EQ, _SINGLE, 2),             # MU
    "stock__SNXX": _etf(_EQ, _SINGLE, 2),             # SNDK
    "stock__STRC": Profile(Vehicle.PREFERRED, _EQ),   # Strategy's Stretch preferred
})

# Every listed index is an equity index today; a non-equity one would get a declared row.
DEFAULTS: Mapping[AssetClass, Profile] = MappingProxyType({
    AssetClass.STOCK:     Profile(Vehicle.SHARE, Exposure.EQUITY),
    AssetClass.PREIPO:    Profile(None, Exposure.EQUITY),
    AssetClass.INDEX:     Profile(None, Exposure.EQUITY),
    AssetClass.COMMODITY: Profile(None, Exposure.COMMODITY),
    AssetClass.FX:        Profile(None, Exposure.FX),
    AssetClass.CRYPTO:    Profile(None, Exposure.CRYPTO),
})


def profile_of(asset_id: str) -> Profile:
    """The declared profile for `asset_id`, else its namespace default."""
    asset_class, _ = split_asset_id(asset_id)
    return DECLARED.get(asset_id) or DEFAULTS[asset_class]
