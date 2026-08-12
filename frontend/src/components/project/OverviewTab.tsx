import { useState } from "react";
import toast from "react-hot-toast";
import { useSubmitProject, useUpdateProject } from "../../hooks/useProjects";
import { Card, CardBody, CardHeader } from "../ui/Card";
import { Button } from "../ui/Button";
import { Input, Label, Textarea } from "../ui/Field";
import { extractApiErrorMessage } from "../../lib/api";
import { formatDate } from "../../lib/utils";
import type { Project } from "../../types";

export function OverviewTab({ project, canEdit }: { project: Project; canEdit: boolean }) {
  const [editing, setEditing] = useState(false);
  const [name, setName] = useState(project.name);
  const [sector, setSector] = useState(project.sector || "");
  const [description, setDescription] = useState(project.description || "");

  const updateMutation = useUpdateProject(project.id);
  const submitMutation = useSubmitProject(project.id);

  const handleSave = () => {
    updateMutation.mutate(
      { name, sector, description },
      {
        onSuccess: () => {
          toast.success("Dossier mis à jour");
          setEditing(false);
        },
        onError: (err) => toast.error(extractApiErrorMessage(err)),
      }
    );
  };

  const handleSubmit = () => {
    submitMutation.mutate(undefined, {
      onSuccess: () => toast.success("Dossier soumis pour validation"),
      onError: (err) => toast.error(extractApiErrorMessage(err, "Impossible de soumettre le dossier")),
    });
  };

  const canSubmit = canEdit && (project.status === "DRAFT" || project.status === "IN_PROGRESS");

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader
          title="Informations générales"
          action={
            canEdit &&
            !editing && (
              <Button size="sm" variant="outline" onClick={() => setEditing(true)}>
                Modifier
              </Button>
            )
          }
        />
        <CardBody className="space-y-4">
          {editing ? (
            <>
              <div>
                <Label>Nom du dossier</Label>
                <Input value={name} onChange={(e) => setName(e.target.value)} />
              </div>
              <div>
                <Label>Secteur</Label>
                <Input value={sector} onChange={(e) => setSector(e.target.value)} />
              </div>
              <div>
                <Label>Description</Label>
                <Textarea value={description} onChange={(e) => setDescription(e.target.value)} />
              </div>
              <div className="flex justify-end gap-2">
                <Button variant="outline" onClick={() => setEditing(false)}>
                  Annuler
                </Button>
                <Button onClick={handleSave} loading={updateMutation.isPending}>
                  Enregistrer
                </Button>
              </div>
            </>
          ) : (
            <dl className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div>
                <dt className="text-xs uppercase text-slate-400">Secteur</dt>
                <dd className="text-sm text-slate-700">{project.sector || "—"}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase text-slate-400">Client</dt>
                <dd className="text-sm text-slate-700">{project.client?.full_name}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase text-slate-400">Consultant</dt>
                <dd className="text-sm text-slate-700">{project.consultant?.full_name}</dd>
              </div>
              <div>
                <dt className="text-xs uppercase text-slate-400">Dernière mise à jour</dt>
                <dd className="text-sm text-slate-700">{formatDate(project.updated_at)}</dd>
              </div>
              <div className="sm:col-span-2">
                <dt className="text-xs uppercase text-slate-400">Description</dt>
                <dd className="text-sm text-slate-700">{project.description || "—"}</dd>
              </div>
            </dl>
          )}
        </CardBody>
      </Card>

      {canSubmit && (
        <Card>
          <CardHeader
            title="Soumission pour validation"
            subtitle="Le questionnaire, les hypothèses, le calcul financier et le business plan doivent être complets."
          />
          <CardBody>
            <Button onClick={handleSubmit} loading={submitMutation.isPending}>
              Soumettre à la direction
            </Button>
          </CardBody>
        </Card>
      )}
    </div>
  );
}
