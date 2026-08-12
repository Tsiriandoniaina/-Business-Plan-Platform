import { Link } from "react-router-dom";
import { useDashboardQueue } from "../hooks/useDashboard";
import { Card, CardBody } from "../components/ui/Card";
import { EmptyState, FullPageSpinner, StatusBadge } from "../components/ui/Feedback";
import { formatDate } from "../lib/utils";

export function ValidationQueuePage() {
  const { data: queue, isLoading } = useDashboardQueue();

  return (
    <div>
      <h1 className="mb-6 text-2xl font-semibold text-slate-900">File de validation</h1>
      {isLoading && <FullPageSpinner />}
      {!isLoading && (!queue || queue.length === 0) && (
        <EmptyState title="Aucun dossier en attente de validation" />
      )}
      {!isLoading && queue && queue.length > 0 && (
        <div className="space-y-3">
          {queue.map((p) => (
            <Link key={p.id} to={`/projects/${p.id}`}>
              <Card className="transition-shadow hover:shadow-md">
                <CardBody className="flex items-center justify-between">
                  <div>
                    <h3 className="font-medium text-slate-900">{p.name}</h3>
                    <p className="text-sm text-slate-500">
                      {p.client?.full_name} · Consultant : {p.consultant?.full_name}
                    </p>
                  </div>
                  <div className="text-right">
                    <StatusBadge status={p.status} />
                    <p className="mt-1 text-xs text-slate-400">Soumis le {formatDate(p.updated_at)}</p>
                  </div>
                </CardBody>
              </Card>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
