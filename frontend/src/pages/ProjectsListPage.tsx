import { useState } from "react";
import { Link } from "react-router-dom";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import toast from "react-hot-toast";
import { useAuthStore } from "../store/authStore";
import { useCreateProject, useProjects } from "../hooks/useProjects";
import { Card, CardBody } from "../components/ui/Card";
import { EmptyState, ErrorBanner, FullPageSpinner, StatusBadge } from "../components/ui/Feedback";
import { Button } from "../components/ui/Button";
import { Input, Label, FieldError, Textarea } from "../components/ui/Field";
import { Modal } from "../components/ui/Modal";
import { formatDate } from "../lib/utils";
import { extractApiErrorMessage } from "../lib/api";

const schema = z.object({
  name: z.string().min(2, "Le nom du dossier est requis"),
  sector: z.string().optional(),
  description: z.string().optional(),
  client_email: z.string().email("Email invalide"),
  client_name: z.string().min(1, "Le nom du client est requis"),
});
type FormValues = z.infer<typeof schema>;

function CreateProjectModal({ onClose }: { onClose: () => void }) {
  const createProject = useCreateProject();
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  const onSubmit = (values: FormValues) => {
    createProject.mutate(values, {
      onSuccess: () => {
        toast.success("Dossier créé");
        onClose();
      },
      onError: (err) => toast.error(extractApiErrorMessage(err, "Impossible de créer le dossier")),
    });
  };

  return (
    <Modal title="Nouveau dossier" onClose={onClose}>
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div>
          <Label required>Nom du dossier</Label>
          <Input placeholder="Ex. Ouverture d'une boulangerie" {...register("name")} />
          <FieldError>{errors.name?.message}</FieldError>
        </div>
        <div>
          <Label>Secteur d'activité</Label>
          <Input placeholder="Ex. Restauration" {...register("sector")} />
        </div>
        <div>
          <Label>Description</Label>
          <Textarea placeholder="Brève description du projet" {...register("description")} />
        </div>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <Label required>Nom du client</Label>
            <Input placeholder="Jean Dupont" {...register("client_name")} />
            <FieldError>{errors.client_name?.message}</FieldError>
          </div>
          <div>
            <Label required>Email du client</Label>
            <Input type="email" placeholder="client@exemple.com" {...register("client_email")} />
            <FieldError>{errors.client_email?.message}</FieldError>
          </div>
        </div>
        <p className="text-xs text-slate-500">
          Si aucun compte n'existe pour cet email, un compte client sera créé automatiquement (mot de passe
          temporaire : Client123!).
        </p>
        <div className="flex justify-end gap-2 pt-2">
          <Button type="button" variant="outline" onClick={onClose}>
            Annuler
          </Button>
          <Button type="submit" loading={createProject.isPending}>
            Créer le dossier
          </Button>
        </div>
      </form>
    </Modal>
  );
}

export function ProjectsListPage() {
  const role = useAuthStore((s) => s.user?.role);
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [showCreate, setShowCreate] = useState(false);
  const { data: projects, isLoading, isError } = useProjects(statusFilter || undefined);
  const canCreate = role === "CONSULTANT" || role === "DIRECTION";

  return (
    <div>
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold text-slate-900">
          {role === "CLIENT" ? "Mon dossier" : "Dossiers"}
        </h1>
        <div className="flex items-center gap-2">
          {role !== "CLIENT" && (
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
            >
              <option value="">Tous les statuts</option>
              <option value="DRAFT">Brouillon</option>
              <option value="IN_PROGRESS">En cours</option>
              <option value="SUBMITTED">Soumis</option>
              <option value="APPROVED">Approuvé</option>
              <option value="REJECTED">Rejeté</option>
            </select>
          )}
          {canCreate && <Button onClick={() => setShowCreate(true)}>Nouveau dossier</Button>}
        </div>
      </div>

      {isLoading && <FullPageSpinner />}
      {isError && <ErrorBanner message="Impossible de charger les dossiers." />}

      {!isLoading && !isError && (!projects || projects.length === 0) && (
        <EmptyState title="Aucun dossier trouvé" />
      )}

      {!isLoading && projects && projects.length > 0 && (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {projects.map((p) => (
            <Link key={p.id} to={`/projects/${p.id}`}>
              <Card className="h-full transition-shadow hover:shadow-md">
                <CardBody className="space-y-2">
                  <div className="flex items-start justify-between gap-2">
                    <h3 className="font-semibold text-slate-900">{p.name}</h3>
                    <StatusBadge status={p.status} />
                  </div>
                  <p className="text-sm text-slate-500">{p.sector || "Secteur non renseigné"}</p>
                  <div className="flex items-center justify-between pt-2 text-xs text-slate-400">
                    <span>{p.client?.full_name}</span>
                    <span>{formatDate(p.updated_at)}</span>
                  </div>
                </CardBody>
              </Card>
            </Link>
          ))}
        </div>
      )}

      {showCreate && <CreateProjectModal onClose={() => setShowCreate(false)} />}
    </div>
  );
}
