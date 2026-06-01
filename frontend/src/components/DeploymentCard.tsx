import { deleteDeployment, Deployment, DeploymentStatus, IN_PROGRESS_STATUSES, restartDeployment, stopDeployment } from "../api/deployments";
import { useDeploymentWs, WsEvent } from "../hooks/useDeploymentWs";

const BASE_DOMAIN = import.meta.env.VITE_BASE_DOMAIN ?? "example.com";

interface Props {
  deployment: Deployment;
  onStatusUpdate: (id: number, status: DeploymentStatus, error?: string) => void;
  onRefresh: () => void;
}

const STATUS_LABEL: Record<string, string> = {
  PENDING: "Pending",
  QUEUED: "Queued",
  PULLING: "Pulling image…",
  BUILDING: "Building image…",
  DEPLOYING: "Deploying…",
  RUNNING: "Running",
  FAILED: "Failed",
  STOP_REQUESTED: "Stopping…",
  STOPPED: "Stopped",
  RESTART_REQUESTED: "Restarting…",
};

export default function DeploymentCard({ deployment, onStatusUpdate, onRefresh }: Props) {
  const url = `https://${deployment.slug}.${BASE_DOMAIN}`;

  const isInProgress = IN_PROGRESS_STATUSES.includes(deployment.status);

  useDeploymentWs(isInProgress ? deployment.id : null, (evt: WsEvent) => {
    onStatusUpdate(evt.deploymentId, evt.status, evt.error);
  });

  async function handleStop() {
    await stopDeployment(deployment.id);
  }

  async function handleRestart() {
    await restartDeployment(deployment.id);
  }

  async function handleDelete() {
    if (!confirm(`Delete deployment "${deployment.slug}"? This will remove the container.`)) return;
    await deleteDeployment(deployment.id);
    onRefresh();
  }

  return (
    <div className="card" style={{ marginBottom: 16 }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ fontWeight: 600, fontSize: 16, marginBottom: 2 }}>
            {deployment.image}
          </div>
          <a href={url} target="_blank" rel="noreferrer" style={{ color: "#3182ce", fontSize: 13 }}>
            {url}
          </a>
          <div style={{ marginTop: 8, display: "flex", gap: 12, fontSize: 13, color: "#718096", flexWrap: "wrap" }}>
            {deployment.memory_limit && <span>RAM: {deployment.memory_limit}</span>}
            {deployment.cpu_limit != null && <span>CPU: {deployment.cpu_limit}</span>}
            <span>ID: {deployment.id}</span>
          </div>
          {deployment.error_message && (
            <p style={{ marginTop: 6, fontSize: 12, color: "#e53e3e", fontFamily: "monospace", wordBreak: "break-all" }}>
              {deployment.error_message}
            </p>
          )}
        </div>

        <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-end", gap: 8, marginLeft: 16 }}>
          <span className={`badge badge-${deployment.status.toLowerCase()}`}>
            {STATUS_LABEL[deployment.status] ?? deployment.status}
          </span>

          <div style={{ display: "flex", gap: 8, flexWrap: "wrap", justifyContent: "flex-end" }}>
            {deployment.status === "RUNNING" && (
              <button className="btn-warning" onClick={handleStop} style={{ fontSize: 12, padding: "4px 10px" }}>
                Stop
              </button>
            )}
            {(deployment.status === "RUNNING" || deployment.status === "STOPPED" || deployment.status === "FAILED") && (
              <button className="btn-ghost" onClick={handleRestart} style={{ fontSize: 12, padding: "4px 10px" }}>
                Restart
              </button>
            )}
            {!isInProgress && (
              <button className="btn-danger" onClick={handleDelete} style={{ fontSize: 12, padding: "4px 10px" }}>
                Delete
              </button>
            )}
          </div>
        </div>
      </div>

      {isInProgress && (
        <div style={{ marginTop: 12 }}>
          <div style={{ height: 3, background: "#e2e8f0", borderRadius: 2, overflow: "hidden" }}>
            <div
              style={{
                height: "100%",
                background: "#3182ce",
                borderRadius: 2,
                animation: "progress-pulse 1.5s ease-in-out infinite",
                width: "60%",
              }}
            />
          </div>
        </div>
      )}
    </div>
  );
}
