import { useState } from "react";
import toast from "react-hot-toast";
import { useCompleteQuestionnaire, useQuestionnaire, useSaveQuestionnaire } from "../../hooks/useQuestionnaire";
import { Card, CardBody, CardHeader } from "../ui/Card";
import { FullPageSpinner } from "../ui/Feedback";
import { Button } from "../ui/Button";
import { Input, Label, Textarea } from "../ui/Field";
import { extractApiErrorMessage } from "../../lib/api";
import type { Project, Questionnaire } from "../../types";

function QuestionnaireForm({
  projectId,
  questionnaire,
  canEdit,
}: {
  projectId: number;
  questionnaire: Questionnaire;
  canEdit: boolean;
}) {
  const saveMutation = useSaveQuestionnaire(projectId);
  const completeMutation = useCompleteQuestionnaire(projectId);
  // Initialisé directement depuis les données déjà chargées — pas besoin d'effet.
  const [values, setValues] = useState<Record<string, string | number>>(
    questionnaire.data as Record<string, string | number>
  );

  const setField = (key: string, value: string) => setValues((prev) => ({ ...prev, [key]: value }));

  const handleSave = () => {
    saveMutation.mutate(values, {
      onSuccess: () => toast.success("Questionnaire enregistré"),
      onError: (err) => toast.error(extractApiErrorMessage(err, "Échec de l'enregistrement")),
    });
  };

  const handleComplete = () => {
    saveMutation.mutate(values, {
      onSuccess: () => {
        completeMutation.mutate(undefined, {
          onSuccess: () => toast.success("Questionnaire marqué comme complet"),
          onError: (err) => toast.error(extractApiErrorMessage(err)),
        });
      },
      onError: (err) => toast.error(extractApiErrorMessage(err)),
    });
  };

  return (
    <div className="space-y-6">
      {questionnaire.completed && (
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 px-4 py-2 text-sm text-emerald-700">
          Questionnaire marqué comme complet le{" "}
          {questionnaire.completed_at ? new Date(questionnaire.completed_at).toLocaleString("fr-FR") : ""}
        </div>
      )}

      {Object.entries(questionnaire.schema).map(([sectionKey, section]) => (
        <Card key={sectionKey}>
          <CardHeader title={section.label} />
          <CardBody className="space-y-4">
            {section.fields.map((field) => (
              <div key={field.key}>
                <Label htmlFor={field.key} required={field.required}>
                  {field.label}
                </Label>
                {field.type === "longtext" ? (
                  <Textarea
                    id={field.key}
                    disabled={!canEdit}
                    value={(values[field.key] as string) ?? ""}
                    onChange={(e) => setField(field.key, e.target.value)}
                  />
                ) : (
                  <Input
                    id={field.key}
                    type={field.type === "number" ? "number" : field.type === "date" ? "date" : "text"}
                    disabled={!canEdit}
                    value={(values[field.key] as string) ?? ""}
                    onChange={(e) => setField(field.key, e.target.value)}
                  />
                )}
              </div>
            ))}
          </CardBody>
        </Card>
      ))}

      {canEdit && (
        <div className="flex justify-end gap-2">
          <Button variant="outline" onClick={handleSave} loading={saveMutation.isPending}>
            Enregistrer
          </Button>
          <Button onClick={handleComplete} loading={completeMutation.isPending}>
            Marquer comme complet
          </Button>
        </div>
      )}
    </div>
  );
}

export function QuestionnaireTab({ project, canEdit }: { project: Project; canEdit: boolean }) {
  const { data: questionnaire, isLoading } = useQuestionnaire(project.id);

  if (isLoading || !questionnaire) return <FullPageSpinner />;

  // key=updated_at : si les données changent en dehors de ce composant (ex. rechargement),
  // le formulaire est réinitialisé proprement sans passer par un effet.
  return (
    <QuestionnaireForm
      key={questionnaire.updated_at}
      projectId={project.id}
      questionnaire={questionnaire}
      canEdit={canEdit}
    />
  );
}
