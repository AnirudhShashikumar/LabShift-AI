"""Translate modeled energy into scoped illustrative figures."""

from .scenario import TARIFF_INR

ILLUSTRATIVE_KG_CO2E_PER_KWH = 0.70


def assumptions():
    return {
        "tariff_inr_per_kwh": TARIFF_INR,
        "kg_co2e_per_kwh": ILLUSTRATIVE_KG_CO2E_PER_KWH,
        "scope": "Gross modeled impact for eligible equipment in the comparison window.",
        "provenance": "Illustrative tariff and emissions factor. Site-specific rates and factors require pilot data.",
    }


def modeled_impact(savings_kwh):
    return {
        **assumptions(),
        "modeled_inr": round(savings_kwh * TARIFF_INR, 2),
        "modeled_kg_co2e": round(savings_kwh * ILLUSTRATIVE_KG_CO2E_PER_KWH, 3),
    }
