import Link from "next/link";

import ChatWidget from "@/components/ChatWidget";

export default function Home() {
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
  const wsUrl = process.env.NEXT_PUBLIC_WS_URL || "ws://127.0.0.1:8000";

  return (
    <main className="mx-auto flex min-h-screen max-w-5xl flex-col gap-4 p-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Memox Container Sales Assistant</h1>
        <Link href="/admin" className="rounded border px-3 py-2 text-sm">
          Open Admin
        </Link>
      </div>
      <p className="text-sm text-gray-600">
        Ask pricing, delivery, or product spec questions. Responses are grounded in ingested documents.
      </p>
      <ChatWidget leadId="lead-demo-001" apiUrl={apiUrl} wsUrl={wsUrl} />
    </main>
  );
}
