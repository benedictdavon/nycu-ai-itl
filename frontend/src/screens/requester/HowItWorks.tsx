import { ChevronDown } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router";
import { Card } from "../../components/Card";
import { StepList } from "../../components/StepList";

/** The people who closed the panel. Per person, since labmates share one lab computer. */
const HOW_IT_WORKS_CLOSED_KEY = "labknow.howItWorksClosed";

const STEPS = [
  "A labmate adds a record of an experiment: notes, a file, or pasted text.",
  "LabKnow writes a draft summary. The labmate checks it, fixes anything wrong, and confirms it.",
  "You ask a question in your own words. The answer uses only confirmed records and names the labmate each record came from.",
  "If the records don't say enough, LabKnow tells you what's missing and helps you choose a labmate to ask.",
];

// Storage can be missing, blocked or full. Without it the panel simply starts open.
function loadClosed(): string[] {
  try {
    const parsed: unknown = JSON.parse(window.localStorage.getItem(HOW_IT_WORKS_CLOSED_KEY) ?? "[]");
    return Array.isArray(parsed) ? parsed.filter((name) => typeof name === "string") : [];
  } catch {
    return [];
  }
}

function saveClosed(me: string, closed: boolean): void {
  try {
    const others = loadClosed().filter((name) => name !== me);
    const next = closed ? [...others, me] : others;
    window.localStorage.setItem(HOW_IT_WORKS_CLOSED_KEY, JSON.stringify(next));
  } catch {
    // Keep going: the panel still opens and closes for this visit.
  }
}

/**
 * "How LabKnow works": the whole flow in four steps, for a first visit. Open until this person
 * closes it; the summary line stays, so it can be opened again. `startClosed` starts it closed
 * without saving that, so it doesn't compete with an answer on screen.
 */
export function HowItWorks({ me, startClosed = false }: { me: string; startClosed?: boolean }) {
  const [open, setOpen] = useState(() => !startClosed && !loadClosed().includes(me));

  return (
    // Less side padding than other cards, so the steps wrap less in the narrow side column.
    <Card className="sm:px-6 sm:py-6">
      <details
        open={open}
        onToggle={(event) => {
          const next = event.currentTarget.open;
          if (next === open) return;
          setOpen(next);
          saveClosed(me, !next);
        }}
        className="group"
      >
        <summary className="-mx-2 flex min-h-11 px-2 cursor-pointer list-none items-center justify-between gap-3 rounded-md [&::-webkit-details-marker]:hidden">
          {/* A heading, so heading navigation finds the panel, as "What happens next" on Add. */}
          <h2 className="type-headline text-bench-ink">How LabKnow works</h2>
          <ChevronDown
            aria-hidden="true"
            className="size-5 shrink-0 text-ink-secondary group-open:rotate-180"
          />
        </summary>
        <StepList steps={STEPS} className="mt-4" />
        <p className="mt-4 type-body text-ink-secondary">
          You can also share your own records: go to{" "}
          {/* Inline, so it keeps the paragraph's line spacing; the padding keeps a 44px tap area. */}
          <Link
            to="/add"
            className="py-3 font-semibold text-coomassie-blue underline underline-offset-4 transition-colors duration-quick ease-out hover:text-coomassie-deep"
          >
            Add a record
          </Link>
          .
        </p>
      </details>
    </Card>
  );
}
