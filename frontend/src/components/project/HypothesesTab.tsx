import { useEffect } from "react";
import { useForm } from "react-hook-form";
import toast from "react-hot-toast";
import { useHypotheses, useSaveHypotheses } from "../../hooks/useHypotheses";
import { Card, CardBody, CardHeader } from "../ui/Card";
import { FullPageSpinner } from "../ui/Feedback";
import { Button } from "../ui/Button";
import { Input, Label, Select } from "../ui/Field";
import { extractApiErrorMessage } from "../../lib/api";
import type { Hypothesis, Project } from "../../types";

type FormValues = Omit<Hypothesis, "id" | "project_id" | "updated_at" | "revenue_segments">;

const NUMBER_FIELDS: { key: keyof FormValues; label: string; hint?: string; step?: string }[] = [
  { key: "horizon_years", label: "Horizon (années)", step: "1" },
  { key: "initial_revenue", label: "Chiffre d'affaires initial" },
  { key: "growth_rate", label: "Taux de croissance annuel", hint: "0.10 = 10 %", step: "0.01" },
  { key: "fixed_costs_yearly", label: "Charges fixes annuelles" },
  { key: "variable_cost_ratio", label: "Charges variables (% du CA)", hint: "0.30 = 30 %", step: "0.01" },
  { key: "initial_investment", label: "Investissement initial" },
  { key: "investment_lifespan_years", label: "Durée de vie de l'investissement", step: "1" },
  { key: "depreciation_years", label: "Durée d'amortissement", step: "1" },
  { key: "equity", label: "Apport en fonds propres" },
  { key: "loan_amount", label: "Montant de l'emprunt" },
  { key: "loan_rate", label: "Taux d'intérêt de l'emprunt", hint: "0.05 = 5 %", step: "0.01" },
  { key: "loan_duration_years", label: "Durée de l'emprunt (années)", step: "1" },
  { key: "grace_period_months", label: "Différé (mois)", step: "1" },
  { key: "dso_days", label: "Délai clients (jours)", step: "1" },
  { key: "dpo_days", label: "Délai fournisseurs (jours)", step: "1" },
  { key: "inventory_days", label: "Rotation stocks (jours)", step: "1" },
  { key: "tax_rate", label: "Taux d'imposition", hint: "0.25 = 25 %", step: "0.01" },
];

function toFormValues(hypothesis: Hypothesis): FormValues {
  const { id: _id, project_id: _pid, updated_at: _updatedAt, revenue_segments: _segments, ...rest } = hypothesis;
  return rest;
}

export function HypothesesTab({ project, canEdit }: { project: Project; canEdit: boolean }) {
  const { data: hypothesis, isLoading } = useHypotheses(project.id);
  const saveMutation = useSaveHypotheses(project.id);

  const { register, handleSubmit, reset } = useForm<FormValues>();

  useEffect(() => {
    if (hypothesis) {
      reset(toFormValues(hypothesis));
    }
  }, [hypothesis, reset]);

  if (isLoading || !hypothesis) return <FullPageSpinner />;

  const onSubmit = (values: FormValues) => {
    saveMutation.mutate(values, {
      onSuccess: () => toast.success("Hypothèses enregistrées"),
      onError: (err) => toast.error(extractApiErrorMessage(err, "Échec de l'enregistrement")),
    });
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
      <Card>
        <CardHeader title="Hypothèses financières" subtitle="Ces valeurs alimentent le moteur financier" />
        <CardBody>
          <div className="mb-4">
            <Label>Devise</Label>
            <Select disabled={!canEdit} {...register("currency")} className="max-w-[160px]">
              <option value="EUR">EUR</option>
              <option value="USD">USD</option>
              <option value="MGA">MGA</option>
              <option value="XOF">XOF</option>
            </Select>
          </div>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {NUMBER_FIELDS.map((f) => (
              <div key={f.key}>
                <Label>{f.label}</Label>
                <Input
                  type="number"
                  step={f.step || "any"}
                  disabled={!canEdit}
                  {...register(f.key, { valueAsNumber: true })}
                />
                {f.hint && <p className="mt-1 text-xs text-slate-400">{f.hint}</p>}
              </div>
            ))}
          </div>
        </CardBody>
      </Card>

      {canEdit && (
        <div className="flex justify-end">
          <Button type="submit" loading={saveMutation.isPending}>
            Enregistrer les hypothèses
          </Button>
        </div>
      )}
    </form>
  );
}
