import { useEffect, useRef, useState } from "react";
import { Link, NavLink, useNavigate, useParams } from "react-router";
import { Composer } from "../components/Composer";
import { ErrorNote } from "../components/ErrorNote";
import { MessageView } from "../components/MessageView";
import { useApi } from "../hooks/useApi";
import { api, messageOf } from "../services/api";
import type { ChatResponse, ConversationSummary, OwnConversation } from "../types/api";

export function ChatPage() {
  const { id } = useParams();
  const { data: conversations, reload } = useApi<ConversationSummary[]>("/conversations");

  const list = (
    <ul className="space-y-0.5">
      {conversations?.map((conversation) => (
        <li key={conversation.id}>
          <NavLink
            to={`/conversations/${conversation.id}`}
            className={({ isActive }) =>
              `block truncate rounded px-2 py-1.5 text-sm ${
                isActive ? "bg-teal-100 font-medium text-teal-950" : "hover:bg-slate-100"
              }`
            }
          >
            {conversation.title}
          </NavLink>
        </li>
      ))}
    </ul>
  );

  return (
    <div className="flex h-full flex-col md:flex-row">
      <aside className="hidden w-64 shrink-0 flex-col gap-3 overflow-y-auto border-r border-slate-200 bg-white p-3 md:flex">
        <Link to="/" className="button-quiet text-center">
          New chat
        </Link>
        {list}
      </aside>
      {/* The key closes the list after the person picks a chat. */}
      <details
        key={`list-${id}`}
        className="border-b border-slate-200 bg-white px-3 py-2 md:hidden"
      >
        <summary className="text-sm font-medium">Previous chats</summary>
        <div className="mt-2 max-h-60 space-y-2 overflow-y-auto">
          {id && (
            <Link to="/" className="link px-2 text-sm">
              New chat
            </Link>
          )}
          {list}
        </div>
      </details>
      {/* The key gives each conversation its own draft text and error. */}
      <ChatWindow key={`chat-${id}`} id={id} onSent={reload} />
    </div>
  );
}

function ChatWindow({ id, onSent }: { id: string | undefined; onSent: () => void }) {
  const navigate = useNavigate();
  const {
    data: conversation,
    error: loadError,
    loading,
    reload,
    setData,
  } = useApi<OwnConversation>(id ? `/conversations/${id}` : null);
  const [sending, setSending] = useState<string>();
  const [error, setError] = useState<string>();
  const end = useRef<HTMLDivElement>(null);
  const isOpen = useRef(true);

  useEffect(() => {
    isOpen.current = true;
    return () => {
      isOpen.current = false;
    };
  }, []);

  const messages = conversation?.messages ?? [];
  useEffect(() => {
    // Braces matter: new browsers return a promise here, and React would call it as a cleanup.
    void end.current?.scrollIntoView({ block: "end" });
  }, [messages.length, sending]);

  async function send(message: string): Promise<boolean> {
    setSending(message);
    setError(undefined);
    try {
      const reply = await api.post<ChatResponse>("/chat", {
        message,
        conversation_id: id ? Number(id) : null,
      });
      onSent();
      // The person may have opened another chat while waiting. Do not pull them back.
      if (!isOpen.current) return true;
      if (!id) {
        void navigate(`/conversations/${reply.conversation_id}`, { replace: true });
        return true;
      }
      // The reply is saved by now, so a failure here must not look like a failed send.
      await api.get<OwnConversation>(`/conversations/${id}`).then(setData, reload);
      return true;
    } catch (failure) {
      setError(messageOf(failure));
      return false;
    } finally {
      setSending(undefined);
    }
  }

  async function giveFeedback(messageId: number, helpful: boolean) {
    try {
      await api.put(`/messages/${messageId}/feedback`, { helpful });
      reload();
    } catch (failure) {
      setError(messageOf(failure));
    }
  }

  if (loadError) {
    return (
      <div className="flex-1 p-6">
        <ErrorNote message={loadError} />
      </div>
    );
  }

  const last = messages.at(-1);
  const isNotHelped = last?.helpful === false;
  return (
    <div className="flex min-h-0 min-w-0 flex-1 flex-col">
      <div className="min-h-0 flex-1 overflow-y-auto">
        <div className="mx-auto max-w-3xl space-y-4 px-4 py-6">
          {!id && !sending && <Welcome onPick={(text) => void send(text)} />}
          {loading && <p className="text-slate-600">Loading…</p>}
          {messages.map((message) => (
            <MessageView
              key={message.id}
              message={message}
              onFeedback={(helpful) => void giveFeedback(message.id, helpful)}
            />
          ))}
          {conversation?.open_ticket_id && !sending && (
            <TicketNote id={conversation.open_ticket_id} />
          )}
          {isNotHelped && !sending && (
            <button
              className="button-quiet"
              onClick={() => void send("I tried all of these steps and it still does not work.")}
            >
              I tried every step and it still does not work
            </button>
          )}
          {sending && (
            <>
              <div className="ml-auto w-fit max-w-[85%] rounded-lg bg-teal-800 px-4 py-2.5 break-words whitespace-pre-wrap text-white">
                {sending}
              </div>
              <output className="block animate-pulse text-slate-600">
                Checking the IT documents…
              </output>
            </>
          )}
          <div ref={end} />
        </div>
      </div>
      <div className="border-t border-slate-200 bg-white px-4 py-3">
        <div className="mx-auto max-w-3xl space-y-2">
          <ErrorNote message={error} />
          <Composer busy={sending !== undefined} onSend={send} />
          <p className="text-xs text-slate-600">Never type a password or MFA code here.</p>
        </div>
      </div>
    </div>
  );
}

function TicketNote({ id }: { id: number }) {
  return (
    <p className="rounded-md border border-teal-700 bg-teal-50 px-4 py-2 text-sm">
      A support engineer will take over.{" "}
      <Link to={`/tickets/${id}`} className="link">
        Follow ticket {id}
      </Link>
    </p>
  );
}

const EXAMPLES = [
  "My VPN is not connecting from home",
  "I got a strange email asking for my password",
  "Outlook is not showing new emails",
];

function Welcome({ onPick }: { onPick: (text: string) => void }) {
  return (
    <div className="py-6">
      <h1 className="text-xl font-semibold">What is not working?</h1>
      <p className="mt-1 text-slate-700">
        Describe it in your own words. Here are some examples to start from:
      </p>
      <div className="mt-4 flex flex-col items-start gap-2">
        {EXAMPLES.map((example) => (
          <button key={example} className="button-quiet text-left" onClick={() => onPick(example)}>
            {example}
          </button>
        ))}
      </div>
    </div>
  );
}
