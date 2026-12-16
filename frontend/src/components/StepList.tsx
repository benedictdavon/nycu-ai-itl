import { cn } from "../lib/utils";

/** A numbered list of short steps, each with a sage number circle ("What happens next"). */
export function StepList({ steps, className }: { steps: string[]; className?: string }) {
  return (
    <ol className={cn("flex flex-col gap-3.5", className)}>
      {steps.map((step, index) => (
        <li key={step} className="flex gap-3">
          <span
            aria-hidden="true"
            className="inline-flex size-7 shrink-0 items-center justify-center rounded-pill bg-sage-chip type-label text-bench-ink"
          >
            {index + 1}
          </span>
          <span className="type-body text-bench-ink">{step}</span>
        </li>
      ))}
    </ol>
  );
}
