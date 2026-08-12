import toast from "react-hot-toast";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { useFinancial, useRunFinancial } from "../../hooks/useFinancial";
import { Card, CardBody, CardHeader } from "../ui/Card";
import { EmptyState, FullPageSpinner } from "../ui/Feedback";
import { Button } from "../ui/Button";
import { formatCurrency } from "../../lib/utils";
import { extractApiErrorMessage } from "../../lib/api";
import type { Project } from "../../types";

export function FinancialTab({ project, canEdit }: { project: Project; canEdit: boolean }) {
  const { data, isLoading } = useFinancial(project.id);
  const runMutation = useRunFinancial(project.id);
  const currency = project.hypothesis?.currency || "EUR";

  const handleRun = () => {
    runMutation.mutate(undefined, {
      onSuccess: () => toast.success("Moteur financier exécuté"),
      onError: (err) => toast.error(extractApiErrorMessage(err, "Échec du calcul financier")),
    });
  };

  if (isLoading) return <FullPageSpinner />;

  const years = data?.years || [];
  const chartData = years.map((y) => ({
    year: y.year_label,
    "Chiffre d'affaires": y.revenue,
    "Résultat net": y.net_income,
    "Trésorerie cumulée": y.cumulative_cash_flow,
  }));

  return (
    <div className="space-y-6">
      {canEdit && (
        <div className="flex justify-end">
          <Button onClick={handleRun} loading={runMutation.isPending}>
            {years.length > 0 ? "Relancer le moteur financier" : "Lancer le moteur financier"}
          </Button>
        </div>
      )}

      {years.length === 0 ? (
        <EmptyState
          title="Aucun calcul financier"
          description="Renseignez les hypothèses puis lancez le moteur financier pour générer les projections."
        />
      ) : (
        <>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <Card className="p-4">
              <p className="text-sm text-slate-500">Apport total</p>
              <p className="mt-1 text-xl font-semibold text-slate-900">
                {formatCurrency(data!.financing_plan.total_resources, currency)}
              </p>
            </Card>
            <Card className="p-4">
              <p className="text-sm text-slate-500">Investissement (CAPEX)</p>
              <p className="mt-1 text-xl font-semibold text-slate-900">
                {formatCurrency(data!.financing_plan.capex, currency)}
              </p>
            </Card>
            <Card className="p-4">
              <p className="text-sm text-slate-500">Écart de financement</p>
              <p className="mt-1 text-xl font-semibold text-slate-900">
                {formatCurrency(data!.financing_plan.funding_gap, currency)}
              </p>
            </Card>
          </div>

          <Card>
            <CardHeader title="CA, résultat net & trésorerie cumulée" />
            <CardBody>
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="year" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => `${Math.round(v / 1000)}k`} />
                    <Tooltip formatter={(v: number) => formatCurrency(v, currency)} />
                    <Legend />
                    <Line type="monotone" dataKey="Chiffre d'affaires" stroke="#2563eb" strokeWidth={2} />
                    <Line type="monotone" dataKey="Résultat net" stroke="#16a34a" strokeWidth={2} />
                    <Line type="monotone" dataKey="Trésorerie cumulée" stroke="#f59e0b" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </CardBody>
          </Card>

          <Card>
            <CardHeader title="Charges vs seuil de rentabilité" />
            <CardBody>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={years.map((y) => ({
                    year: y.year_label,
                    "Charges fixes": y.fixed_costs,
                    "Charges variables": y.variable_costs,
                    "Seuil de rentabilité": y.break_even_revenue,
                  }))}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="year" tick={{ fontSize: 12 }} />
                    <YAxis tick={{ fontSize: 12 }} tickFormatter={(v) => `${Math.round(v / 1000)}k`} />
                    <Tooltip formatter={(v: number) => formatCurrency(v, currency)} />
                    <Legend />
                    <Bar dataKey="Charges fixes" fill="#94a3b8" />
                    <Bar dataKey="Charges variables" fill="#cbd5e1" />
                    <Bar dataKey="Seuil de rentabilité" fill="#f59e0b" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </CardBody>
          </Card>

          <Card className="overflow-x-auto">
            <CardHeader title="Compte de résultat prévisionnel" />
            <CardBody className="overflow-x-auto p-0">
              <table className="w-full min-w-[700px] text-sm">
                <thead>
                  <tr className="border-b border-slate-100 text-left text-xs uppercase text-slate-500">
                    <th className="px-5 py-2">Indicateur</th>
                    {years.map((y) => (
                      <th key={y.year_index} className="px-3 py-2 text-right">
                        {y.year_label}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {[
                    { key: "revenue", label: "Chiffre d'affaires" },
                    { key: "variable_costs", label: "Charges variables" },
                    { key: "fixed_costs", label: "Charges fixes" },
                    { key: "ebitda", label: "EBE (EBITDA)" },
                    { key: "depreciation", label: "Amortissements" },
                    { key: "ebit", label: "Résultat d'exploitation" },
                    { key: "interest", label: "Charges financières" },
                    { key: "tax", label: "Impôt" },
                    { key: "net_income", label: "Résultat net" },
                    { key: "cash_flow", label: "Flux de trésorerie" },
                    { key: "cumulative_cash_flow", label: "Trésorerie cumulée" },
                    { key: "break_even_revenue", label: "Seuil de rentabilité" },
                  ].map((row) => (
                    <tr key={row.key} className="border-b border-slate-50">
                      <td className="px-5 py-2 font-medium text-slate-700">{row.label}</td>
                      {years.map((y) => (
                        <td key={y.year_index} className="px-3 py-2 text-right text-slate-600">
                          {formatCurrency((y as unknown as Record<string, number>)[row.key], currency)}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardBody>
          </Card>
        </>
      )}
    </div>
  );
}
