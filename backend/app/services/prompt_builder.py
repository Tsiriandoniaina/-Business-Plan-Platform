"""Build the prompts sent to Claude from structured project data."""
from __future__ import annotations

from typing import Any

from ..models.business_plan import BPSection, SECTION_LABELS


SYSTEM_PROMPT = (
    "Tu es un consultant senior en stratégie et finance d'entreprise travaillant pour le cabinet ALTIORA. "
    "Tu rédiges des business plans professionnels, factuels, structurés et prêts à être présentés à un comité "
    "de direction ou à une banque. Tu n'inventes jamais de chiffres : tu utilises uniquement les données qui te "
    "sont fournies. Tu écris en français, avec un ton professionnel, clair, orienté décision. "
    "Tu rends ta réponse en Markdown (titres, sous-titres, listes à puces, paragraphes courts)."
)


SECTION_INSTRUCTIONS: dict[str, str] = {
    BPSection.EXECUTIVE_SUMMARY.value: (
        "Rédige un résumé opérationnel (executive summary) de 200 à 300 mots. Présente en quelques paragraphes : "
        "le projet, le marché visé, la proposition de valeur, les chiffres clés (CA année 1, CA année terminale, "
        "résultat net année terminale, montant de l'investissement), et la demande de financement. "
        "Le ton doit être convaincant mais factuel."
    ),
    BPSection.PROJECT_PRESENTATION.value: (
        "Rédige la section 'Présentation du projet' (300 à 500 mots). Couvre : genèse du projet, forme juridique, "
        "localisation, équipe fondatrice (parcours et complémentarités), calendrier de lancement, "
        "objectifs à 3-5 ans. Structure avec des sous-titres (H2)."
    ),
    BPSection.MARKET_ANALYSIS.value: (
        "Rédige l'étude de marché (400 à 600 mots). Couvre : taille du marché (TAM/SAM/SOM si tu peux les estimer "
        "à partir des données), tendances du secteur, segments de clientèle, principaux concurrents directs et "
        "indirects, parts de marché envisageables, barrières à l'entrée. Sois quantitatif quand c'est possible."
    ),
    BPSection.SWOT.value: (
        "Rédige l'analyse SWOT (tableau Markdown puis commentaires). Présente les forces, faiblesses, opportunités "
        "et menaces sous forme de liste à puces. Ajoute ensuite 2-3 paragraphes de synthèse stratégique "
        "(croisement des axes SO/ST/WO/WT)."
    ),
    BPSection.COMMERCIAL_STRATEGY.value: (
        "Rédige la stratégie commerciale (300 à 500 mots). Couvre : positionnement, proposition de valeur, "
        "politique tarifaire, canaux de distribution, plan de communication et d'acquisition client, "
        "prévisions de ventes (en cohérence avec les hypothèses fournies)."
    ),
    BPSection.FINANCIAL_ANALYSIS.value: (
        "Rédige l'analyse financière (400 à 700 mots). Commente les hypothèses clés, "
        "l'évolution du chiffre d'affaires sur l'horizon, la structure de charges, la rentabilité (EBE, "
        "résultat net), la trésorerie, le BFR, le plan de financement et le seuil de rentabilité. "
        "Mets en avant les indicateurs clés et les points de vigilance. Termine par une conclusion sur la viabilité."
    ),
    BPSection.CONCLUSION.value: (
        "Rédige la conclusion (200 à 300 mots). Rappelle la pertinence du projet, ses forces, "
        "les conditions de réussite, et formule une recommandation claire (go/no-go avec nuances)."
    ),
}


def build_user_prompt(section: str, project_data: dict[str, Any], financial_data: dict[str, Any]) -> str:
    """Build the user prompt for a given section."""
    label = SECTION_LABELS.get(section, section)
    instruction = SECTION_INSTRUCTIONS.get(section, "Rédige cette section du business plan.")

    project_json = project_data.get("questionnaire", {}) or {}
    project_meta = {
        "name": project_data.get("name"),
        "sector": project_data.get("sector"),
        "description": project_data.get("description"),
    }

    lines = [
        f"## Section à rédiger : {label}",
        "",
        f"**Consigne :** {instruction}",
        "",
        "### Métadonnées du projet",
        "```json",
        _safe_dumps(project_meta),
        "```",
        "",
        "### Données du questionnaire",
        "```json",
        _safe_dumps(project_json),
        "```",
        "",
        "### Données financières",
        "```json",
        _safe_dumps(financial_data or {}),
        "```",
        "",
        "Rédige maintenant la section demandée, en Markdown, en français, en suivant scrupuleusement la consigne.",
    ]
    return "\n".join(lines)


def _safe_dumps(obj: Any) -> str:
    import json

    return json.dumps(obj, ensure_ascii=False, indent=2, default=str)
