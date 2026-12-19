"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "./api";
import { CONTENT_CHUNK, DEFAULT_WPM } from "./constants";
import type { Doc, Profile, WordToken } from "./types";

export interface LoadedDocument {
  doc: Doc;
  tokens: WordToken[];
  /** Words in the whole document; `tokens` may still be catching up. */
  total: number;
  startIndex: number;
  startWpm: number;
}

/**
 * Loads a document for the reader and streams its words in.
 *
 * Words up to the reader's saved place are fetched before `loaded` is set, so
 * resuming deep in a book lands on the right word; the rest then streams in
 * behind the reader, CONTENT_CHUNK words at a time. Reading starts at the saved
 * speed, else the reader's preferred speed. Nothing loads until `profile` is known.
 * `error` holds a message to show if the link or the document is bad (nothing to
 * read). If a later chunk fails once reading has started, the reader stays open
 * with what has loaded and `streamError` says the rest didn't arrive.
 */
export function useDocumentWords(documentId: number, profile: Profile | null) {
  const [loaded, setLoaded] = useState<LoadedDocument | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [streamError, setStreamError] = useState<string | null>(null);

  // Loading waits for the profile but must not restart when the remembered
  // speed changes, so the speed is read through a ref.
  const profileId = profile?.id;
  const preferredWpm = useRef(profile?.preferred_wpm);
  useEffect(() => {
    preferredWpm.current = profile?.preferred_wpm;
  }, [profile?.preferred_wpm]);

  useEffect(() => {
    if (profileId === undefined) return;
    if (!Number.isInteger(documentId)) {
      queueMicrotask(() => setError("That isn't a valid document link."));
      return;
    }
    let cancelled = false;
    let readingStarted = false;

    (async () => {
      try {
        const doc = await api.document(documentId);
        const tokens: WordToken[] = [];
        let total = Infinity;

        const resumeAt = doc.progress?.word_index ?? 0;
        while (tokens.length <= resumeAt && tokens.length < total) {
          const chunk = await api.content(documentId, tokens.length, CONTENT_CHUNK);
          if (cancelled) return;
          if (chunk.tokens.length === 0) break;
          tokens.push(...chunk.tokens);
          total = chunk.total;
        }
        if (total === Infinity) total = tokens.length;

        setLoaded({
          doc,
          tokens: [...tokens],
          total,
          startIndex: Math.min(resumeAt, Math.max(tokens.length - 1, 0)),
          startWpm: doc.progress?.wpm ?? preferredWpm.current ?? DEFAULT_WPM,
        });
        readingStarted = true;

        while (tokens.length < total && !cancelled) {
          const next = await api.content(documentId, tokens.length, CONTENT_CHUNK);
          if (cancelled || next.tokens.length === 0) break;
          tokens.push(...next.tokens);
          setLoaded((current) =>
            current ? { ...current, tokens: [...current.tokens, ...next.tokens] } : current,
          );
        }
      } catch (err) {
        if (cancelled) return;
        if (readingStarted) setStreamError((err as Error).message);
        else setError((err as Error).message);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [documentId, profileId]);

  return { loaded, error, streamError };
}
