import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listDeployments, Deployment } from "../api/deployments";
import { getMe, Tenant } from "../api/auth";
import DeploymentCard from "../components/DeploymentCard";

const BASE_DOMAIN = import.meta.env.VITE_BASE_DOMAIN ?? "example.com";

export default function DashboardPage() {
  const [deployments, setDeployments] = useState<Deployment[]>([]);
  const [tenant, setTenant] = useState<Tenant | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function load() {
    try {
      const [deps, me] = await Promise.all([listDeployments(), getMe()]);
      setDeployments(deps);
      setTenant(me);
    } catch {
      setError("Failed to load data");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  if (loading) return <p style={{ color: "#718096" }}>Loading…</p>;
  if (error) return <p className="error-msg">{error}</p>;

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24 }}>
        <div>
          <h1 style={{ fontSize: 24, fontWeight: 700 }}>Deployments</h1>
          {tenant && (
            <p style={{ fontSize: 13, color: "#718096", marginTop: 2 }}>
              {tenant.name} · <code>{tenant.slug}.{BASE_DOMAIN}</code>
            </p>
          )}
        </div>
        <Link to="/new">
          <button className="btn-primary">+ New Deployment</button>
        </Link>
      </div>

      {deployments.length === 0 ? (
        <div className="card" style={{ textAlign: "center", color: "#718096", padding: 48 }}>
          <p style={{ fontSize: 16, marginBottom: 16 }}>No deployments yet.</p>
          <Link to="/new">
            <button className="btn-primary">Deploy your first container</button>
          </Link>
        </div>
      ) : (
        deployments.map((d) => (
          <DeploymentCard key={d.id} deployment={d} baseDomain={BASE_DOMAIN} onRefresh={load} />
        ))
      )}
    </div>
  );
}
