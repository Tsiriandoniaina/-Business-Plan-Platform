import { useState } from "react";
import toast from "react-hot-toast";
import ReactMarkdown from "react-markdown";
import {
  useBusinessPlan,
  useGenerateBusinessPlan,
  useRegenerateSection,
  useUpdateSection,
} from "../../hooks/useBusinessPlan";
import { Card, CardBody, CardHeader } from "../ui/Card";
import { EmptyState, FullPageSpinner } from "../ui/Feedback";
import { Button } from "../ui/Button";
import { Textarea } from "../ui/Field";
import { extractApiErrorMessage } from "../../lib/api";
import { formatDate } from "../../lib/utils";
import type { BPSectionKey, Project } from "../../types";

const SECTION_ORDER: BPSectionKey[] = [
  "executive_summary",
  "project_presentation",
  "market_analysis",
  "swot",
  "commercial_strategy",
  "financial_analysis",
  "conclusion",
];

function SectionEditor({
  projectId,
  sectionKey,
  label,
  content,
  source,
  updatedAt,
  canEdit,
}: {
  projectId: number;
  sectionKey: BPSectionKey;
  label: string;
  content: string;
  source?: "AI" | "HUMAN";
  updatedAt?: string;
  canEdit: boolean;
}) {
  const [editing, setEditing] = useState(false);
  // Initialisé directement depuis `content` ; le parent remonte ce composant (via `key`)
  // quand `content`/`updatedAt` changent, donc pas besoin d'effet pour resynchroniser.
  const [draft, setDraft] = useState(content);
  const updateSection = useUpdateSection(projectId);
  const regenerateSection = useRegenerateSection(projectId);

  const handleSave = () => {
    updateSection.mutate(
      { section: sectionKey, content: draft },
      {
        onSuccess: () => {
          toast.success("Section mise à jour");
          setEditing(false);
        },
        onError: (err) => toast.error(extractApiErrorMessage(err)),
      }
    );
  };

  const handleRegenerate = () => {
    regenerateSection.mutate(sectionKey, {
      onSuccess: () => toast.success("Section régénérée par l'IA"),
      onError: (err) => toast.error(extractApiErrorMessage(err, "Échec de la régénération")),
    });
  };

  return (
    <Card>
      <CardHeader
        title={label}
        subtitle={
          <span>
            {source === "AI" ? "Généré par l'IA" : source === "HUMAN" ? "Modifié manuellement" : "Non généré"}
            {updatedAt ? ` · ${formatDate(updatedAt)}` : ""}
          </span>
        }
        action={
          canEdit && (
            <div className="flex gap-2">
              {!editing && (
                <Button size="sm" variant="outline" onClick={() => setEditing(true)}>
                  Modifier
                </Button>
              )}
              <Button size="sm" variant="ghost" onClick={handleRegenerate} loading={regenerateSection.isPending}>
                Régénérer (IA)
              </Button>
            </div>
          )
        }
      />
      <CardBody>
        {editing ? (
          <div className="space-y-3">
            <Textarea value={draft} onChange={(e) => setDraft(e.target.value)} className="min-h-[220px]" />
            <div className="flex justify-end gap-2">
              <Button variant="outline" size="sm" onClick={() => setEditing(false)}>
                Annuler
              </Button>
              <Button size="sm" onClick={handleSave} loading={updateSection.isPending}>
                Enregistrer
              </Button>
            </div>
          </div>
        ) : content ? (
          <div className="prose prose-sm max-w-none prose-slate">
            <ReactMarkdown>{content}</ReactMarkdown>
          </div>
        ) : (
          <p className="text-sm text-slate-400">Cette section n'a pas encore été générée.</p>
        )}
      </CardBody>
    </Card>
  );
}

export function BusinessPlanTab({ project, canEdit }: { project: Project; canEdit: boolean }) {
  const { data: businessPlan, isLoading } = useBusinessPlan(project.id);
  const generateMutation = useGenerateBusinessPlan(project.id);

  const handleGenerate = () => {
    generateMutation.mutate(undefined, {
      onSuccess: () => toast.success("Business plan généré"),
      onError: (err) => toast.error(extractApiErrorMessage(err, "Échec de la génération")),
    });
  };

  if (isLoading) return <FullPageSpinner />;

  return (
    <div className="space-y-6">
      {canEdit && (
        <div className="flex items-center justify-between rounded-lg border border-slate-200 bg-white px-4 py-3">
          <p className="text-sm text-slate-600">
            {businessPlan ? `Version ${businessPlan.version}` : "Aucun business plan généré pour le moment."}
          </p>
          <Button onClick={handleGenerate} loading={generateMutation.isPending}>
            {businessPlan ? "Régénérer l'ensemble" : "Générer le business plan"}
          </Button>
        </div>
      )}

      {!businessPlan ? (
        <EmptyState
          title="Business plan non généré"
          description="Complétez le questionnaire et lancez le moteur financier, puis générez le business plan avec l'IA."
        />
      ) : (
        <div className="space-y-4">
          {SECTION_ORDER.map((key) => {
            const section = businessPlan.sections[key];
            return (
              <SectionEditor
                key={`${key}-${section?.updated_at || "empty"}`}
                projectId={project.id}
                sectionKey={key}
                label={businessPlan.section_labels[key] || key}
                content={section?.content || ""}
                source={section?.source}
                updatedAt={section?.updated_at}
                canEdit={canEdit}
              />
            );
          })}
        </div>
      )}
    </div>
  );
}
