import { beforeEach, describe, expect, it, vi } from "vitest";

const { adminClient } = vi.hoisted(() => ({ adminClient: vi.fn() }));
vi.mock("./_core/supabase", () => ({
  getSupabaseAdmin: adminClient,
  getSupabasePublic: vi.fn(),
  getSupabaseServer: vi.fn(),
}));

import { getViewAnalytics } from "./db";

describe("view analytics regression", () => {
  beforeEach(() => vi.clearAllMocks());

  it("reads persisted totals and events using the initialized server client", async () => {
    const articles = { select: vi.fn().mockResolvedValue({ data: [{ id: "article-1", views: 7 }], error: null }) };
    const order = vi.fn().mockResolvedValue({ data: [{ articleId: "article-1", viewedAtMs: 1000 }], error: null });
    const events = { select: vi.fn().mockReturnValue({ in: vi.fn().mockReturnValue({ order }) }) };
    const from = vi.fn((table: string) => table === "articles" ? articles : events);
    adminClient.mockReturnValue({ from });

    await expect(getViewAnalytics()).resolves.toEqual({
      totals: [{ articleId: "article-1", views: 7 }],
      events: [{ articleId: "article-1", viewedAtMs: 1000 }],
    });
    expect(adminClient).toHaveBeenCalledOnce();
    expect(from).toHaveBeenCalledWith("viewEvents");
  });

  it("returns empty analytics when there are no persisted articles", async () => {
    const from = vi.fn().mockReturnValue({ select: vi.fn().mockResolvedValue({ data: [], error: null }) });
    adminClient.mockReturnValue({ from });
    await expect(getViewAnalytics()).resolves.toEqual({ events: [], totals: [] });
    expect(from).toHaveBeenCalledTimes(1);
  });
});