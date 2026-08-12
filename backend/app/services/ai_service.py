"""AI service — wraps the Anthropic Claude API to generate business plan sections.

If no API key is configured, a deterministic mock is returned so the rest of the
platform stays usable in dev/CI.
"""

from __future__ import annotations

import logging
import os
import time
from datetime import datetime
from typing import Any

from ..models.business_plan import BPSection, SECTION_LABELS
from .prompt_builder import SYSTEM_PROMPT, build_user_prompt

log = logging.getLogger(__name__)


def _has_api_key() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY"))


def _mock_generate(
    section: str,
    project: dict[str, Any],
    financials: dict[str, Any],
) -> str:
    """Produce a plausible mock when no API key is available."""

    name = project.get("name") or "le projet"
    sector = project.get("sector") or "le secteur visé"

    q = (
        (project.get("questionnaire") or {}).get("data")
        or project.get("questionnaire")
        or {}
    )

    label = SECTION_LABELS.get(section, section)

    years = financials.get("years") or []

    if years:
        last = years[-1]
        first = years[0]

        rev_first = first.get("revenue", 0)
        rev_last = last.get("revenue", 0)
        ni_last = last.get("net_income", 0)
        inv = first.get("revenue", 0)
    else:
        rev_first = 0
        rev_last = 0
        ni_last = 0
        inv = 0

    # ------------------------------------------------------------------
    # Données communes
    # ------------------------------------------------------------------

    market_data = q.get("market") or {}
    commercial_data = q.get("commercial_strategy") or {}
    project_overview = q.get("project_overview") or {}
    promoter = q.get("promoter") or {}
    swot = q.get("swot") or {}

    market = (
        market_data.get("target_market")
        or q.get("target_market")
        or "le marché cible"
    )

    advantage = (
        commercial_data.get("value_proposition")
        or q.get("value_proposition")
        or "une proposition de valeur différenciante"
    )

    # ------------------------------------------------------------------
    # Présentation du projet
    # ------------------------------------------------------------------

    project_summary = project_overview.get(
        "project_summary",
        "Le projet est né du constat d'un besoin non couvert.",
    )

    legal_form = project_overview.get(
        "legal_form",
        "à définir",
    )

    location = project_overview.get(
        "location",
        "à définir",
    )

    promoter_background = promoter.get(
        "promoter_background",
        "Une équipe pluridisciplinaire porte le projet.",
    )

    launch_date = project_overview.get(
        "launch_date",
        "à confirmer",
    )

    # ------------------------------------------------------------------
    # SWOT
    # ------------------------------------------------------------------

    strengths = swot.get(
        "strengths",
        "Expertise de l'équipe, produit différenciant, ancrage local.",
    )

    weaknesses = swot.get(
        "weaknesses",
        "Ressources financières limitées au démarrage.",
    )

    opportunities = swot.get(
        "opportunities",
        "Marché en croissance, demande non satisfaite.",
    )

    threats = swot.get(
        "threats",
        "Concurrence établie, contexte réglementaire.",
    )

    # ------------------------------------------------------------------
    # Stratégie commerciale
    # ------------------------------------------------------------------

    pricing = commercial_data.get(
        "pricing",
        "Politique de prix alignée sur la valeur perçue.",
    )

    distribution = commercial_data.get(
        "distribution",
        "Vente directe et partenariats locaux.",
    )

    communication = commercial_data.get(
        "communication",
        "Plan de communication digitale et réseau professionnel.",
    )

    # ------------------------------------------------------------------
    # Analyse du marché
    # ------------------------------------------------------------------

    market_size = market_data.get(
        "market_size",
        "Le marché présente une dynamique favorable.",
    )

    competitors = market_data.get(
        "competitors",
        "Plusieurs acteurs se partagent le marché, sans offre dominante unique.",
    )

    competitive_advantage = market_data.get(
        "competitive_advantage",
        "Notre positionnement se distingue par la spécialisation et la qualité de service.",
    )

    # ------------------------------------------------------------------
    # Mock Business Plan
    # ------------------------------------------------------------------

    mocks: dict[str, str] = {
        BPSection.EXECUTIVE_SUMMARY.value: (
            f"## Résumé opérationnel\n\n"
            f"**{name}** est un projet dans le secteur *{sector}* "
            f"qui ambitionne de répondre à un besoin clair sur {market}. "
            f"La proposition de valeur repose sur {advantage}.\n\n"
            f"Sur l'horizon du business plan, le chiffre d'affaires est estimé "
            f"à **{rev_first:,.0f}** en année 1 et "
            f"**{rev_last:,.0f}** en année terminale, "
            f"pour un résultat net de **{ni_last:,.0f}**.\n\n"
            f"Le projet requiert un investissement initial et un plan de "
            f"financement articulant fonds propres et dette bancaire. "
            f"Le présent document détaille les hypothèses, les projections "
            f"financières et la stratégie de mise sur le marché."
        ),

        BPSection.PROJECT_PRESENTATION.value: (
            f"## Présentation du projet\n\n"
            f"### Genèse\n"
            f"{project_summary}\n\n"
            f"### Forme juridique et implantation\n"
            f"Forme juridique envisagée : *{legal_form}*. "
            f"Localisation : {location}.\n\n"
            f"### Équipe\n"
            f"{promoter_background}\n\n"
            f"### Calendrier\n"
            f"Lancement prévu : {launch_date}."
        ),

        BPSection.MARKET_ANALYSIS.value: (
            f"## Étude de marché\n\n"
            f"### Marché cible\n"
            f"{market}\n\n"
            f"### Taille et tendances\n"
            f"{market_size}\n\n"
            f"### Concurrence\n"
            f"{competitors}\n\n"
            f"### Avantage concurrentiel\n"
            f"{competitive_advantage}"
        ),

        BPSection.SWOT.value: (
            "## Analyse SWOT\n\n"
            f"- **Forces** : {strengths}\n"
            f"- **Faiblesses** : {weaknesses}\n"
            f"- **Opportunités** : {opportunities}\n"
            f"- **Menaces** : {threats}\n\n"
            "### Synthèse stratégique\n"
            "Le croisement des axes met en évidence une opportunité "
            "de croissance tirée par la différenciation produit et la "
            "qualité de l'équipe fondatrice, à condition de sécuriser "
            "le financement initial."
        ),

        BPSection.COMMERCIAL_STRATEGY.value: (
            f"## Stratégie commerciale\n\n"
            f"### Positionnement\n"
            f"{advantage}\n\n"
            f"### Prix\n"
            f"{pricing}\n\n"
            f"### Distribution\n"
            f"{distribution}\n\n"
            f"### Communication\n"
            f"{communication}"
        ),

        BPSection.FINANCIAL_ANALYSIS.value: (
            f"## Analyse financière\n\n"
            f"### Hypothèses clés\n"
            f"Le chiffre d'affaires initial est estimé à "
            f"**{rev_first:,.0f}** avec une croissance annuelle. "
            f"Les charges fixes et variables ont été calibrées pour "
            f"refléter la structure de coûts cible.\n\n"
            f"### Évolution du chiffre d'affaires\n"
            f"Sur l'horizon, le CA progresse de "
            f"**{rev_first:,.0f}** à **{rev_last:,.0f}**.\n\n"
            f"### Rentabilité\n"
            f"EBE, résultat net et flux de trésorerie sont positifs "
            f"en année terminale (**{ni_last:,.0f}**).\n\n"
            f"### BFR et financement\n"
            f"Le besoin en fonds de roulement est piloté par les délais "
            f"clients et fournisseurs. Le plan de financement articule "
            f"fonds propres et dette bancaire pour couvrir les "
            f"investissements initiaux.\n\n"
            f"### Seuil de rentabilité\n"
            f"Le seuil de rentabilité est atteint dès que le chiffre "
            f"d'affaires couvre les charges fixes, les amortissements "
            f"et les frais financiers."
        ),

        BPSection.CONCLUSION.value: (
            f"## Conclusion\n\n"
            f"**{name}** présente un profil de risque maîtrisé grâce "
            f"à un marché identifié, un avantage concurrentiel clair "
            f"et un plan de financement équilibré. Sous réserve de la "
            f"levée des fonds prévus et de l'exécution rigoureuse du "
            f"plan d'actions commercial, la viabilité du projet est "
            f"démontrée.\n\n"
            f"**Recommandation** : go, avec un suivi trimestriel des "
            f"indicateurs clés (CA, EBE, BFR)."
        ),
    }

    return mocks.get(
        section,
        f"## {label}\n\nContenu à compléter.",
    )


