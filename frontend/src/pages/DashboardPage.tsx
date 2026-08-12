import { Link } from "react-router-dom";
import { useAuthStore } from "../store/authStore";
import { useDashboardStats, useDashboardQueue } from "../hooks/useDashboard";
import { useProjects } from "../hooks/useProjects";
import { Card, CardBody, CardHeader } from "../components/ui/Card";
import { EmptyState, FullPageSpinner, StatusBadge } from "../components/ui/Feedback";
import { STATUS_LABELS, formatDate } from "../lib/utils";
import { Button } from "../components/ui/Button";

function StatCard({ label, value }: { label: string; value: number | string }) {
  return (
    <Card className="p-5">
      <p className="text-sm text-slate-500">{label}</p>
      <p className="mt-2 text-2xl font-semibold text-slate-900">{value}</p>
    </Card>
  );
}

function DirectionDashboard() {
  const { data: stats, isLoading } = useDashboardStats();
  const { data: queue } = useDashboardQueue();

  if (isLoading || !stats) return <FullPageSpinner />;

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
        <StatCard label="Dossiers totaux" value={stats.total_projects} />
        <StatCard label="Consultants actifs" value={stats.consultants} />
        <StatCard label="Clients actifs" value={stats.clients} />
        <StatCard label="Approuvés / Rejetés" value={`${stats.validations.approved} / ${stats.validations.rejected}`} />
      </div>

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-5">
        {Object.entries(stats.by_status).map(([status, count]) => (
          <Card key={status} className="p-4 text-center">
            <StatusBadge status={status} />
            <p className="mt-2 text-xl font-semibold text-slate-900">{count}</p>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader
          title="File de validation"
          subtitle="Dossiers soumis en attente de décision"
          action={
            <Link to="/validation-queue">
              <Button variant="outline" size="sm">
                Tout voir
              </Button>
            </Link>
          }
        />
        <CardBody>
          {!queue || queue.length === 0 ? (
            <EmptyState title="Aucun dossier en attente" />
          ) : (
            <ul className="divide-y divide-slate-100">
              {queue.slice(0, 5).map((p) => (
                <li key={p.id} className="flex items-center justify-between py-3">
                  <div>
                    <Link to={`/projects/${p.id}`} className="text-sm font-medium text-slate-900 hover:text-primary-700">
                      {p.name}
                    </Link>
                    <p className="text-xs text-slate-500">{p.client?.full_name}</p>
                  </div>
                  <span className="text-xs text-slate-400">{formatDate(p.updated_at)}</span>
                </li>
              ))}
            </ul>
          )}
        </CardBody>
      </Card>
    </div>
  );
}

function ConsultantDashboard() {
  const { data: projects, isLoading } = useProjects();
  if (isLoading) return <FullPageSpinner />;
  const list = projects || [];
  const counts = list.reduce<Record<string, number>>((acc, p) => {
    acc[p.status] = (acc[p.status] || 0) + 1;
    return acc;
  }, {});

  return (
    <div className="space-y-6">
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-5">
        {Object.keys(STATUS_LABELS).map((status) => (
          <Card key={status} className="p-4 text-center">
            <StatusBadge status={status} />
            <p className="mt-2 text-xl font-semibold text-slate-900">{counts[status] || 0}</p>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader
          title="Dossiers récents"
          action={
            <Link to="/projects">
              <Button size="sm">Nouveau dossier</Button>
            </Link>
          }
        />
        <CardBody>
          {list.length === 0 ? (
            <EmptyState title="Aucun dossier pour le moment" description="Créez votre premier dossier client." />
          ) : (
            <ul className="divide-y divide-slate-100">
              {list.slice(0, 6).map((p) => (
                <li key={p.id} className="flex items-center justify-between py-3">
                  <div>
                    <Link to={`/projects/${p.id}`} className="text-sm font-medium text-slate-900 hover:text-primary-700">
                      {p.name}
                    </Link>
                    <p className="text-xs text-slate-500">{p.client?.full_name}</p>
                  </div>
                  <StatusBadge status={p.status} />
                </li>
              ))}
            </ul>
          )}
        </CardBody>
      </Card>
    </div>
  );
}

function ClientDashboard() {
  const { data: projects, isLoading } = useProjects();
  if (isLoading) return <FullPageSpinner />;
  const project = (projects || [])[0];

  if (!project) {
    return (
      <EmptyState
        title="Aucun dossier n'a encore été créé"
        description="Votre consultant ALTIORA créera votre dossier de business plan prochainement."
      />
    );
  }

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader title={project.name} subtitle={project.sector || undefined} action={<StatusBadge status={project.status} />} />
        <CardBody className="space-y-3">
          <p className="text-sm text-slate-600">{project.description || "Aucune description."}</p>
          <Link to={`/projects/${project.id}`}>
            <Button size="sm">Ouvrir mon dossier</Button>
          </Link>
        </CardBody>
      </Card>
    </div>
  );
}

export function DashboardPage() {
  const role = useAuthStore((s) => s.user?.role);
  return (
    <div>
      <h1 className="mb-6 text-2xl font-semibold text-slate-900">Tableau de bord</h1>
      {role === "DIRECTION" && <DirectionDashboard />}
      {role === "CONSULTANT" && <ConsultantDashboard />}
      {role === "CLIENT" && <ClientDashboard />}
    </div>
  );
}
