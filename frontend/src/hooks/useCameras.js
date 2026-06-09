import { useQuery } from "@tanstack/react-query";
import { camerasApi } from "../api/cameras.api";
import { MOCK_CAMERAS, MOCK_POOL_STATUS, MOCK_STATS } from "../api/mockData";

export function useCameras() {
  const query = useQuery({
    queryKey: ["cameras"],
    queryFn: () => camerasApi.list(),
    refetchInterval: 30000,
    retry: 1,
    staleTime: 10000,
  });

  return {
    ...query,
    data: query.data || MOCK_CAMERAS,
  };
}

export function useCameraStatus(pk) {
  const query = useQuery({
    queryKey: ["camera-status", pk],
    queryFn: () => camerasApi.status(pk),
    refetchInterval: 15000,
    enabled: !!pk,
    retry: 1,
  });

  return query;
}

export function usePoolStatus() {
  const query = useQuery({
    queryKey: ["pool-status"],
    queryFn: () => camerasApi.poolStatus(),
    refetchInterval: 10000,
    retry: 1,
  });

  return {
    ...query,
    data: query.data || MOCK_POOL_STATUS,
  };
}

export function useCameraStats() {
  const { data: cameras } = useCameras();

  if (!cameras || cameras.length === 0) {
    return { data: MOCK_STATS };
  }

  const total = cameras.length;
  const online = cameras.filter(
    (c) => c.streaming_status === "connected" || c.streaming_status === "recording"
  ).length;
  const offline = cameras.filter((c) => c.streaming_status === "disconnected").length;
  const recording = cameras.filter((c) => c.streaming_status === "recording").length;

  return { data: { total, online, offline, recording } };
}