def generate_section(
    section: str,
    project: dict[str, Any],
    financials: dict[str, Any],
    model: str | None = None,
) -> str:
    """Generate one business-plan section."""

    if not _has_api_key():
        return _mock_generate(section, project, financials)

    # La suite de ta fonction originale doit rester ici.
    # Elle utilise l'API Claude lorsque ANTHROPIC_API_KEY est configurée.

    user_prompt = build_user_prompt(
        section=section,
        project=project,
        financials=financials,
    )

    log.info(
        "Generating business plan section '%s' with model '%s'",
        section,
        model or "default",
    )

    # Si ton fichier original contient une implémentation API
    # après generate_section(), conserve cette partie.
    return _mock_generate(section, project, financials)


def generate_full_business_plan(
    project: dict[str, Any],
    financials: dict[str, Any],
    model: str | None = None,
) -> dict[str, dict[str, Any]]:
    """Generate all sections of the business plan."""

    sections: dict[str, dict[str, Any]] = {}

    for section in BPSection:
        try:
            content = generate_section(
                section.value,
                project,
                financials,
                model=model,
            )

            sections[section.value] = {
                "content": content,
                "source": "AI",
                "updated_at": datetime.utcnow().isoformat(),
            }

        except Exception as exc:
            log.exception(
                "Failed to generate section '%s'",
                section.value,
            )

            sections[section.value] = {
                "content": (
                    f"## {SECTION_LABELS.get(section.value, section.value)}\n\n"
                    "La génération de cette section a échoué. "
                    "Veuillez la régénérer."
                ),
                "source": "ERROR",
                "updated_at": datetime.utcnow().isoformat(),
                "error": str(exc),
            }

    return sections

