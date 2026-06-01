import { useCallback, useEffect, useRef } from "react";
import { DeploymentStatus } from "../api/deployments";

export interface WsEvent {
  deploymentId: number;
  status: DeploymentStatus;
  error?: string;
}

const WS_BASE =
  (import.meta.env.VITE_WS_BASE as string | undefined) ??
  (window.location.protocol === "https:" ? "wss://" : "ws://") +
    window.location.host;

export function useDeploymentWs(
  deploymentId: number | null,
  onEvent: (evt: WsEvent) => void
) {
  const onEventRef = useRef(onEvent);
  onEventRef.current = onEvent;

  const wsRef = useRef<WebSocket | null>(null);
  const retryRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const unmountedRef = useRef(false);

  const connect = useCallback(() => {
    if (deploymentId === null || unmountedRef.current) return;

    const token = localStorage.getItem("token") ?? "";
    const url = `${WS_BASE}/api/v1/deployments/${deploymentId}/ws?token=${token}`;
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onmessage = (e) => {
      try {
        const evt: WsEvent = JSON.parse(e.data);
        onEventRef.current(evt);
      } catch {
        // ignore malformed messages
      }
    };

    ws.onclose = (e) => {
      // 4001 = auth error, 4004 = not found — don't retry
      if (unmountedRef.current || e.code === 4001 || e.code === 4004) return;
      retryRef.current = setTimeout(connect, 3000);
    };
  }, [deploymentId]);

  useEffect(() => {
    unmountedRef.current = false;
    connect();
    return () => {
      unmountedRef.current = true;
      if (retryRef.current) clearTimeout(retryRef.current);
      wsRef.current?.close();
    };
  }, [connect]);
}
