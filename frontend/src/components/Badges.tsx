import type { Priority, TicketStatus } from "../types/api";
import { label } from "./text";

const PRIORITY_STYLES: Record<Priority, string> = {
  critical: "bg-red-700 text-white",
  high: "bg-amber-200 text-amber-950",
  medium: "bg-slate-200 text-slate-800",
  low: "bg-slate-100 text-slate-700",
};

const STATUS_STYLES: Record<TicketStatus, string> = {
  open: "border-teal-700 text-teal-900",
  in_progress: "border-amber-600 text-amber-900",
  resolved: "border-slate-300 text-slate-600",
};

const SHAPE = "inline-block whitespace-nowrap rounded px-2 py-0.5 text-xs font-medium";

export function PriorityBadge({ priority }: { priority: Priority }) {
  return <span className={`${SHAPE} ${PRIORITY_STYLES[priority]}`}>{label(priority)}</span>;
}

export function StatusBadge({ status }: { status: TicketStatus }) {
  return <span className={`${SHAPE} border ${STATUS_STYLES[status]}`}>{label(status)}</span>;
}
