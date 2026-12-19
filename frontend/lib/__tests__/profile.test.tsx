/**
 * Loading the reader's profile, and keeping their speed up to date.
 */

import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ApiError } from "../api";
import { ProfileProvider, useProfile, useRememberSpeed } from "../profile";

const loadProfile = vi.fn();
vi.mock("../api", async (importOriginal) => {
  const actual = await importOriginal<typeof import("../api")>();
  return { ...actual, api: { ...actual.api, profile: () => loadProfile() } };
});

const reader = { id: 1, preferred_wpm: 250 };

describe("ProfileProvider", () => {
  afterEach(() => loadProfile.mockReset());

  it("shows a retry screen when the server can't be reached", async () => {
    loadProfile.mockRejectedValueOnce(new ApiError("Cannot reach the Fovea API.", 0));

    render(
      <ProfileProvider>
        <p>library</p>
      </ProfileProvider>,
    );

    expect(await screen.findByRole("button", { name: /try again/i })).toBeInTheDocument();
    expect(screen.queryByText("library")).not.toBeInTheDocument();
  });

  it("carries on once the server answers again", async () => {
    loadProfile.mockRejectedValueOnce(new ApiError("Cannot reach the Fovea API.", 0));
    loadProfile.mockResolvedValueOnce(reader);

    render(
      <ProfileProvider>
        <p>library</p>
      </ProfileProvider>,
    );
    await userEvent.click(await screen.findByRole("button", { name: /try again/i }));

    expect(await screen.findByText("library")).toBeInTheDocument();
  });

  it("remembers the speed a reader leaves a document at, for the library's estimates", async () => {
    loadProfile.mockResolvedValueOnce(reader);

    function Reading({ wpm }: { wpm: number }) {
      useRememberSpeed(wpm);
      return null;
    }
    function Speed() {
      return <p>speed {useProfile().profile?.preferred_wpm}</p>;
    }

    const { rerender } = render(
      <ProfileProvider>
        <Reading wpm={400} />
        <Speed />
      </ProfileProvider>,
    );
    expect(await screen.findByText("speed 250")).toBeInTheDocument();

    rerender(
      <ProfileProvider>
        <Speed />
      </ProfileProvider>,
    );

    expect(await screen.findByText("speed 400")).toBeInTheDocument();
  });
});
