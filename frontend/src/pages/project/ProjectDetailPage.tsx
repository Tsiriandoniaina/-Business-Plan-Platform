import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useProject } from "../../hooks/useProjects";
import { useAuthStore } from "../../store/authStore";
import { EmptyState, ErrorBanner, FullPageSpinner, StatusBadge } from "../../components/ui/Feedback";
import { cn } from "../../lib/utils";
import { OverviewTab } from "../../components/project/OverviewTab";
import { QuestionnaireTab } from "../../components/project/QuestionnaireTab";
import { HypothesesTab } from "../../components/project/HypothesesTab";
import { FinancialTab } from "../../components/project/FinancialTab";
import { BusinessPlanTab } from "../../components/project/BusinessPlanTab";
import { ValidationTab } from "../../components/project/ValidationTab";
import { ExportTab } from "../../components/project/ExportTab";

type TabKey = "overview" | "questionnaire" | "hypotheses" | "financial" | "business-plan" | "validation" | "export";

const TABS: { key: TabKey; label: string }[] = [
  { key: "overview", label: "Aperçu" },
  { key: "questionnaire", label: "Questionnaire" },
  { key: "hypotheses", label: "Hypothèses" },
  { key: "financial", label: "Moteur financier" },
  { key: "business-plan", label: "Business plan" },
  { key: "validation", label: "Validation" },
  { key: "export", label: "Export" },
];

export function ProjectDetailPage() {
  const { projectId } = useParams();
  const id = Number(projectId);
  const { data: project, isLoading, isError } = useProject(id);
  const role = useAuthStore((s) => s.user?.role);
  const [tab, setTab] = useState<TabKey>("overview");

  if (isLoading) return <FullPageSpinner />;
  if (isError || !project) return <ErrorBanner message="Dossier introuvable ou accès refusé." />;

  const canEdit = role === "DIRECTION" || (role === "CONSULTANT" && project.consultant_id === useAuthStore.getState().user?.id);
  const visibleTabs = role === "DIRECTION" ? TABS : TABS.filter((t) => t.key !== "validation" || role === "CLIENT" || role === "CONSULTANT");

  return (
    <div>
      <div className="mb-2">
        <Link to="/projects" className="text-sm text-slate-500 hover:text-primary-700">
          ← Retour aux dossiers
        </Link>
      </div>
      <div className="mb-6 flex flex-wrap items-center gap-3">
        <h1 className="text-2xl font-semibold text-slate-900">{project.name}</h1>
        <StatusBadge status={project.status} />
      </div>

      <div className="mb-6 flex gap-1 overflow-x-auto border-b border-slate-200">
        {visibleTabs.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={cn(
              "whitespace-nowrap border-b-2 px-4 py-2.5 text-sm font-medium transition-colors",
              tab === t.key
                ? "border-primary-600 text-primary-700"
                : "border-transparent text-slate-500 hover:text-slate-800"
            )}
          >
            {t.label}
          </button>
        ))}
      </div>

      {tab === "overview" && <OverviewTab project={project} canEdit={canEdit} />}
      {tab === "questionnaire" && <QuestionnaireTab project={project} canEdit={canEdit || role === "CLIENT"} />}
      {tab === "hypotheses" && <HypothesesTab project={project} canEdit={canEdit} />}
      {tab === "financial" && <FinancialTab project={project} canEdit={canEdit} />}
      {tab === "business-plan" && <BusinessPlanTab project={project} canEdit={canEdit} />}
      {tab === "validation" && <ValidationTab project={project} />}
      {tab === "export" && <ExportTab project={project} />}

      {visibleTabs.length === 0 && <EmptyState title="Aucun contenu disponible" />}
    </div>
  );
}
