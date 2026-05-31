import { Deployment, deleteDeployment, stopDeployment } from "../api/deployments";

interface Props {
  deployment: Deployment;
  baseDomain: string;
  onRefresh: () => void;
}

export default function DeploymentCard({ deployment, baseDomain, onRefresh }: Props) {
  const url = `https://${deployment.subdomain}.${baseDomain}`;

  async function handleStop() {
    await stopDeployment(deployment.id);
    onRefresh();
  }

  async function handleDelete() {
    if (!confirm(`Delete deployment #${deployment.id}? This will remove the container.`)) return;
    await deleteDeployment(deployment.id);
    onRefresh();
  }

  return (
    <div className="card" style={{ marginBottom: 16 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
        <div>
          <div style={{ fontWeight: 600, fontSize: 16, marginBottom: 4 }}>
            {deployment.image}
          </div>
          <a href={url} target="_blank" rel="noreferrer" style={{ color: "#3182ce", fontSize: 13 }}>
            {url}
          </a>
          <div style={{ marginTop: 8, display: "flex", gap: 12, fontSize: 13, color: "#718096" }}>
            {deployment.memory_limit && <span>RAM: {deployment.memory_limit}</span>}
            {deployment.cpu_limit !== null && <span>CPU: {deployment.cpu_limit}</span>}
            <span>ID: {deployment.id}</span>
          </div>
        </div>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-end", gap: 8 }}>
          <span className={`badge badge-${deployment.status}`}>{deployment.status}</span>
          <div style={{ display: "flex", gap: 8 }}>
            {deployment.status === "running" && (
              <button className="btn-warning" onClick={handleStop} style={{ fontSize: 12, padding: "4px 10px" }}>
                Stop
              </button>
            )}
            <button className="btn-danger" onClick={handleDelete} style={{ fontSize: 12, padding: "4px 10px" }}>
              Delete
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
