import { describe, expect, it } from "vitest";
import { uncheckedInText } from "./numberCheck";
import { SOURCE } from "./fixtures";

describe("uncheckedInText", () => {
  it("accepts a number that is only in the record's results (#49, demo record M5)", () => {
    const record = { ...SOURCE, results: ["Yield about 80 ng per microliter after the change"] };

    expect(uncheckedInText("The yield went up to about 80 ng per microliter.", [record])).toEqual([]);
    expect(uncheckedInText("The yield went up to about 90 ng per microliter.", [record])).toEqual(["90 ng"]);
  });
});
