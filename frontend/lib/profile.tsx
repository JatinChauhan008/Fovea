"use client";

/**
 * The reader's profile (their preferred speed), loaded once and shared by every page.
 * Fovea has no sign-in: whoever opens the app is the reader.
 */

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from "react";
import { ServerUnreachable } from "@/components/ServerUnreachable";
import { api } from "./api";
import type { Profile } from "./types";

interface ProfileValue {
  /** Null until it has loaded. */
  profile: Profile | null;
  /** Note the speed the reader last read at; the server already saved it. */
  rememberSpeed: (wpm: number) => void;
}

const ProfileContext = createContext<ProfileValue | null>(null);

export function ProfileProvider({ children }: { children: ReactNode }) {
  const [profile, setProfile] = useState<Profile | null>(null);
  const [unreachable, setUnreachable] = useState(false);

  const load = useCallback(() => {
    setUnreachable(false);
    api
      .profile()
      .then(setProfile)
      .catch(() => setUnreachable(true));
  }, []);

  useEffect(() => queueMicrotask(load), [load]);

  const rememberSpeed = useCallback((wpm: number) => {
    // Same speed: keep the same object, so nothing that depends on the profile re-runs.
    setProfile((current) =>
      current && current.preferred_wpm !== wpm ? { ...current, preferred_wpm: wpm } : current,
    );
  }, []);

  const value = useMemo(() => ({ profile, rememberSpeed }), [profile, rememberSpeed]);

  return (
    <ProfileContext.Provider value={value}>
      {unreachable ? <ServerUnreachable onRetry={load} /> : children}
    </ProfileContext.Provider>
  );
}

export function useProfile() {
  const context = useContext(ProfileContext);
  if (!context) throw new Error("useProfile must be used inside ProfileProvider");
  return context;
}

/**
 * When the reader leaves a document, record the speed they were reading at, so the
 * library's reading-time estimates match it without reloading the profile.
 */
export function useRememberSpeed(wpm: number) {
  const { rememberSpeed } = useProfile();
  const latest = useRef(wpm);
  useEffect(() => {
    latest.current = wpm;
  }, [wpm]);
  useEffect(() => () => rememberSpeed(latest.current), [rememberSpeed]);
}
