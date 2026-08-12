import { useState } from "react";
import toast from "react-hot-toast";
import { useValidateProject, useValidations } from "../../hooks/useValidation";
import { Card, CardBody, CardHeader } from "../ui/Card";
import { EmptyState, FullPageSpinner, StatusBadge } from "../ui/Feedback";
import { Button } from "../ui/Button";
import { Textarea } from "../ui/Field";
import { extractApiErrorMessage } from "../../lib/api";
import { formatDate } from "../../lib/utils";
import type { Project } from "../../types";
import { useAuthStore } from "../../store/authStore";

export function ValidationTab({ project }: { project: Project }) {
  const role = useAuthStore((s) => s.user?.role);
  const { data: validations, isLoading } = useValidations(project.id);
  const validateMutation = useValidateProject(project.id);
  const [comments, setComments] = useState("");

  const canDecide = role === "DIRECTION" && project.status === "SUBMITTED";

  const decide = (decision: "APPROVED" | "REJECTED") => {
    validateMutation.mutate(
      { decision, comments },
      {
        onSuccess: () => {
          toast.success(decision === "APPROVED" ? "Dossier approuvé" : "Dossier rejeté");
          setComments("");
        },
        onError: (err) => toast.error(extractApiErrorMessage(err)),
      }
    );
  };

  if (isLoading) return <FullPageSpinner />;

  return (
    <div className="space-y-6">
      {canDecide && (
        <Card>
          <CardHeader title="Décision de la direction" subtitle="Ce dossier attend une validation" />
          <CardBody className="space-y-3">
            <Textarea
              placeholder="Commentaires (optionnel)"
              value={comments}
              onChange={(e) => setComments(e.target.value)}
            />
            <div className="flex justify-end gap-2">
              <Button variant="danger" onClick={() => decide("REJECTED")} loading={validateMutation.isPending}>
                Rejeter
              </Button>
              <Button onClick={() => decide("APPROVED")} loading={validateMutation.isPending}>
                Approuver
              </Button>
            </div>
          </CardBody>
        </Card>
      )}

      <Card>
        <CardHeader title="Historique des validations" />
        <CardBody>
          {!validations || validations.length === 0 ? (
            <EmptyState title="Aucune validation enregistrée" />
          ) : (
            <ul className="space-y-3">
              {validations.map((v) => (
                <li key={v.id} className="rounded-lg border border-slate-100 p-3">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-slate-800">{v.director?.full_name}</span>
                    <StatusBadge status={v.decision === "APPROVED" ? "APPROVED" : "REJECTED"} />
                  </div>
                  {v.comments && <p className="mt-1 text-sm text-slate-600">{v.comments}</p>}
                  <p className="mt-1 text-xs text-slate-400">{formatDate(v.decided_at)}</p>
                </li>
              ))}
            </ul>
          )}
        </CardBody>
      </Card>
    </div>
  );
}
