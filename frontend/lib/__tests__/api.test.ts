/**
 * API client tests: how failures are reported, and which requests must
 * survive the page closing.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api, ApiError } from "../api";

function respond(status: number, body: unknown = {}) {
  return vi.fn<typeof fetch>(async () => new Response(JSON.stringify(body), { status }));
}

describe("api client", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("reports when the server can't be reached", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));

    await expect(api.profile()).rejects.toMatchObject({ status: 0 });
  });

  it("reports when the server errors", async () => {
    vi.stubGlobal("fetch", respond(500, { detail: "boom" }));

    await expect(api.profile()).rejects.toBeInstanceOf(ApiError);
  });

  it("sends position saves and session logs with keepalive so they outlive the page", async () => {
    const fetchMock = respond(200);
    vi.stubGlobal("fetch", fetchMock);

    await api.saveProgress(1, 10, 1, 300);
    await api.recordSession({
      document_id: 1,
      start_index: 0,
      end_index: 10,
      wpm: 300,
      duration_seconds: 2,
    });

    for (const call of fetchMock.mock.calls) {
      expect(call[1]).toMatchObject({ keepalive: true });
    }
  });
});

describe("api.analytics", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("sends the reader's UTC offset so days follow their own clock", async () => {
    const fetchMock = vi.fn<typeof fetch>(async () => new Response("{}", { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);

    await api.analytics(330);

    expect(String(fetchMock.mock.calls[0][0])).toContain("/analytics/summary?utc_offset_minutes=330");
  });
});

describe("api.upload", () => {
  class FakeXhr {
    static last: FakeXhr;
    upload = { onprogress: null as ((e: ProgressEvent) => void) | null };
    onload: (() => void) | null = null;
    onerror: (() => void) | null = null;
    status = 0;
    responseText = "";
    constructor() {
      FakeXhr.last = this;
    }
    open() {}
    send() {}
    respond(status: number, body: unknown) {
      this.status = status;
      this.responseText = JSON.stringify(body);
      this.onload?.();
    }
  }

  beforeEach(() => {
    vi.stubGlobal("XMLHttpRequest", FakeXhr);
  });
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("reports how much has been sent and returns the new document", async () => {
    const progress = vi.fn();
    const done = api.upload(new File(["%PDF"], "a.pdf"), progress);

    FakeXhr.last.upload.onprogress?.({ lengthComputable: true, loaded: 5, total: 10 } as ProgressEvent);
    FakeXhr.last.respond(201, { id: 7, title: "A" });

    await expect(done).resolves.toMatchObject({ id: 7 });
    expect(progress).toHaveBeenCalledWith(0.5);
  });

  it("passes on the server's reason for refusing", async () => {
    const done = api.upload(new File(["x"], "a.pdf"));
    FakeXhr.last.respond(413, { detail: "That file is too big. The limit is 40 MB." });

    await expect(done).rejects.toMatchObject({ status: 413, message: "That file is too big. The limit is 40 MB." });
  });

  it("says when the server can't be reached", async () => {
    const done = api.upload(new File(["x"], "a.pdf"));
    FakeXhr.last.onerror?.();

    await expect(done).rejects.toMatchObject({ status: 0 });
  });
});
