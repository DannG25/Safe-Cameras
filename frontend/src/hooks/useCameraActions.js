import { useMutation, useQueryClient } from "@tanstack/react-query";
import { camerasApi } from "../api/cameras.api";

export function useCameraConnect() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (pk) => camerasApi.connect(pk),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cameras"] });
      queryClient.invalidateQueries({ queryKey: ["pool-status"] });
    },
  });
}

export function useCameraDisconnect() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (pk) => camerasApi.disconnect(pk),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cameras"] });
      queryClient.invalidateQueries({ queryKey: ["pool-status"] });
    },
  });
}

export function useCameraRecord() {
  return useMutation({
    mutationFn: ({ pk, duration }) => camerasApi.record(pk, duration),
  });
}

export function useCameraShot() {
  return useMutation({
    mutationFn: (pk) => camerasApi.shot(pk),
  });
}
