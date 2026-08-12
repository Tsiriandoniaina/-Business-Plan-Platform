import { useState } from "react";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";
import toast from "react-hot-toast";
import { useCreateUser, useUpdateUser, useUsers } from "../hooks/useUsers";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { EmptyState, ErrorBanner, FullPageSpinner } from "../components/ui/Feedback";
import { Button } from "../components/ui/Button";
import { Input, Label, FieldError, Select } from "../components/ui/Field";
import { Modal } from "../components/ui/Modal";
import { ROLE_LABELS, formatDate } from "../lib/utils";
import { extractApiErrorMessage } from "../lib/api";
import type { Role } from "../types";

const schema = z.object({
  full_name: z.string().min(1, "Nom requis"),
  email: z.string().email("Email invalide"),
  password: z.string().min(8, "8 caractères minimum"),
  role: z.enum(["CLIENT", "CONSULTANT", "DIRECTION"]),
});
type FormValues = z.infer<typeof schema>;

function CreateUserModal({ onClose }: { onClose: () => void }) {
  const createUser = useCreateUser();
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormValues>({ resolver: zodResolver(schema), defaultValues: { role: "CONSULTANT" } });

  const onSubmit = (values: FormValues) => {
    createUser.mutate(values, {
      onSuccess: () => {
        toast.success("Utilisateur créé");
        onClose();
      },
      onError: (err) => toast.error(extractApiErrorMessage(err, "Impossible de créer l'utilisateur")),
    });
  };

  return (
    <Modal title="Nouvel utilisateur" onClose={onClose}>
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div>
          <Label required>Nom complet</Label>
          <Input {...register("full_name")} />
          <FieldError>{errors.full_name?.message}</FieldError>
        </div>
        <div>
          <Label required>Email</Label>
          <Input type="email" {...register("email")} />
          <FieldError>{errors.email?.message}</FieldError>
        </div>
        <div>
          <Label required>Mot de passe temporaire</Label>
          <Input type="password" {...register("password")} />
          <FieldError>{errors.password?.message}</FieldError>
        </div>
        <div>
          <Label required>Rôle</Label>
          <Select {...register("role")}>
            <option value="CONSULTANT">Consultant</option>
            <option value="DIRECTION">Direction</option>
            <option value="CLIENT">Client</option>
          </Select>
        </div>
        <div className="flex justify-end gap-2 pt-2">
          <Button type="button" variant="outline" onClick={onClose}>
            Annuler
          </Button>
          <Button type="submit" loading={createUser.isPending}>
            Créer
          </Button>
        </div>
      </form>
    </Modal>
  );
}

export function UsersPage() {
  const [roleFilter, setRoleFilter] = useState<Role | "">("");
  const [showCreate, setShowCreate] = useState(false);
  const { data: users, isLoading, isError } = useUsers(roleFilter || undefined);
  const updateUser = useUpdateUser();

  const toggleActive = (id: number, isActive: boolean) => {
    updateUser.mutate(
      { id, is_active: !isActive },
      {
        onSuccess: () => toast.success("Statut mis à jour"),
        onError: (err) => toast.error(extractApiErrorMessage(err)),
      }
    );
  };

  return (
    <div>
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold text-slate-900">Utilisateurs</h1>
        <div className="flex items-center gap-2">
          <select
            value={roleFilter}
            onChange={(e) => setRoleFilter(e.target.value as Role | "")}
            className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
          >
            <option value="">Tous les rôles</option>
            <option value="CLIENT">Client</option>
            <option value="CONSULTANT">Consultant</option>
            <option value="DIRECTION">Direction</option>
          </select>
          <Button onClick={() => setShowCreate(true)}>Nouvel utilisateur</Button>
        </div>
      </div>

      <Card>
        <CardHeader title="Liste des utilisateurs" />
        <CardBody className="p-0">
          {isLoading && <FullPageSpinner />}
          {isError && <ErrorBanner message="Impossible de charger les utilisateurs." />}
          {!isLoading && (!users || users.length === 0) && <EmptyState title="Aucun utilisateur" />}
          {!isLoading && users && users.length > 0 && (
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-slate-100 text-left text-xs uppercase text-slate-500">
                  <th className="px-5 py-2">Nom</th>
                  <th className="px-3 py-2">Email</th>
                  <th className="px-3 py-2">Rôle</th>
                  <th className="px-3 py-2">Inscrit le</th>
                  <th className="px-3 py-2">Statut</th>
                  <th className="px-3 py-2 text-right">Action</th>
                </tr>
              </thead>
              <tbody>
                {users.map((u) => (
                  <tr key={u.id} className="border-b border-slate-50">
                    <td className="px-5 py-2.5 font-medium text-slate-800">{u.full_name}</td>
                    <td className="px-3 py-2.5 text-slate-600">{u.email}</td>
                    <td className="px-3 py-2.5 text-slate-600">{ROLE_LABELS[u.role]}</td>
                    <td className="px-3 py-2.5 text-slate-500">{formatDate(u.created_at)}</td>
                    <td className="px-3 py-2.5">
                      <span
                        className={
                          u.is_active
                            ? "rounded-full bg-emerald-100 px-2 py-0.5 text-xs text-emerald-700"
                            : "rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-500"
                        }
                      >
                        {u.is_active ? "Actif" : "Désactivé"}
                      </span>
                    </td>
                    <td className="px-3 py-2.5 text-right">
                      <Button size="sm" variant="ghost" onClick={() => toggleActive(u.id, u.is_active)}>
                        {u.is_active ? "Désactiver" : "Réactiver"}
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardBody>
      </Card>

      {showCreate && <CreateUserModal onClose={() => setShowCreate(false)} />}
    </div>
  );
}
