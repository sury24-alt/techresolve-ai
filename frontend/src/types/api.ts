// The shapes of the API's requests and responses. They mirror backend/app/schemas.

export type Role = "employee" | "support" | "admin";
export type Priority = "low" | "medium" | "high" | "critical";
export type TicketStatus = "open" | "in_progress" | "resolved";

export const ROLES: Role[] = ["employee", "support", "admin"];
export const PRIORITIES: Priority[] = ["low", "medium", "high", "critical"];
export const STATUSES: TicketStatus[] = ["open", "in_progress", "resolved"];
export const TEAMS = [
  "Network",
  "Email",
  "Security",
  "Identity",
  "Hardware",
  "Software",
  "Service Desk",
];

export interface User {
  id: number;
  email: string;
  role: Role;
}

export interface Reply {
  outcome: "answer" | "follow_up" | "escalate" | "out_of_scope";
  message: string;
  steps: { text: string; document_id: string }[];
  sources: { document_id: string; title: string }[];
}

export interface ChatResponse extends Reply {
  conversation_id: number;
  message_id: number;
  ticket_id: number | null;
}

export interface Message {
  id: number;
  role: "user" | "assistant";
  content: string;
  reply: Reply | null;
  helpful: boolean | null;
  created_at: string;
}

export interface ConversationSummary {
  id: number;
  title: string;
  created_at: string;
}

export interface Conversation extends ConversationSummary {
  messages: Message[];
}

export interface OwnConversation extends Conversation {
  /** The ticket that is not resolved yet, if there is one. */
  open_ticket_id: number | null;
}

export interface HelpDocument {
  id: string;
  title: string;
  category: string;
  sections: { heading: string; content: string }[];
}

export interface TicketSummary {
  id: number;
  conversation_id: number;
  status: TicketStatus;
  team: string;
  priority: Priority;
  summary: string;
  reason: string;
  created_by: User;
  assigned_to: User | null;
  created_at: string;
  updated_at: string;
}

export interface TicketEvent {
  actor: User | null;
  action: "created" | "updated";
  changes: Record<string, [unknown, unknown]>;
  note: string | null;
  created_at: string;
}

export interface Ticket extends TicketSummary {
  conversation: Conversation;
  events: TicketEvent[];
}

export interface TicketUpdate {
  status?: TicketStatus;
  team?: string;
  priority?: Priority;
  assigned_to_id?: number | null;
  note?: string;
}
