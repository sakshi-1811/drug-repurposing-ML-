import * as React from "react";
import { Stethoscope, Send, Trash2, User } from "lucide-react";
import { Header } from "@/components/Header";
import { Disclaimer } from "@/components/Disclaimer";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { api, type ChatMessage } from "@/lib/api";
import { cn } from "@/lib/utils";

export function ChatPage() {
  const [messages, setMessages] = React.useState<(ChatMessage & { source?: string })[]>([]);
  const [input, setInput] = React.useState("");
  const [sending, setSending] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);
  const bottomRef = React.useRef<HTMLDivElement>(null);

  React.useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  async function send(e: React.FormEvent) {
    e.preventDefault();
    const text = input.trim();
    if (!text || sending) return;
    const history = messages.map(({ role, content }) => ({ role, content }));
    setMessages((m) => [...m, { role: "user", content: text }]);
    setInput("");
    setSending(true);
    setError(null);
    try {
      const res = await api.chat(text, history);
      setMessages((m) => [...m, { role: "assistant", content: res.reply, source: res.source }]);
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="mx-auto max-w-[1180px] px-4 pb-16 pt-8">
      <Header subtitle="Ask the assistant about a drug or condition, in plain language." />
      <Disclaimer />

      <div className="mb-1 flex items-center gap-2 font-display text-lg font-extrabold text-ink">
        <Stethoscope className="h-4.5 w-4.5 text-teal" />
        Doctor-Friendly Drug Assistant
      </div>
      <p className="mb-4 text-[12.5px] text-slate-500">
        Ask in plain English — e.g. "what's first-line for asthma?" or "explain amoxicillin". Answers are
        grounded in the curated reference and dataset, not free invention.
      </p>

      <div className="mb-3 flex justify-end">
        <Button variant="ghost" size="sm" onClick={() => setMessages([])} disabled={!messages.length}>
          <Trash2 className="h-3.5 w-3.5" /> Clear conversation
        </Button>
      </div>

      <Card className="flex h-[520px] flex-col p-0">
        <div className="flex-1 space-y-4 overflow-y-auto p-5">
          {!messages.length && (
            <div className="rounded-xl border border-teal-light/40 bg-cyan-50 px-4 py-3.5 text-[13px] text-teal-deep">
              💬 No messages yet — try asking <b>"what's first-line for hypertension?"</b> or{" "}
              <b>"explain metformin"</b> to get started.
            </div>
          )}

          {messages.map((m, i) => (
            <div key={i} className={cn("flex gap-3", m.role === "user" && "flex-row-reverse")}>
              <div
                className={cn(
                  "flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-full text-sm",
                  m.role === "user" ? "bg-ink text-white" : "bg-teal/10 text-teal"
                )}
              >
                {m.role === "user" ? <User className="h-4 w-4" /> : <Stethoscope className="h-4 w-4" />}
              </div>
              <div
                className={cn(
                  "max-w-[75%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed whitespace-pre-wrap",
                  m.role === "user" ? "bg-ink text-white" : "bg-surface text-ink"
                )}
              >
                {m.content}
                {m.source && (
                  <div className="mt-2">
                    <Badge tone={m.source === "rag" ? "ml" : "dataset"}>
                      {m.source === "rag" ? "RAG · grounded" : "Curated fallback"}
                    </Badge>
                  </div>
                )}
              </div>
            </div>
          ))}

          {sending && <div className="text-xs text-slate-400">Thinking…</div>}
          {error && <div className="text-xs text-danger">{error}</div>}
          <div ref={bottomRef} />
        </div>

        <form onSubmit={send} className="flex gap-2 border-t border-border p-3">
          <Input
            placeholder="Ask about a drug or condition…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <Button type="submit" disabled={sending || !input.trim()}>
            <Send className="h-4 w-4" />
          </Button>
        </form>
      </Card>
    </div>
  );
}
